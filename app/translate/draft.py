"""Phase 1 drafting step: an LLM turns a Nepali clause into an `llm-suggested` draft rule.

For one clause of a slice (app/translate/vocab.toml) the model gets the clause text, the slice's fact
vocabulary and up to two signed rules of the same slice as examples (never the clause being drafted),
and answers with JSON facts, each with a verbatim quote from the clause. Checks before a fact enters the
draft:

- the fact parses as a rulespec atom and uses a predicate of the slice with the right arity;
- its quote occurs in the clause text the model was shown (the source-span check).

Facts that fail are kept in the result as rejected, with the reason, and never written. The draft is a
`.rule` file with status `llm-suggested`, the model in `[provenance]`, each fact's quote as a comment,
and it must pass the rulespec validator. A person promotes it to `formal` by signing it off.

The model call is one function (`call_model`), so the model can be swapped; quality first, it is Claude
Opus through the Claude Code CLI (docs/PLAN.md section 4.3).
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import tempfile
import time
import tomllib
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from app.rulespec.model import Atom, Rule, SCHEMA_VERSION
from app.rulespec.parser import RuleSpecError, dump_header, dump_rule, parse_head, parse_text
from app.rulespec.validate import has_errors, validate_file

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "data/corpus/np"
VOCAB = Path(__file__).with_name("vocab.toml")
MODEL = "claude-opus-5-5"


# --------------------------------------------------------------------------- inputs

def slices() -> dict[str, dict]:
    return tomllib.loads(VOCAB.read_text(encoding="utf-8"))["slice"]


def load_clauses(path: Path) -> dict[str, dict]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line:
            d = json.loads(line)
            out[d["id"]] = d
    return out


def shown(d: dict) -> str:
    """The text the model reads: the repaired text where the extractor repaired it."""
    return d.get("text_normalised") or d["text"]


def subtree(clauses: dict[str, dict], cid: str) -> list[tuple[str, str]]:
    return [(k, shown(d)) for k, d in clauses.items() if k == cid or k.startswith(cid + ".")]


def referenced(clauses: dict[str, dict], cid: str) -> list[tuple[str, str]]:
    """The clauses (with their items) that the clause and its items refer to in the same document,
    e.g. IGFA s7(2) -> Schedule 4, which holds the figures."""
    own = {k for k, _ in subtree(clauses, cid)}
    refs = []
    for k in own:
        refs += [r for r in clauses[k].get("refs", []) if r in clauses and r not in own]
    out, seen = [], set(own)
    for r in sorted(set(refs)):
        for k, t in subtree(clauses, r):
            if k not in seen:
                seen.add(k)
                out.append((k, t))
    return out


def read_rule(path: Path) -> dict:
    rf = parse_text(path.read_text(encoding="utf-8"), path)
    return {"path": path, "header": rf.header, "facts": [str(r.head) for r in rf.rules]}


def signed_rules(sl: dict) -> list[dict]:
    folder = ROOT / sl["rules"]
    if not folder.is_dir():
        return []
    rules = [read_rule(p) for p in sorted(folder.glob("*.rule"))]
    return [r for r in rules if r["header"].get("status") == "formal"]


def source_meta(sl: dict, signed: list[dict]) -> dict:
    """Return {corpus, document, version} from a signed rule or from the slice definition in vocab.toml."""
    if signed:
        s = signed[0]["header"]["source"]
        return {"corpus": s["corpus"], "document": s["document"], "version": s["version"]}
    if all(k in sl for k in ("corpus_code", "document", "version")):
        return {"corpus": sl["corpus_code"], "document": sl["document"], "version": sl["version"]}
    raise KeyError("slice has no signed rule and no corpus_code/document/version in vocab.toml")


def predicates(sl: dict) -> dict[str, int]:
    """Predicate name -> arity, from the vocabulary lines `name(A, B, ...)`."""
    out = {}
    for line in sl["vocab"]:
        m = re.match(r"([a-z_]+)\(([^)]*(?:\([^)]*\))?[^)]*)\)", line)
        out[m.group(1)] = len(_split_args(m.group(2)))
    return out


def fixed_constants(sl: dict) -> dict[str, dict[int, set[str]]]:
    """predicate -> {argument position: allowed constants}, from the slice's signed-off `constants`
    table (e.g. ACTION for Art 273-274): an argument named in the table may only take a listed value."""
    table = {k: set(v) for k, v in sl.get("constants", {}).items()}
    out: dict[str, dict[int, set[str]]] = {}
    if not table:
        return out
    for line in sl["vocab"]:
        m = re.match(r"([a-z_]+)\(([^)]*(?:\([^)]*\))?[^)]*)\)", line)
        for i, name in enumerate(a.strip() for a in _split_args(m.group(2))):
            if name in table:
                out.setdefault(m.group(1), {})[i] = table[name]
    return out


def _split_args(s: str) -> list[str]:
    depth, cur, out = 0, "", []
    for ch in s:
        if ch == "," and depth == 0:
            out.append(cur)
            cur = ""
            continue
        depth += ch == "("
        depth -= ch == ")"
        cur += ch
    return out + [cur] if cur.strip() else out


# --------------------------------------------------------------------------- prompt

def schedule_items(schedules: list[int]) -> str:
    con = load_clauses(CORPUS / "constitution/constitution-of-nepal-2072/ne.jsonl")
    lines = []
    for s in schedules:
        keys = sorted((k for k in con if re.fullmatch(fr"sch{s}\.\d+", k)), key=lambda k: int(k.split(".")[1]))
        lines += [f"item({s}, {k.split('.')[1]}): {shown(con[k])}" for k in keys]
    return "\n".join(lines)


def build_prompt(sl: dict, clauses: dict[str, dict], cid: str, examples: list[dict]) -> str:
    parts = ["You read Nepali law and write facts in a fixed vocabulary. Use only these predicates:"]
    parts += [f"- {v}" for v in sl["vocab"]]
    parts.append(sl["hint"])
    for name, values in sl.get("constants", {}).items():
        parts.append(f"{name} must be one of: {', '.join(values)}. Use no other {name}.")
    parts.append("Write numbers as plain integers (no commas, no Nepali digits) and constants in lowercase.")
    if sl.get("schedules"):
        parts.append("\nConstitution schedule items:\n" + schedule_items(sl["schedules"]))
    for ex in examples:
        ecid = ex["header"]["source"]["clause"]
        parts.append(f"\nExample (signed off). Clause {ecid}:")
        parts += [f"{k}: {t}" for k, t in subtree(clauses, ecid)]
        parts.append("Facts:\n" + "\n".join(ex["facts"]))
    parts.append(f"\nNow clause {cid}:")
    parts += [f"{k}: {t}" for k, t in subtree(clauses, cid)]
    refs = referenced(clauses, cid)
    if refs:
        parts.append(f"Clauses {cid} refers to (the facts may rest on them):")
        parts += [f"{k}: {t}" for k, t in refs]
    parts.append(
        '\nAnswer with JSON only: {"facts": [{"fact": "...", "quote": "..."}]}. Every fact needs a quote: '
        "the exact words of the clause or a clause it refers to that it rests on, copied character for character (a short phrase "
        "is enough). Write only facts the clause states; if it states none, return an empty list.")
    return "\n".join(parts)


# --------------------------------------------------------------------------- model

class ModelError(RuntimeError):
    pass


def _run(cmd: list[str], stdin: str | None, timeout: int, log, label: str, cwd: str) -> str:
    """Run one CLI call with a timeout that kills its whole process group; log every 30 s while waiting."""
    p = subprocess.Popen(cmd, cwd=cwd, stdin=subprocess.PIPE if stdin is not None else subprocess.DEVNULL,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, start_new_session=True)
    t0, data = time.time(), stdin
    try:
        while True:
            try:
                out, err = p.communicate(input=data, timeout=30)
                break
            except subprocess.TimeoutExpired:
                data = None
                if time.time() - t0 > timeout:
                    raise ModelError(f"timed out after {timeout}s")
                log(f"  waiting on {label} ({time.time() - t0:.0f}s)")
    finally:
        if p.poll() is None:
            os.killpg(p.pid, signal.SIGKILL)
            p.wait()
    if p.returncode != 0:
        raise ModelError(f"exit {p.returncode}: {(err or out)[-300:]}")
    return out


def _bin(name: str) -> str:
    return shutil.which(name) or str(Path.home() / ".local/bin" / name)


def call_claude(prompt: str, timeout: int = 600, log=print, *,
                model: str | None = None, effort: str | None = None) -> tuple[str, str]:
    """Claude through the Claude Code CLI: no tools, settings, MCP servers or session files."""
    m = model or MODEL
    cmd = [_bin("claude"), "-p", "--model", m, "--tools", "", "--setting-sources", "", "--strict-mcp-config",
           "--no-session-persistence", "--output-format", "json"]
    if effort:
        cmd += ["--effort", effort]
    label = f"{m}:{effort}" if effort else m
    with tempfile.TemporaryDirectory() as tmp:
        out = _run(cmd, prompt, timeout, log, label, tmp)
    events = json.loads(out)
    got_model = next((e.get("model") for e in events if e.get("type") == "system"), m)
    result = next((e for e in events if e.get("type") == "result"), None)
    if not result or result.get("is_error"):
        raise ModelError(f"no result: {str(result)[:300]}")
    return result.get("result") or "", f"{got_model}:{effort}" if effort else got_model


CODEX_MODEL = "gpt-6.3-astra"
AGY_MODEL = "gemini-4-neon-high"
GROK_MODEL = "grok-4.7"
PI_MODEL = "macstudio/macstudio-local"


def call_codex(prompt: str, timeout: int = 600, log=print, *,
               model: str | None = None, effort: str | None = None) -> tuple[str, str]:
    """GPT through the Codex CLI: read-only sandbox, ephemeral session, the last message as the answer."""
    m = model or CODEX_MODEL
    label = f"{m}:{effort}" if effort else m
    with tempfile.TemporaryDirectory() as tmp:
        last = Path(tmp) / "answer.txt"
        cmd = [_bin("codex"), "exec", "-m", m, "--sandbox", "read-only", "--skip-git-repo-check",
               "--ephemeral", "-o", str(last)]
        if effort:
            cmd += ["-c", f"model_reasoning_effort={effort}"]
        cmd.append("-")
        _run(cmd, prompt, timeout, log, label, tmp)
        if not last.exists():
            raise ModelError("codex wrote no answer")
        return last.read_text(encoding="utf-8"), label


def call_agy(prompt: str, timeout: int = 600, log=print, *,
             model: str | None = None, effort: str | None = None) -> tuple[str, str]:
    """Model through the Antigravity CLI in print mode, with slash commands off."""
    m = model or AGY_MODEL
    label = f"{m}:{effort}" if effort else m
    cmd = [_bin("agy"), "--model", m, "--output-format", "text", "--disable-slash-commands",
           "--print-timeout", f"{timeout}s"]
    if effort:
        cmd += ["--effort", effort]
    cmd.append(f"-p={prompt}")
    with tempfile.TemporaryDirectory() as tmp:
        return _run(cmd, None, timeout + 30, log, label, tmp), label


def call_grok(prompt: str, timeout: int = 600, log=print, *,
              model: str | None = None, effort: str | None = None) -> tuple[str, str]:
    """Grok through the Grok Build CLI in single-turn mode, with tools and web search off."""
    m = model or GROK_MODEL
    label = f"{m}:{effort}" if effort else m
    with tempfile.TemporaryDirectory() as tmp:
        pfile = Path(tmp) / "prompt.txt"
        pfile.write_text(prompt, encoding="utf-8")
        cmd = [_bin("grok"), "--prompt-file", str(pfile), "-m", m, "--tools", "",
               "--disable-web-search", "--no-plan", "--no-subagents",
               "--output-format", "plain", "--verbatim"]
        if effort:
            cmd += ["--reasoning-effort", effort]
        return _run(cmd, None, timeout, log, label, tmp), label


def call_pi(prompt: str, timeout: int = 600, log=print, *,
            model: str | None = None, effort: str | None = None) -> tuple[str, str]:
    """Model through Pi in ephemeral print mode, with tools, extensions, skills and context files off."""
    m = model or PI_MODEL
    label = f"{m}:{effort}" if effort else m
    cmd = [_bin("pi"), "-p", "--no-session", "--no-tools", "--no-extensions", "--no-skills",
           "--no-prompt-templates", "--no-context-files", "--no-mcp", "--no-approve",
           "--mode", "text", "--model", m]
    if effort:
        cmd += ["--thinking", effort]
    cmd += ["--", prompt]
    with tempfile.TemporaryDirectory() as tmp:
        return _run(cmd, None, timeout, log, label, tmp), label


BACKENDS = {
    "claude": call_claude,
    "codex": call_codex,
    "agy": call_agy,
    "grok": call_grok,
    "pi": call_pi,
}
call_model = call_claude  # quality first (docs/PLAN.md section 4.3)


# --------------------------------------------------------------------------- checking

@dataclass
class Draft:
    slice: str
    clause: str
    model: str
    accepted: list[dict] = field(default_factory=list)
    rejected: list[dict] = field(default_factory=list)
    text: str = ""            # the .rule file, empty when nothing was accepted
    prompt_sha: str = ""


def squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def parse_answer(answer: str) -> list[dict]:
    decoder = json.JSONDecoder()
    obj = None
    m = re.search(r"\{.*\}", answer, re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
        except json.JSONDecodeError:
            pass
    if obj is None:
        idx = 0
        while True:
            pos = answer.find("{", idx)
            if pos < 0:
                break
            try:
                cand, end = decoder.raw_decode(answer, pos)
                if isinstance(cand, dict) and "facts" in cand:
                    obj = cand
                    break
                idx = end
            except json.JSONDecodeError:
                idx = pos + 1
    if not isinstance(obj, dict):
        raise ModelError("answer has no JSON object")
    facts = obj.get("facts", [])
    if not isinstance(facts, list):
        raise ModelError("answer's facts is not a list")
    return facts


def _match_quote(quote: str, source: str, shown_lines: list[tuple[str, str]] | None = None) -> str | None:
    """Return the cleaned verbatim quote if it occurs in source, or None if not grounded.

    Prompts render each line as `<cid>: <text>`, so a model copying a shown line verbatim may
    include the synthetic `<cid>: ` prefix. Strip that prefix only when `<cid>` is one of the
    shown clause IDs and the remaining non-empty text occurs verbatim in that clause's text.
    """
    q = squash(quote)
    if not q:
        return None
    if q in squash(source):
        return q
    if shown_lines:
        for cid, text in shown_lines:
            prefix = f"{cid}:"
            if q.startswith(prefix):
                rest = squash(q[len(prefix):])
                if rest and rest in squash(text):
                    return rest
    return None


def check_fact(item: dict, preds: dict[str, int], source: str,
               shown_lines: list[tuple[str, str]] | None = None,
               fixed: dict[str, dict[int, set[str]]] | None = None) -> tuple[Atom | None, str]:
    fact, quote = str(item.get("fact", "")).strip(), str(item.get("quote", "")).strip()
    try:
        head = parse_head(fact)
    except RuleSpecError as exc:
        return None, f"does not parse: {exc.message}"
    if not isinstance(head, Atom):
        return None, "is a norm, not a fact"
    if head.predicate not in preds:
        return None, f"predicate {head.predicate!r} is not in the slice vocabulary"
    if len(head.args) != preds[head.predicate]:
        return None, f"{head.predicate} takes {preds[head.predicate]} arguments, got {len(head.args)}"
    for i, allowed in (fixed or {}).get(head.predicate, {}).items():
        if str(head.args[i]) not in allowed:
            return None, f"{head.args[i]} is not in the signed-off list for argument {i + 1} of {head.predicate}"
    if not quote:
        return None, "has no quote"
    if _match_quote(quote, source, shown_lines) is None:
        return None, "quote is not in the clause text"
    return head, ""


def label_for(cid: str, i: int, head: Atom) -> str:
    return f"d_{re.sub(r'[^a-z0-9]', '_', cid.lower())}_{head.predicate}_{i}"


def render(sl: dict, clauses: dict[str, dict], cid: str, src: dict, accepted: list[tuple[Atom, str]],
           model: str, prompt_sha: str) -> str:
    raw = clauses[cid]["text"]
    header = {
        "schema": SCHEMA_VERSION,
        "id": f"{sl['id_prefix']}.{cid}",
        "title": f"Draft of {cid} ({src['document']})",
        "encoding": "deontic",
        "status": "llm-suggested",
        "priority": 100,
        "kind": sl["kind"],
        "source": {"corpus": src["corpus"], "document": src["document"], "version": src["version"], "clause": cid,
                   "span": [0, len(raw)], "text": raw, "language": "ne", "verified": False},
        "provenance": {"author": "llm", "model": model, "prompt": f"sha256:{prompt_sha}",
                       "date": date.today().isoformat()},
    }
    body = []
    for i, (head, quote) in enumerate(accepted, 1):
        body.append(f"# quote: {squash(quote)}\n" + dump_rule(Rule(label=label_for(cid, i, head), head=head)))
    return f"+++\n{dump_header(header)}\n+++\n\n" + "\n\n".join(body) + "\n"


def draft(slice_name: str, cid: str, ask=call_model, exclude_examples: set[str] | None = None, log=print) -> Draft:
    sl = slices()[slice_name]
    clauses = load_clauses(CORPUS / sl["corpus"])
    if cid not in clauses:
        raise KeyError(f"clause {cid!r} is not in {sl['corpus']}")
    signed = signed_rules(sl)
    skip = {cid} | (exclude_examples or set())
    examples = [r for r in signed if r["header"]["source"]["clause"] not in skip and r["facts"]][:2]
    prompt = build_prompt(sl, clauses, cid, examples)
    sha = hashlib.sha256(prompt.encode()).hexdigest()
    answer, model = ask(prompt)
    d = Draft(slice_name, cid, model, prompt_sha=sha)
    shown_lines = subtree(clauses, cid) + referenced(clauses, cid)
    source = "\n".join(t for _, t in shown_lines)
    preds, fixed = predicates(sl), fixed_constants(sl)
    accepted, seen = [], set()
    for item in parse_answer(answer):
        head, why = check_fact(item, preds, source, shown_lines=shown_lines, fixed=fixed)
        if head is None:
            d.rejected.append({"fact": item.get("fact"), "quote": item.get("quote"), "why": why})
        elif str(head) not in seen:
            seen.add(str(head))
            cleaned = _match_quote(str(item["quote"]), source, shown_lines) or squash(str(item["quote"]))
            accepted.append((head, cleaned))
            d.accepted.append({"fact": str(head), "quote": cleaned})
    if accepted:
        src = source_meta(sl, signed)
        d.text = render(sl, clauses, cid, src, accepted, model, sha)
        rf = parse_text(d.text)
        issues = validate_file(rf)
        if has_errors(issues):
            raise ModelError("draft fails the rulespec validator: " + "; ".join(i.message for i in issues))
    return d
