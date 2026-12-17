"""Argument mapping: attack/defense pairs, strongest counter-arguments, and rights nodes (laws-lean-39m.2).

Design rules (docs/PLAN.md):
  - Every finding carries at least one attack, one defense, and a strongest counter-argument linked
    back to its verbatim clause extract, formal rule(s), and witness.
  - Open-textured rights clauses are represented strictly as `argument-only` nodes (never "verified"
    or `formal`).
  - Deterministic argument construction runs with no LLM calls; optional LLM enrichment produces
    `llm-suggested` edges that remain clearly attributed and never overwrite deterministic entries.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
from pathlib import Path
import re

from app.rulespec.model import RuleFile
from app.translate.draft import CORPUS, ModelError, load_clauses, shown
from .divergence import analyze_divergence


@dataclass
class ArgumentEdge:
    id: str
    stance: str            # "attack" | "defense"
    ground: str            # legal/logical basis slug
    summary: str
    rests_on_rules: list[str] = field(default_factory=list)
    rests_on_readings: list[str] = field(default_factory=list)
    strength: str = "moderate"  # "strong" | "moderate" | "weak"
    status: str = "heuristic"   # "formal" | "heuristic" | "llm-suggested" | "argument-only"
    provenance: dict = field(default_factory=lambda: {"author": "deterministic"})

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class ArgumentNode:
    id: str
    kind: str              # "finding" | "open-textured-right"
    finding_id: str | None
    finding_class: str | None
    title: str
    claim: str
    status: str            # "formal" | "heuristic" | "llm-suggested" | "argument-only"
    verifiable: bool
    witness_summary: str
    clause_refs: list[dict] = field(default_factory=list)
    attacks: list[ArgumentEdge] = field(default_factory=list)
    defenses: list[ArgumentEdge] = field(default_factory=list)
    strongest_counter: str = ""

    def to_dict(self) -> dict:
        d = asdict(self)
        d["attacks"] = [e.to_dict() for e in self.attacks]
        d["defenses"] = [e.to_dict() for e in self.defenses]
        return d


def _clause_refs_for(rule_ids: list[str], files: dict[str, RuleFile]) -> list[dict]:
    refs = []
    seen = set()
    for rid in rule_ids:
        rf = files.get(rid)
        if not rf or rid in seen:
            continue
        seen.add(rid)
        s = rf.header.get("source", {})
        refs.append({
            "rule_id": rid,
            "document": s.get("document", ""),
            "clause": s.get("clause", ""),
            "quote": s.get("text", ""),
            "language": s.get("language", ""),
            "status": rf.status,
        })
    return refs


def _reading_notes(finding: dict, readings: dict[str, dict]) -> list[tuple[str, str]]:
    out = []
    for rid in finding.get("rests_on", {}).get("readings", {}):
        info = readings.get(rid)
        if info and info.get("note"):
            out.append((rid, info["note"]))
    return out


def build_finding_argument(finding: dict, files: dict[str, RuleFile], readings: dict[str, dict]) -> ArgumentNode:
    """Build deterministic attack/defense pairs and strongest counter-argument for one finding."""
    fid = finding["id"]
    cls = finding["class"]
    w = finding.get("witness") or {}
    rule_ids = list(finding.get("rests_on", {}).get("rules", {}).keys())
    reading_ids = list(finding.get("rests_on", {}).get("readings", {}).keys())
    refs = _clause_refs_for(rule_ids, files)
    rnotes = _reading_notes(finding, readings)
    reported_by = ", ".join(finding.get("reported_by", [])) or "checkers"

    attacks: list[ArgumentEdge] = []
    defenses: list[ArgumentEdge] = []
    witness_summary = ""

    if cls == "C2":
        item = w.get("item") or finding["finding"]
        level = w.get("level", "one level")
        other_item = w.get("other_item", "another item")
        other_level = w.get("other_level", "another level")
        edge_rule = w.get("edge_rule") or ""
        edge_conf = w.get("edge_confidence") or "unspecified"
        edge_status = (files[edge_rule].status if edge_rule in files else "unknown")

        witness_summary = (
            f"{item} ({level}) and {other_item} ({other_level}) overlap via {edge_rule or 'ontology edge'} "
            f"(confidence: {edge_conf}) with no active priority rule."
        )
        claim = (
            f"Exclusive competences {item} ({level}) and {other_item} ({other_level}) overlap with no "
            "explicit constitutional priority rule resolving which enactment prevails."
        )

        # Attack 1: Narrowing / pith-and-substance distinction on the overlap edge
        narrow_strength = "strong" if (edge_conf != "high" or edge_status == "llm-suggested") else "moderate"
        attacks.append(ArgumentEdge(
            id=f"{fid}-atk-scope",
            stance="attack",
            ground="scope-narrowing",
            summary=(
                f"A court applying pith-and-substance or narrow construction may separate {item} ({level}) "
                f"from {other_item} ({other_level}) so the two heads operate in distinct spheres "
                f"(the encoded overlap {edge_rule} has confidence '{edge_conf}' and status '{edge_status}')."
            ),
            rests_on_rules=[r for r in [edge_rule] if r],
            rests_on_readings=reading_ids,
            strength=narrow_strength,
        ))

        # Attack 2: Implied statutory/constitutional hierarchy
        attacks.append(ArgumentEdge(
            id=f"{fid}-atk-hierarchy",
            stance="attack",
            ground="implied-hierarchy",
            summary=(
                "Even where Schedules 5, 6, and 8 are formally exclusive, courts or the Coordination Act 2077 "
                "(s3–s5) may read federal/provincial framework standards as prevailing over subordinate enactments "
                "by analogy to Art 57(6)–(7), avoiding an actual deadlock."
            ),
            rests_on_rules=rule_ids,
            rests_on_readings=reading_ids,
            strength="moderate",
        ))

        # Defense 1: Textual exclusivity & silence of Art 57(6)-(7)
        defenses.append(ArgumentEdge(
            id=f"{fid}-def-exclusivity",
            stance="defense",
            ground="textual-exclusivity",
            summary=(
                f"Art 57(1)–(4) vests {level} and {other_level} powers exclusively; Art 57(6)–(7) expressly "
                "resolves conflicts only on concurrent lists (Schedules 7 and 9), leaving exclusive-vs-exclusive "
                "overlaps structurally unprioritized in the text."
            ),
            rests_on_rules=rule_ids,
            rests_on_readings=reading_ids,
            strength="strong",
            status=finding.get("status", "heuristic"),
        ))

        # Defense 2: Independent checker confirmation
        defenses.append(ArgumentEdge(
            id=f"{fid}-def-checkers",
            stance="defense",
            ground="solver-witness",
            summary=f"Confirmed independently by {reported_by} under the encoded rules and ontology.",
            rests_on_rules=rule_ids,
            strength="strong" if len(finding.get("reported_by", [])) >= 2 else "moderate",
            status=finding.get("status", "heuristic"),
        ))

    elif cls == "C3":
        fn = w.get("function") or finding["finding"]
        under = w.get("uncovered_under") or ["narrow"]
        only_narrow = under == ["narrow"]
        witness_summary = f"LGOA s11 function {fn} has no covering Schedule 8/9 item under {', '.join(under)} reading(s)."
        claim = (
            f"Local function {fn} in LGOA s11 is not covered by any enumerated item in Schedule 8 or 9 "
            f"under the {' and '.join(under)} reading(s)."
        )

        if only_narrow:
            attacks.append(ArgumentEdge(
                id=f"{fid}-atk-broad",
                stance="attack",
                ground="purposive-breadth",
                summary=(
                    f"Under the broad reading of Schedules 8 and 9 (C3-breadth), {fn} IS covered as incidental "
                    "to an existing local head — the finding disappears once a purposive reading is adopted."
                ),
                rests_on_rules=rule_ids,
                rests_on_readings=reading_ids,
                strength="strong",
            ))
        else:
            attacks.append(ArgumentEdge(
                id=f"{fid}-atk-delegation",
                stance="attack",
                ground="statutory-delegation",
                summary=(
                    f"Even without a Schedule 8 or 9 anchor, Parliament may lawfully delegate additional "
                    f"administrative functions to municipalities by federal statute (Art 57(4) and LGOA s11(5)); "
                    f"lack of schedule coverage does not make {fn} ultra vires."
                ),
                rests_on_rules=rule_ids,
                rests_on_readings=reading_ids,
                strength="strong",
            ))

        attacks.append(ArgumentEdge(
            id=f"{fid}-atk-ancillary",
            stance="attack",
            ground="incidental-powers",
            summary=(
                "Standard constitutional doctrine treats operational duties necessary to execute enumerated "
                "local services as implied incidental powers even when not named verbatim in a schedule."
            ),
            rests_on_rules=rule_ids,
            rests_on_readings=reading_ids,
            strength="moderate",
        ))

        defenses.append(ArgumentEdge(
            id=f"{fid}-def-enumerated",
            stance="defense",
            ground="enumerated-powers",
            summary=(
                f"Both narrow and broad readings leave {fn} without a Schedule 8/9 anchor, meaning it rests "
                "purely on revocable federal statutory delegation rather than entrenched constitutional competence."
                if not only_narrow
                else f"Under the strict textual (narrow) reading of Schedules 8–9, {fn} lacks an explicit anchor "
                "and requires counsel confirmation of breadth (C3-breadth)."
            ),
            rests_on_rules=rule_ids,
            rests_on_readings=reading_ids,
            strength="strong" if not only_narrow else "moderate",
            status=finding.get("status", "heuristic"),
        ))

    elif cls == "F1":
        inputs = w.get("inputs") or []
        witness_summary = (
            f"IGFA s7(2)/Schedule 4 leaves a revenue-sharing column unassigned on {len(inputs)} "
            f"counterexample input(s) ({finding['finding']})."
        )
        claim = (
            f"IGFA s7(2) and Schedule 4 fail totality for '{finding['finding']}': the statutory formula "
            "gives no rule for distributing the 25% share when no unit exists in that column."
        )

        attacks.append(ArgumentEdge(
            id=f"{fid}-atk-nnrfc",
            stance="attack",
            ground="administrative-residual",
            summary=(
                "In practice, the National Natural Resources and Fiscal Commission (NNRFC) or Federal "
                "Consolidated Fund absorbs or reallocates an empty royalty column via administrative formula "
                "or Art 59(4) fiscal equalization, so no money is left stranded."
            ),
            rests_on_rules=rule_ids,
            rests_on_readings=reading_ids,
            strength="strong",
        ))
        defenses.append(ArgumentEdge(
            id=f"{fid}-def-totality",
            stance="defense",
            ground="statutory-silence",
            summary=(
                f"The enacted text of IGFA s7(2) and Schedule 4 states rigid 50/25/25 shares with no "
                f"statutory fallback clause; {reported_by} independently exhibit concrete counterexamples "
                "where the statutory percentages fail to allocate 100% of the pool."
            ),
            rests_on_rules=rule_ids,
            rests_on_readings=reading_ids,
            strength="strong",
            status=finding.get("status", "heuristic"),
        ))

    else:
        witness_summary = f"Reported by {reported_by} for {finding['finding']}."
        claim = f"{cls} {finding['finding']}: {finding.get('note', '')}"
        attacks.append(ArgumentEdge(
            id=f"{fid}-atk-reading",
            stance="attack",
            ground="reading-alternative",
            summary="An alternative statutory or administrative reading of the underlying clause may resolve the discrepancy.",
            rests_on_rules=rule_ids,
            rests_on_readings=reading_ids,
            strength="moderate",
        ))
        defenses.append(ArgumentEdge(
            id=f"{fid}-def-literal",
            stance="defense",
            ground="solver-witness",
            summary=f"Follows from the literal text as encoded and verified by {reported_by}.",
            rests_on_rules=rule_ids,
            rests_on_readings=reading_ids,
            strength="moderate",
            status=finding.get("status", "heuristic"),
        ))

    # Append any recorded reading notes from reconcile/signoffs as explicit attacks/context
    for rid, note in rnotes:
        attacks.append(ArgumentEdge(
            id=f"{fid}-atk-reading-{rid}",
            stance="attack",
            ground="reading-note",
            summary=f"Reading {rid}: {note}",
            rests_on_readings=[rid],
            strength="strong",
        ))

    # Pick strongest counter-argument (prefer strong reading note or first strong attack)
    strong_attacks = [a for a in attacks if a.strength == "strong"]
    strongest = (strong_attacks[0] if strong_attacks else attacks[0]).summary if attacks else ""

    return ArgumentNode(
        id=f"arg-{fid}",
        kind="finding",
        finding_id=fid,
        finding_class=cls,
        title=f"{cls} {finding['finding']}: {finding.get('note', '')}",
        claim=claim,
        status=finding.get("status", "heuristic"),
        verifiable=True,
        witness_summary=witness_summary,
        clause_refs=refs,
        attacks=attacks,
        defenses=defenses,
        strongest_counter=strongest,
    )


def build_rights_nodes(files: dict[str, RuleFile], corpus_root: Path = CORPUS) -> list[ArgumentNode]:
    """Build argument-only nodes for open-textured rights clauses (never marked 'verified')."""
    nodes: list[ArgumentNode] = []

    # 1. Any .rule explicitly classified as open-textured-right
    for rid, rf in sorted(files.items()):
        if rf.header.get("kind") != "open-textured-right":
            continue
        s = rf.header.get("source", {})
        nodes.append(ArgumentNode(
            id=f"arg-right-{rid}",
            kind="open-textured-right",
            finding_id=None,
            finding_class=None,
            title=rf.header.get("title", rid),
            claim=(
                f"Open-textured rights provision {rid} ({s.get('document', '')} {s.get('clause', '')}): "
                "mapped as competing arguments, never mechanically verified."
            ),
            status="argument-only",
            verifiable=False,
            witness_summary="Not formally verifiable: open-textured rights balancing requires proportionality analysis.",
            clause_refs=[{
                "rule_id": rid,
                "document": s.get("document", ""),
                "clause": s.get("clause", ""),
                "quote": s.get("text", ""),
                "language": s.get("language", ""),
                "status": "argument-only",
            }],
            attacks=[ArgumentEdge(
                id=f"right-{rid}-atk-restriction",
                stance="attack",
                ground="reasonable-restriction",
                summary="State action may be defended under a constitutional proviso allowing reasonable restrictions by law for public order, sovereignty, or proportionality.",
                rests_on_rules=[rid],
                strength="strong",
                status="argument-only",
            )],
            defenses=[ArgumentEdge(
                id=f"right-{rid}-def-core",
                stance="defense",
                ground="fundamental-right-core",
                summary="Restrictions must be strictly necessary, proportionate, and prescribed by enacted law without hollowing out the core fundamental right.",
                rests_on_rules=[rid],
                strength="strong",
                status="argument-only",
            )],
            strongest_counter="Reasonable-restriction provisos permit narrowly tailored statutory limits that pass proportionality review.",
        ))

    # 2. Constitutional rights-limitation reference node grounded in extracted Constitution text (Art 17(2) & Art 273(10))
    con_path = corpus_root / "constitution/constitution-of-nepal-2072/ne.jsonl"
    if con_path.exists():
        con = load_clauses(con_path)
        refs = []
        for cid in ("art17.2.a", "art273.10", "art273.10.proviso1"):
            if cid in con:
                refs.append({
                    "rule_id": f"np.constitution.{cid}",
                    "document": "constitution",
                    "clause": cid,
                    "quote": shown(con[cid]),
                    "language": "ne",
                    "status": "argument-only",
                })
        if refs:
            nodes.append(ArgumentNode(
                id="arg-right-np.constitution.art17-art273",
                kind="open-textured-right",
                finding_id=None,
                finding_class=None,
                title="Constitution Art. 17(2)(a) & Art. 273(10): Freedom of expression vs. emergency suspension",
                claim=(
                    "Open-textured fundamental rights (Part 3, e.g. Art. 17(2)(a) freedom of opinion and expression) "
                    "are subject to reasonable-restriction provisos and emergency suspension under Art. 273(10), "
                    "except for the non-suspendable rights enumerated in Art. 273(10) proviso 1."
                ),
                status="argument-only",
                verifiable=False,
                witness_summary="Argument node only (never verified): proportionality and reasonableness are judicial standards, not decidable axioms.",
                clause_refs=refs,
                attacks=[ArgumentEdge(
                    id="right-art17-atk-emergency",
                    stance="attack",
                    ground="emergency-suspension",
                    summary=(
                        "Art. 273(10) authorizes temporary suspension of Part 3 provisions (including Art. 17(2)(a), "
                        "which is outside proviso 1's protected list) during a proclaimed state of emergency, and "
                        "Art. 17(2) proviso permits reasonable statutory restrictions."
                    ),
                    strength="strong",
                    status="argument-only",
                )],
                defenses=[ArgumentEdge(
                    id="right-art17-def-proportionality",
                    stance="defense",
                    ground="non-suspendable-floor",
                    summary=(
                        "Any restriction under Art. 17(2) proviso must be strictly reasonable and proportionate; "
                        "during emergency, Art. 273(10) proviso 1 bars suspending habeas corpus and core rights "
                        "(Art. 16, 17(2)(c)–(d), 18, 19(2), 20–22, etc.), and Art. 273(12) preserves liability for bad-faith acts."
                    ),
                    strength="strong",
                    status="argument-only",
                )],
                strongest_counter=(
                    "Art. 273(10) expressly permits suspending Art. 17(2)(a) during a valid emergency proclamation, "
                    "while Art. 17(2) proviso permits reasonable statutory restrictions even in ordinary times."
                ),
            ))

    return nodes


def build_argument_map(
    findings_data: dict,
    files: dict[str, RuleFile],
    *,
    dyadic_files: list[RuleFile] | None = None,
    corpus_root: Path = CORPUS,
) -> dict:
    """Build the full Phase 2 argument map + divergence analysis for a run."""
    readings = findings_data.get("readings", {})
    finding_nodes = [build_finding_argument(f, files, readings) for f in findings_data.get("findings", [])]
    rights_nodes = build_rights_nodes(files, corpus_root=corpus_root)
    divergence = analyze_divergence(files, findings_data, dyadic_files=dyadic_files)

    by_finding = {n.finding_id: n.to_dict() for n in finding_nodes if n.finding_id}
    return {
        "summary": {
            "finding_nodes": len(finding_nodes),
            "findings_with_counter_argument": sum(1 for n in finding_nodes if n.strongest_counter),
            "rights_nodes": len(rights_nodes),
            "substantive_encoding_divergences": len(divergence["encoding"]["substantive_divergences"]),
            "reading_disputes": len(divergence["readings"]),
        },
        "nodes": [n.to_dict() for n in finding_nodes],
        "by_finding": by_finding,
        "rights_nodes": [n.to_dict() for n in rights_nodes],
        "divergence": divergence,
    }


def draft_counter_argument(node: dict, *, ask) -> ArgumentEdge:
    """Optionally ask an LLM backend to draft an additional `llm-suggested` counter-argument for one node."""
    quotes = "\n".join(
        f"- {r.get('document', '')} {r.get('clause', '')} ({r.get('rule_id', '')}): {r.get('quote', '')}"
        for r in node.get("clause_refs", [])[:6]
    )
    prompt = (
        "You are a Nepali constitutional and statutory lawyer. Given the formal finding below, write "
        "the single strongest legal counter-argument (attack) that opposing counsel would raise.\n\n"
        f"Finding: {node['title']}\n"
        f"Claim: {node['claim']}\n"
        f"Witness: {node['witness_summary']}\n"
        f"Cited clauses:\n{quotes or '(none)'}\n\n"
        'Answer with JSON only: {"ground": "<short_snake_case_basis>", "strength": "strong|moderate|weak", '
        '"summary": "<concise 2-3 sentence legal counter-argument citing the specific statutory/constitutional basis>"}'
    )
    answer, model = ask(prompt)
    m = re.search(r"\{.*\}", answer, re.S)
    if not m:
        raise ModelError("counter-argument answer has no JSON object")
    parsed = json.loads(m.group(0))
    summary = str(parsed.get("summary", "")).strip()
    if not summary:
        raise ModelError("counter-argument answer has empty summary")
    strength = str(parsed.get("strength", "moderate")).strip().lower()
    if strength not in ("strong", "moderate", "weak"):
        strength = "moderate"
    ground = re.sub(r"[^a-z0-9_-]", "_", str(parsed.get("ground", "llm_counter")).strip().lower()) or "llm_counter"
    return ArgumentEdge(
        id=f"{node['id']}-atk-llm",
        stance="attack",
        ground=ground,
        summary=summary,
        strength=strength,
        status="llm-suggested",
        provenance={"author": "llm", "model": model},
    )
