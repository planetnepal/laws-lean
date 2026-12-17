"""Two-reader drafting with disagreement queue and human sign-off flow (laws-lean-a8h.4).

Workflow:
  1. `dual_draft` runs two independent readers on the same clause (default: `agy:gemini-4-neon-low`
     + `agy:claude-sonnet-5-5-low`), writes an `llm-suggested` `.rule` file with agreed facts as
     active rules and reader-only facts commented below for review, and records disagreements in a
     review queue (`queue.json` + `queue.md`).
  2. `promote_rule` verifies `[source]` against the extracted corpus, sets `status = "formal"`,
     `source.verified = true`, and records `[signoff]`, preserving `[provenance]` and rule comments.
  3. `dismiss_rule` sets `status = "dismissed"` with `[signoff]` recording the reviewer and reason.
  4. `scan_queue` reports status counts and lists remaining `llm-suggested` / `draft` rules so the
     Phase 1 exit gate (zero unresolved `llm-suggested` rules) is directly checkable.
"""

from __future__ import annotations

import concurrent.futures
import json
import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from app.rulespec.model import Atom, Rule, SCHEMA_VERSION
from app.rulespec.parser import RuleSpecError, dump_header, dump_rule, parse_head, parse_text
from app.rulespec.validate import has_errors, validate_file
from app.translate.draft import (
    BACKENDS,
    CORPUS,
    Draft,
    ModelError,
    draft,
    label_for,
    load_clauses,
    signed_rules,
    slices,
    squash,
)

DEFAULT_PRIMARY = "agy:gemini-4-neon-low"
DEFAULT_SECONDARY = "agy:claude-sonnet-5-5-low"


class ReviewError(RuntimeError):
    pass


def norm_fact(fact: str) -> str:
    return re.sub(r"\s+", "", fact).lower()


def parse_reader(spec: str) -> tuple[str, str | None, str | None]:
    """Parse `backend[:model[:effort]]`, e.g. `agy:gemini-4-neon-low` or `codex:gpt-6.2-sol:low`.

    Model IDs containing a slash (e.g. `pi:openrouter/google/gemma-4-31b-it:high`) are split cleanly
    because backend names contain no colons and effort is the optional trailing segment.
    """
    parts = spec.split(":")
    backend = parts[0].strip()
    if backend not in BACKENDS:
        raise ValueError(f"unknown backend {backend!r}; choose from {', '.join(sorted(BACKENDS))}")
    if len(parts) == 1:
        return backend, None, None
    if len(parts) == 2:
        return backend, parts[1].strip() or None, None
    # Handle OpenRouter `:free` / `:tee` only if more than 3 parts; otherwise backend:model:effort
    if len(parts) == 3:
        return backend, parts[1].strip() or None, parts[2].strip() or None
    return backend, ":".join(parts[1:-1]).strip() or None, parts[-1].strip() or None


def make_ask(spec: str, *, timeout: int = 600, log=print):
    backend, model, effort = parse_reader(spec)
    fn = BACKENDS[backend]
    return lambda prompt: fn(prompt, timeout=timeout, log=log, model=model, effort=effort)


# --------------------------------------------------------------------------- two-reader drafting

@dataclass
class DualDraft:
    slice: str
    clause: str
    primary_model: str
    secondary_model: str
    agreed: list[dict] = field(default_factory=list)
    primary_only: list[dict] = field(default_factory=list)
    secondary_only: list[dict] = field(default_factory=list)
    primary_rejected: list[dict] = field(default_factory=list)
    secondary_rejected: list[dict] = field(default_factory=list)
    text: str = ""
    prompt_sha: str = ""

    @property
    def needs_review(self) -> bool:
        return bool(self.primary_only or self.secondary_only or not self.agreed)

    def to_record(self) -> dict:
        return {
            "slice": self.slice,
            "clause": self.clause,
            "primary_model": self.primary_model,
            "secondary_model": self.secondary_model,
            "needs_review": self.needs_review,
            "agreed": self.agreed,
            "primary_only": self.primary_only,
            "secondary_only": self.secondary_only,
            "primary_rejected": self.primary_rejected,
            "secondary_rejected": self.secondary_rejected,
            "prompt_sha": self.prompt_sha,
        }


