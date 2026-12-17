"""Encoding (`deontic` vs `dyadic`) and reading-level divergence analysis (laws-lean-39m.1).

Disagreement between two encodings of the same source text or between two legal readings is a
signal of ambiguity in the law, never a bug to be hidden.
"""

from __future__ import annotations

from collections import Counter

from app.rulespec.encoding import compare_encodings
from app.rulespec.model import Norm, RuleFile


def analyze_divergence(
    files: dict[str, RuleFile] | list[RuleFile],
    findings_data: dict,
    *,
    dyadic_files: list[RuleFile] | None = None,
) -> dict:
    """Compare deontic vs dyadic encodings and summarize reading-level divergences."""
    file_list = list(files.values()) if isinstance(files, dict) else list(files)
    all_files = list(file_list) + list(dyadic_files or [])

    by_id: dict[str, set[str]] = {}
    norm_rules = 0
    fact_rules = 0
    for rf in all_files:
        by_id.setdefault(rf.id, set()).add(rf.encoding)
        for rule in rf.rules:
            if isinstance(rule.head, Norm):
                norm_rules += 1
            else:
                fact_rules += 1

    paired = sum(1 for encs in by_id.values() if {"deontic", "dyadic"} <= encs)
    deontic_only = sum(1 for encs in by_id.values() if encs == {"deontic"})
    dyadic_only = sum(1 for encs in by_id.values() if encs == {"dyadic"})

    raw_divs = compare_encodings(all_files)
    substantive = [
        {
            "id": d.id,
            "label": d.label,
            "kind": d.kind,
            "deontic": d.deontic,
            "dyadic": d.dyadic,
        }
        for d in raw_divs
        if d.kind != "missing-encoding"
    ]
    missing_encoding = [d.id for d in raw_divs if d.kind == "missing-encoding"]

    if norm_rules == 0 and paired == 0:
        enc_note = (
            f"All {len(by_id)} encoded provisions are currently ground facts in deontic form "
            "(no conditional norms yet, where deontic vs dyadic detachment differs). "
            "Run `python -m app.rulespec dyadic` to materialize dyadic twins when conditional norms are added."
        )
    elif substantive:
        enc_note = (
            f"{len(substantive)} substantive deontic-vs-dyadic divergence(s) found across {paired} paired "
            "provisions; each signals a textual ambiguity in conditions, exceptions, or priority."
        )
    else:
        enc_note = f"All {paired} paired deontic/dyadic provisions agree syntactically."

    # Reading-level divergences from findings and reconcile.toml
    findings = findings_data.get("findings", [])
    readings = findings_data.get("readings", {})
    by_reading: Counter[str] = Counter()
    for f in findings:
        for rid in f.get("rests_on", {}).get("readings", {}):
            by_reading[rid] += 1

    reading_rows = []
    for rid, info in sorted(readings.items()):
        reading_rows.append({
            "id": rid,
            "title": info.get("title", ""),
            "status": info.get("status", "pending"),
            "decision": info.get("decision"),
            "question": info.get("question", ""),
            "note": info.get("note", ""),
            "dependent_findings": by_reading.get(rid, 0),
        })

    # C3 narrow vs broad reading divergence
    c3_narrow_only = []
    c3_both = []
    for f in findings:
        if f.get("class") == "C3":
            under = (f.get("witness") or {}).get("uncovered_under", [])
            if under == ["narrow"]:
                c3_narrow_only.append(f["id"])
            elif "narrow" in under and "broad" in under:
                c3_both.append(f["id"])

    return {
        "encoding": {
            "total_ids": len(by_id),
            "paired": paired,
            "deontic_only": deontic_only,
            "dyadic_only": dyadic_only,
            "norm_rules": norm_rules,
            "fact_rules": fact_rules,
            "substantive_divergences": substantive,
            "missing_encoding_count": len(missing_encoding),
            "note": enc_note,
        },
        "readings": reading_rows,
        "sensitivity_queries": findings_data.get("sensitivity_queries", 0),
        "c3_breadth_divergence": {
            "narrow_only_count": len(c3_narrow_only),
            "both_readings_count": len(c3_both),
            "narrow_only_ids": c3_narrow_only,
        },
    }
