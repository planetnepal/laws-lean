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
    rules = [read_rule(p) for p in sorted((ROOT / sl["rules"]).glob("*.rule"))]
    return [r for r in rules if r["header"].get("status") == "formal"]


def predicates(sl: dict) -> dict[str, int]:
    """Predicate name -> arity, from the vocabulary lines `name(A, B, ...)`."""
    out = {}
    for line in sl["vocab"]:
        m = re.match(r"([a-z_]+)\(([^)]*(?:\([^)]*\))?[^)]*)\)", line)
        out[m.group(1)] = len(_split_args(m.group(2)))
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


def call_model(prompt: str, timeout: int = 600, log=print) -> tuple[str, str]:
    """Ask Claude Opus through the Claude Code CLI; return (answer text, model id).

    No tools, no settings, MCP servers or session files, run from an empty folder, so the answer
    rests on the prompt alone."""
    cmd = ["claude", "-p", "--model", MODEL, "--tools", "", "--setting-sources", "", "--strict-mcp-config",
           "--no-session-persistence", "--output-format", "json"]
    with tempfile.TemporaryDirectory() as tmp:
        p = subprocess.Popen(cmd, cwd=tmp, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             text=True, start_new_session=True)
        t0 = time.time()
        try:
            p.stdin.write(prompt)
            p.stdin.close()
            while True:
                try:
                    p.wait(timeout=30)
                    break
                except subprocess.TimeoutExpired:
                    if time.time() - t0 > timeout:
                        os.killpg(p.pid, signal.SIGKILL)
                        p.wait()
                        raise ModelError(f"timed out after {timeout}s")
                    log(f"  waiting on {MODEL} ({time.time() - t0:.0f}s)")
            out, err = p.stdout.read(), p.stderr.read()
        finally:
            if p.poll() is None:
                os.killpg(p.pid, signal.SIGKILL)
    if p.returncode != 0:
        raise ModelError(f"exit {p.returncode}: {(err or out)[-300:]}")
    events = json.loads(out)
    model = next((e.get("model") for e in events if e.get("type") == "system"), MODEL)
    result = next((e for e in events if e.get("type") == "result"), None)
    if not result or result.get("is_error"):
        raise ModelError(f"no result: {str(result)[:300]}")
    return result.get("result") or "", model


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
    m = re.search(r"\{.*\}", answer, re.S)
    if not m:
        raise ModelError("answer has no JSON object")
    facts = json.loads(m.group(0)).get("facts", [])
    if not isinstance(facts, list):
        raise ModelError("answer's facts is not a list")
    return facts


def check_fact(item: dict, preds: dict[str, int], source: str) -> tuple[Atom | None, str]:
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
    if not quote:
        return None, "has no quote"
    if squash(quote) not in squash(source):
        return None, "quote is not in the clause text"
    return head, ""


def label_for(cid: str, i: int, head: Atom) -> str:
    return f"d_{re.sub(r'[^a-z0-9]', '_', cid.lower())}_{head.predicate}_{i}"


def render(sl: dict, clauses: dict[str, dict], cid: str, like: dict, accepted: list[tuple[Atom, str]],
           model: str, prompt_sha: str) -> str:
    raw = clauses[cid]["text"]
    src = like["header"]["source"]
    header = {
        "schema": SCHEMA_VERSION,
        "id": f"{sl['id_prefix']}.{cid}",
        "title": f"Draft of {cid} ({like['header']['source']['document']})",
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
    source = "\n".join(t for _, t in subtree(clauses, cid) + referenced(clauses, cid))
    preds = predicates(sl)
    accepted, seen = [], set()
    for item in parse_answer(answer):
        head, why = check_fact(item, preds, source)
        if head is None:
            d.rejected.append({"fact": item.get("fact"), "quote": item.get("quote"), "why": why})
        elif str(head) not in seen:
            seen.add(str(head))
            accepted.append((head, str(item["quote"])))
            d.accepted.append({"fact": str(head), "quote": squash(str(item["quote"]))})
    if accepted:
        like = signed[0] if signed else None
        if like is None:
            raise KeyError(f"slice {slice_name} has no signed rule to take the document version from")
        d.text = render(sl, clauses, cid, like, accepted, model, sha)
        rf = parse_text(d.text)
        issues = validate_file(rf)
        if has_errors(issues):
            raise ModelError("draft fails the rulespec validator: " + "; ".join(i.message for i in issues))
    return d