def _render_dual(sl: dict, clauses: dict[str, dict], cid: str, like: dict, dd: DualDraft) -> str:
    raw = clauses[cid]["text"]
    src = like["header"]["source"]
    active_items = dd.agreed if dd.agreed else (dd.primary_only or dd.secondary_only)
    if not active_items:
        return ""

    disagreements = len(dd.primary_only) + len(dd.secondary_only)
    if dd.agreed:
        notes = (
            f"two-reader: {len(dd.agreed)} agreed, {len(dd.primary_only)} primary-only, "
            f"{len(dd.secondary_only)} secondary-only"
        )
    else:
        notes = (
            f"two-reader: 0 agreed (review required), {len(dd.primary_only)} primary-only, "
            f"{len(dd.secondary_only)} secondary-only"
        )

    header = {
        "schema": SCHEMA_VERSION,
        "id": f"{sl['id_prefix']}.{cid}",
        "title": f"Draft of {cid} ({src['document']})",
        "encoding": "deontic",
        "status": "llm-suggested",
        "priority": 100,
        "kind": sl["kind"],
        "notes": notes,
        "source": {
            "corpus": src["corpus"],
            "document": src["document"],
            "version": src["version"],
            "clause": cid,
            "span": [0, len(raw)],
            "text": raw,
            "language": "ne",
            "verified": False,
        },
        "provenance": {
            "author": "llm",
            "model": f"{dd.primary_model} + {dd.secondary_model}",
            "prompt": f"sha256:{dd.prompt_sha}",
            "date": date.today().isoformat(),
        },
    }

    body: list[str] = []
    idx = 1
    for item in active_items:
        head = parse_head(item["fact"])
        assert isinstance(head, Atom)
        body.append(
            f"# quote: {squash(item['quote'])}\n"
            + dump_rule(Rule(label=label_for(cid, idx, head), head=head))
        )
        idx += 1

    # Commented-out disagreements when agreed facts are active (or secondary-only if primary was fallback)
    comment_blocks: list[str] = []
    if dd.agreed:
        for item in dd.primary_only:
            head = parse_head(item["fact"])
            assert isinstance(head, Atom)
            rule_txt = dump_rule(Rule(label=label_for(cid, idx, head), head=head))
            idx += 1
            commented = "\n".join(f"# {line}" for line in rule_txt.splitlines())
            comment_blocks.append(
                f"# [primary-only: {dd.primary_model}] quote: {squash(item['quote'])}\n{commented}"
            )
        for item in dd.secondary_only:
            head = parse_head(item["fact"])
            assert isinstance(head, Atom)
            rule_txt = dump_rule(Rule(label=label_for(cid, idx, head), head=head))
            idx += 1
            commented = "\n".join(f"# {line}" for line in rule_txt.splitlines())
            comment_blocks.append(
                f"# [secondary-only: {dd.secondary_model}] quote: {squash(item['quote'])}\n{commented}"
            )
    elif dd.primary_only and dd.secondary_only:
        for item in dd.secondary_only:
            head = parse_head(item["fact"])
            assert isinstance(head, Atom)
            rule_txt = dump_rule(Rule(label=label_for(cid, idx, head), head=head))
            idx += 1
            commented = "\n".join(f"# {line}" for line in rule_txt.splitlines())
            comment_blocks.append(
                f"# [secondary-only: {dd.secondary_model}] quote: {squash(item['quote'])}\n{commented}"
            )

    if comment_blocks:
        body.append("# --- Disagreements for human review (" + str(disagreements) + ") ---\n" + "\n\n".join(comment_blocks))

    text = f"+++\n{dump_header(header)}\n+++\n\n" + "\n\n".join(body) + "\n"
    rf = parse_text(text)
    issues = validate_file(rf)
    if has_errors(issues):
        raise ModelError("dual draft fails the rulespec validator: " + "; ".join(i.message for i in issues))
    return text


def dual_draft(
    slice_name: str,
    cid: str,
    primary_ask,
    secondary_ask,
    *,
    exclude_examples: set[str] | None = None,
    parallel: bool = True,
    log=print,
) -> DualDraft:
    """Draft one clause with two independent readers and partition accepted facts into agreed vs reader-only."""
    if parallel:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(draft, slice_name, cid, ask=primary_ask, exclude_examples=exclude_examples, log=log)
            f2 = pool.submit(draft, slice_name, cid, ask=secondary_ask, exclude_examples=exclude_examples, log=log)
            d1: Draft = f1.result()
            d2: Draft = f2.result()
    else:
        d1 = draft(slice_name, cid, ask=primary_ask, exclude_examples=exclude_examples, log=log)
        d2 = draft(slice_name, cid, ask=secondary_ask, exclude_examples=exclude_examples, log=log)

    p_map = {norm_fact(f["fact"]): f for f in d1.accepted}
    s_map = {norm_fact(f["fact"]): f for f in d2.accepted}

    agreed, p_only, s_only = [], [], []
    for k, f1 in p_map.items():
        if k in s_map:
            entry = {"fact": f1["fact"], "quote": f1["quote"]}
            if squash(s_map[k]["quote"]) != squash(f1["quote"]):
                entry["secondary_quote"] = s_map[k]["quote"]
            agreed.append(entry)
        else:
            p_only.append({"fact": f1["fact"], "quote": f1["quote"]})
    for k, f2 in s_map.items():
        if k not in p_map:
            s_only.append({"fact": f2["fact"], "quote": f2["quote"]})

    dd = DualDraft(
        slice=slice_name,
        clause=cid,
        primary_model=d1.model,
        secondary_model=d2.model,
        agreed=agreed,
        primary_only=p_only,
        secondary_only=s_only,
        primary_rejected=d1.rejected,
        secondary_rejected=d2.rejected,
        prompt_sha=d1.prompt_sha,
    )

    sl = slices()[slice_name]
    clauses = load_clauses(CORPUS / sl["corpus"])
    signed = signed_rules(sl)
    if signed and (agreed or p_only or s_only):
        dd.text = _render_dual(sl, clauses, cid, signed[0], dd)
    return dd


def render_queue_markdown(records: list[dict]) -> str:
    """Render a human-readable review queue, disagreements first."""
    ordered = sorted(records, key=lambda r: (not r.get("needs_review", True), r["slice"], r["clause"]))
    flagged = [r for r in ordered if r.get("needs_review")]
    clean = [r for r in ordered if not r.get("needs_review")]
    lines = [
        "# Two-reader drafting review queue",
        "",
        f"- Total clauses: **{len(ordered)}**",
        f"- Flagged for disagreement/review: **{len(flagged)}**",
        f"- Clean two-reader agreement: **{len(clean)}**",
        "",
    ]
    if flagged:
        lines.append("## Disagreements requiring review")
        lines.append("")
        for r in flagged:
            lines.append(
                f"### `{r['slice']}` `{r['clause']}` — "
                f"{len(r['agreed'])} agreed, {len(r['primary_only'])} primary-only, {len(r['secondary_only'])} secondary-only"
            )
            lines.append(f"- Primary: `{r['primary_model']}` | Secondary: `{r['secondary_model']}`")
            for f in r["primary_only"]:
                lines.append(f"  - **[primary-only]** `{f['fact']}` — quote: `{f['quote']}`")
            for f in r["secondary_only"]:
                lines.append(f"  - **[secondary-only]** `{f['fact']}` — quote: `{f['quote']}`")
            lines.append("")
    if clean:
        lines.append("## Clean agreements")
        lines.append("")
        for r in clean:
            lines.append(f"- `{r['slice']}` `{r['clause']}` ({len(r['agreed'])} facts agreed)")
        lines.append("")
    return "\n".join(lines)


# --------------------------------------------------------------------------- human sign-off flow

def _split_rule_file(raw: str) -> tuple[str, str]:
    """Return (front_matter_text, body_after_closing_fence) preserving comments verbatim."""
    m = re.match(r"^\+\+\+\r?\n(.*?)\r?\n\+\+\+(\r?\n.*)\Z", raw, re.S)
    if not m:
        raise ReviewError("rule file is missing +++ header fences")
    return m.group(1), m.group(2)


def verify_source_against_corpus(header: dict, corpus_root: Path = CORPUS) -> None:
    """Confirm header[source] quotes the exact clause span from the extracted local corpus."""
    s = header.get("source")
    if not isinstance(s, dict):
        raise ReviewError("rule has no [source] table")
    doc = s.get("document", "")
    lang = s.get("language", "")
    cid = s.get("clause", "")
    span = s.get("span")
    text = s.get("text", "")
    if not (isinstance(span, list) and len(span) == 2):
        raise ReviewError("rule has invalid [source].span")
    a, b = span

    cands = [
        p for p in corpus_root.rglob("*.jsonl")
        if "align" not in p.parts and p.parent.name.startswith(doc) and p.name.split(".")[0] == lang
    ]
    if not cands:
        raise ReviewError(f"no extracted corpus jsonl found for document={doc!r} language={lang!r} under {corpus_root}")

    found_clause = False
    for p in cands:
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("id") == cid:
                found_clause = True
                if row.get("text", "")[a:b] == text:
                    return
    if not found_clause:
        raise ReviewError(f"clause {cid!r} not found in corpus for {doc!r} ({lang})")
    raise ReviewError(f"source.text does not match corpus text[{a}:{b}] for {doc}:{cid}")


def promote_rule(
    src: Path,
    *,
    by: str,
    note: str,
    dest: Path | None = None,
    signoff_date: str | None = None,
    check_corpus: bool = True,
    corpus_root: Path = CORPUS,
) -> Path:
    """Promote an `llm-suggested` (or `draft`) `.rule` file to `formal` with human `[signoff]`."""
    if not by.strip():
        raise ReviewError("--by (reviewer name) must not be empty")
    if not note.strip():
        raise ReviewError("--note (sign-off note) must not be empty")

    raw = src.read_text(encoding="utf-8")
    try:
        rf = parse_text(raw, src)
    except RuleSpecError as exc:
        raise ReviewError(f"cannot parse {src}: {exc}") from exc

    status = rf.header.get("status")
    if status not in ("llm-suggested", "draft"):
        raise ReviewError(f"cannot promote rule with status {status!r} (expected 'llm-suggested' or 'draft')")

    pre_issues = validate_file(rf)
    if has_errors(pre_issues):
        raise ReviewError("source rule fails validation: " + "; ".join(i.message for i in pre_issues))

    if check_corpus:
        verify_source_against_corpus(rf.header, corpus_root=corpus_root)

    _, body = _split_rule_file(raw)
    header = dict(rf.header)
    header["status"] = "formal"
    header["source"] = dict(rf.header["source"])
    header["source"]["verified"] = True
    header["signoff"] = {
        "by": by.strip(),
        "date": signoff_date or date.today().isoformat(),
        "note": note.strip(),
    }

    out_text = f"+++\n{dump_header(header)}\n+++{body}"
    checked = parse_text(out_text, dest or src)
    issues = validate_file(checked)
    if has_errors(issues):
        raise ReviewError("promoted rule fails validation: " + "; ".join(i.message for i in issues))

    target = dest or src
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out_text, encoding="utf-8")
    return target


def dismiss_rule(
    src: Path,
    *,
    by: str,
    reason: str,
    dest: Path | None = None,
    signoff_date: str | None = None,
) -> Path:
    """Mark an `llm-suggested` (or `draft`) `.rule` file as `dismissed` with a recorded reason."""
    if not by.strip():
        raise ReviewError("--by (reviewer name) must not be empty")
    if not reason.strip():
        raise ReviewError("--reason (dismissal reason) must not be empty")

    raw = src.read_text(encoding="utf-8")
    try:
        rf = parse_text(raw, src)
    except RuleSpecError as exc:
        raise ReviewError(f"cannot parse {src}: {exc}") from exc

    status = rf.header.get("status")
    if status not in ("llm-suggested", "draft"):
        raise ReviewError(f"cannot dismiss rule with status {status!r} (expected 'llm-suggested' or 'draft')")

    _, body = _split_rule_file(raw)
    header = dict(rf.header)
    header["status"] = "dismissed"
    header["signoff"] = {
        "by": by.strip(),
        "date": signoff_date or date.today().isoformat(),
        "note": reason.strip(),
    }

    out_text = f"+++\n{dump_header(header)}\n+++{body}"
    checked = parse_text(out_text, dest or src)
    issues = validate_file(checked)
    if has_errors(issues):
        raise ReviewError("dismissed rule fails validation: " + "; ".join(i.message for i in issues))

    target = dest or src
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(out_text, encoding="utf-8")
    return target


def scan_queue(paths: list[Path]) -> dict:
    """Count `.rule` statuses under `paths` and list all pending (`llm-suggested` / `draft`) rules."""
    counts = {"formal": 0, "llm-suggested": 0, "draft": 0, "dismissed": 0}
    pending: list[dict] = []
    rule_files: list[Path] = []
    for p in paths:
        if p.is_file() and p.suffix == ".rule":
            rule_files.append(p)
        elif p.is_dir():
            rule_files.extend(sorted(p.rglob("*.rule")))

    for path in sorted(set(rule_files)):
        rf = parse_text(path.read_text(encoding="utf-8"), path)
        st = rf.header.get("status", "unknown")
        counts[st] = counts.get(st, 0) + 1
        if st in ("llm-suggested", "draft"):
            pending.append({
                "path": str(path),
                "id": rf.header.get("id", ""),
                "clause": rf.header.get("source", {}).get("clause", ""),
                "status": st,
                "model": rf.header.get("provenance", {}).get("model", ""),
                "notes": rf.header.get("notes", ""),
            })
    return {"total": sum(counts.values()), "counts": counts, "pending": pending}
