"""The static verification report for one run: clickable HTML and JSON, no server.

    reports/published/<run-id>/index.html     Report: the findings, each linked to its rules, readings and witness
                               rules.html     Classify and Encode: every .rule file beside the span it quotes
                               corpus.html    Corpus and Provisions: documents, versions, the reference graph
                               run.html       Run: what each checker did, step by step
                               findings.json  the findings and the run, for other tools

Clause text is not reproduced beyond the short extract each .rule file quotes (whole-document text is
not published; docs/decisions/2026-12-15-raw-corpus-hosting.md). Each rule links to its file in the
repository at the run's commit and to the official source it was taken from.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from html import escape
import json
from pathlib import Path
import tomllib

from app.rulespec.parser import dump_rule

ROOT = Path(__file__).resolve().parents[2]
DISCLAIMER = ("Every finding here is a hypothesis for legal review, not a legal conclusion. A checker reports what "
              "follows from the rules as encoded and the readings adopted; whether the law means that is for a lawyer "
              "and, in the end, a court.")
CLASS = {"C2": "Two exclusive lists of different levels overlap and no rule says which prevails",
         "C3": "A local function in LGOA s11 that no Schedule 8 or 9 item covers",
         "F1": "Money the IGFA gives no rule for (the Act is silent)",
         "F2": "Income Tax Act Schedule 1"}
REASONS = {"no_sch8_or_sch9_item_for_heading": "its LGOA s11 heading names no Schedule 8 or 9 item"}
NAMES = {"lean": "Lean 4", "z3": "Z3", "clingo": "clingo", "catala": "Catala"}
CSS = """
body{max-width:62rem;margin:auto;padding:1.5rem 1rem 4rem;color:#172b33;font:1rem/1.55 system-ui,sans-serif;background:#faf9f5}
a{color:#005c66} code,pre{font:.88rem/1.45 ui-monospace,monospace;overflow-wrap:anywhere;white-space:pre-wrap}
nav{display:flex;gap:1rem;flex-wrap:wrap;border-bottom:1px solid #9eaca9;padding-bottom:.5rem;margin-bottom:1rem}
nav a[aria-current]{font-weight:700;color:#172b33}
.warn{border:2px solid #936928;background:#fff6e5;padding:.75rem 1rem;border-radius:4px}
table{border-collapse:collapse;width:100%;margin:.5rem 0 1rem} th,td{border-bottom:1px solid #d5dcda;padding:.3rem .5rem;text-align:left;vertical-align:top}
th{background:#eef1ef} td.n{text-align:right;font-variant-numeric:tabular-nums}
article{border-top:1px solid #9eaca9;padding:.5rem 0 1rem} article h3{margin:.4rem 0}
blockquote{border-left:3px solid #708782;margin:.3rem 0;padding-left:.8rem}
.tag{display:inline-block;border:1px solid #708782;border-radius:3px;padding:0 .35rem;font-size:.82rem;margin-right:.25rem}
.formal,.genuine,.high,.yes{border-color:#2f6f4f;color:#2f6f4f} .llm-suggested,.low,.no{border-color:#9a3b2f;color:#9a3b2f}
.heuristic,.medium,.not-yet-labelled,.pending{border-color:#936928;color:#7a5520}
:target{outline:2px solid #936928;outline-offset:3px} dl{display:grid;grid-template-columns:max-content 1fr;gap:.15rem 1rem} dt{font-weight:600}
"""
PAGES = [
    ("index.html", "Report"),
    ("arguments.html", "Arguments and divergence"),
    ("rules.html", "Classify and encode"),
    ("corpus.html", "Corpus and provisions"),
    ("run.html", "Run"),
]


def _page(name: str, title: str, meta: dict, body: list[str]) -> str:
    nav = " ".join(f'<a href="{p}"{" aria-current=page" if p == name else ""}>{escape(t)}</a>' for p, t in PAGES)
    return "\n".join([
        "<!doctype html>", '<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">',
        f"<title>{escape(title)} · laws-lean Phase 0 · {escape(meta['run_id'])}</title>", f"<style>{CSS}</style>",
        f"<header><p>laws-lean · Phase 0 chapter · run <code>{escape(meta['run_id'])}</code> · commit "
        f"<code>{escape(meta['commit'])}</code></p><nav>{nav}</nav></header>",
        f'<main><h1>{escape(title)}</h1><p class="warn" role="note"><strong>Not legal advice.</strong> {escape(DISCLAIMER)}</p>',
        *body, "</main></html>", ""])


def _tag(text: str, cls: str | None = None) -> str:
    c = (cls or text).replace(" ", "-")
    return f'<span class="tag {escape(c)}">{escape(text)}</span>'


def rule_anchor(rule_id: str) -> str:
    return "rule-" + rule_id


def _rule_link(rule_id: str, files: dict) -> str:
    rf = files.get(rule_id)
    label = rf.header.get("title", rule_id) if rf else rule_id
    return f'<a href="rules.html#{escape(rule_anchor(rule_id))}">{escape(rule_id)}</a> <small>{escape(label)}</small>'


def _reading_link(rid: str) -> str:
    return f'<a href="index.html#reading-{escape(rid)}">{escape(rid)}</a>'


# --- sources -------------------------------------------------------------------------------------
def lock_entries() -> list[dict]:
    return tomllib.loads((ROOT / "data/corpus/np/corpus.lock").read_text(encoding="utf-8"))["document"]


def sources() -> dict[str, dict]:
    out = {}
    for p in sorted((ROOT / "data/versions/sources.d").glob("*.toml")):
        for s in tomllib.loads(p.read_text(encoding="utf-8")).get("source", []):
            if s.get("local_path"):
                out[s["local_path"]] = s
    return out


def source_for(rf, lock: list[dict], srcs: dict) -> tuple[dict | None, dict | None]:
    """The corpus.lock entry and the registered source a rule's quote comes from."""
    s = rf.header.get("source", {})
    doc, lang = s.get("document", ""), s.get("language", "")
    cands = [e for e in lock if e["doc"].startswith(doc) and e["lang"] == lang]
    rel = str(rf.path.relative_to(ROOT)) if rf.path and rf.path.is_relative_to(ROOT) else ""
    if len(cands) > 1:
        cands = [e for e in cands if any(part in e["path"] for part in rel.split("/") if part.startswith("fy"))] or cands
    e = cands[0] if cands else None
    return e, srcs.get(e.get("raw_file", "")) if e else None


# --- pages ---------------------------------------------------------------------------------------
def _witness(f: dict, files: dict) -> str:
    w = f.get("witness") or {}
    if w.get("kind") == "conflict" and w.get("item"):
        conf = f" (ontology confidence: {escape(str(w['edge_confidence']))})" if w.get("edge_confidence") else ""
        return (f"<p><strong>Conflict witness.</strong> {escape(w['item'])} is listed exclusively to the "
                f"<em>{escape(w['level'])}</em> ({_rule_link(w['rule'].split('#')[0], files)}) and "
                f"{escape(w['other_item'])} exclusively to the <em>{escape(w['other_level'])}</em> "
                f"({_rule_link(w['other_rule'].split('#')[0], files)}). The ontology edge "
                f"{_rule_link(w['edge_rule'], files)} says they overlap{conf}. No priority rule in force "
                f"(Art 57(6), 57(7)) decides between them: {escape(w.get('why', ''))}.</p>")
    if w.get("kind") == "conflict":
        return f"<p><strong>Witness.</strong> Lean reports the edge {_rule_link(w['edge_rule'], files) if w.get('edge_rule') else ''}; clingo gives no conflict for it.</p>"
    if w.get("kind") == "uncovered":
        readers = "; ".join((f"recorded as uncovered in {_rule_link(r, files)}" + (" (one reader only)" if r.endswith(".c3-breadth") else "")) if r in files
                            else escape(REASONS.get(r, r)) for r in w["found_by_reading_of"]) or "—"
        return (f"<p><strong>Witness.</strong> Function <code>{escape(w['function'])}</code> names no Schedule 8 or 9 "
                f"item that covers it under the {' and '.join(escape(x) for x in w['uncovered_under'])} "
                f"reading{'s' if len(w['uncovered_under']) > 1 else ''} of item breadth. Why: {readers}.</p>")
    if w.get("kind") == "no answer":
        rows = "".join(f"<li><code>{escape(json.dumps(i['input'], ensure_ascii=False))}</code> under "
                       f"<code>{escape(json.dumps(i['readings'], ensure_ascii=False))}</code>: no answer for "
                       f"<code>{escape(json.dumps(i.get('no_answer_for'), ensure_ascii=False))}</code></li>" for i in w["inputs"])
        return f"<p><strong>Counterexample (Z3).</strong> Inputs for which the rules give no answer:</p><ul>{rows}</ul>"
    return ""


def _catala_note(f: dict) -> str:
    if "catala" in f["checkers_covering"]:
        return ""
    if f["class"] in ("C2", "C3"):
        return " " + _tag("Catala: does not encode slice C", "kind")
    return " " + _tag("Catala: not run", "pending")


def _finding(f: dict, files: dict, rd: dict, arg_node: dict | None = None) -> str:
    agree = " ".join(_tag(f"{NAMES[c]}: {'reports' if c in f['reported_by'] else 'silent'}", "yes" if c in f["reported_by"] else "no")
                     for c in f["checkers_covering"])
    rules = "".join(f"<li>{_rule_link(r, files)} {_tag(s)}</li>" for r, s in f["rests_on"]["rules"].items())
    reads = "".join(f"<li>{_reading_link(r)} {escape(rd.get(r, {}).get('title', ''))} {_tag(s)}</li>"
                    for r, s in f["rests_on"]["readings"].items()) or "<li>none</li>"
    if arg_node and arg_node.get("strongest_counter"):
        ca = (
            f"<p><strong>Strongest counter-argument.</strong> {escape(arg_node['strongest_counter'])} "
            f'<a href="arguments.html#{escape(arg_node["id"])}">Attack/defense map ({len(arg_node["attacks"])} attacks, '
            f'{len(arg_node["defenses"])} defenses)</a></p>'
        )
    else:
        counter = [rd[r] for r in f["rests_on"]["readings"] if r in rd and rd[r].get("note")]
        ca = "".join(f"<p><strong>Strongest counter-argument ({escape(r['id'])}).</strong> {escape(r['note'])}</p>" for r in counter)
    return (f'<article id="{escape(f["id"])}"><h3>{escape(f["class"])} {escape(f["finding"])}: {escape(f["note"])}</h3>'
            f"<p>{_tag(f['label'])} {_tag('status: ' + f['status'], f['status'])} {_tag('confidence: ' + f['confidence'], f['confidence'])}"
            f" · {agree}{_catala_note(f)}</p>"
            f"{_witness(f, files)}<p><strong>Rests on these rules:</strong></p><ul>{rules}</ul>"
            f"<p><strong>And these readings:</strong></p><ul>{reads}</ul>{ca}</article>")


def index_page(meta: dict, F: dict, files: dict, arg_map: dict | None = None) -> str:
    findings, rd = F["findings"], F["readings"]
    by_finding = (arg_map or {}).get("by_finding", {})
    labels = Counter(f["label"] for f in findings)
    B = [f"<p>{len(findings)} findings on the Phase 0 chapter: {labels['genuine']} genuine (every rule and reading they rest on is "
         f"signed), {labels['not yet labelled']} not yet labelled (they rest on an unsigned rule or a pending reading), "
         f"{labels['false']} dismissed. Labels come from the existing sign-offs, not from this run.</p>",
         "<h2>Per checker</h2><table><tr><th>Checker</th><th>Findings reported</th><th>Genuine</th><th>Not yet labelled</th>"
         "<th>Dismissed</th><th>Precision</th><th>Genuine findings it missed</th></tr>"]
    for c, p in F["precision"].items():
        pr = f"{p['precision']:.0%}" if p["precision"] is not None else "—"
        B.append(f"<tr><td>{NAMES[c]}</td><td class=n>{p['reported']}</td><td class=n>{p['genuine']}</td>"
                 f"<td class=n>{p['not_yet_labelled']}</td><td class=n>{p['false']}</td><td class=n>{pr}</td>"
                 f"<td class=n>{len(p['genuine_missed'])}</td></tr>")
    if "catala" not in F["precision"]:
        B.append("<tr><td>Catala</td><td colspan=6>not run in this report (catala not installed)</td></tr>")
    B.append("</table><p>Catala, the readable twin, encodes only the fiscal slices (F1, F2); Lean and clingo cover "
             "slice C, and Lean, Z3 and Catala the fiscal slices.</p>")
    B.append("<p>Confidence is <em>high</em> when a finding is genuine and every checker that covers its class reports it; "
             "<em>medium</em> when one is silent, or when it is not yet labelled but the checkers agree; <em>low</em> otherwise. "
             "Status is <em>formal</em> when every rule and reading it rests on is signed, <em>llm-suggested</em> when it "
             "rests on a rule an LLM suggested that nobody has signed, and <em>heuristic</em> otherwise.</p>")
    by = defaultdict(list)
    for f in findings:
        by[f["class"]].append(f)
    B.append("<h2>Findings</h2><ul>" + "".join(
        f'<li><a href="#class-{c}">{c}: {escape(CLASS[c])}</a> ({len(by[c])})</li>' for c in CLASS if c in by) + "</ul>")
    if "F2" not in by:
        B.append(f"<p>No checker reports an F2 finding (Income Tax Act Schedule 1) under the adopted readings. Z3 refutes "
                 f"{F.get('sensitivity_queries', 0)} property queries under alternative or pending readings; those show "
                 f"how much the answer depends on a reading and are not findings.</p>")
    for c in CLASS:
        if c not in by:
            continue
        B.append(f'<section id="class-{c}"><h2>{c}: {escape(CLASS[c])}</h2>')
        B += [_finding(f, files, rd, by_finding.get(f["id"])) for f in sorted(by[c], key=lambda f: (f["label"] != "genuine", f["finding"]))]
        B.append("</section>")
    dismissed_f = [f for f in findings if f["label"] == "false"]
    dismissed_r = sorted(i for i, rf in files.items() if rf.status == "dismissed")
    B.append('<section id="dismissed"><h2>Dismissed</h2>')
    B.append("<p>Findings a checker reports that rest on a dismissed rule or a rejected reading: "
             + (", ".join(f'<a href="#{escape(f["id"])}">{escape(f["id"])}</a>' for f in dismissed_f) or "none") + ".</p>")
    B.append("<p>Rules dismissed at sign-off: " + (", ".join(_rule_link(r, files) for r in dismissed_r) or "none") + ".</p></section>")
    B.append('<section id="readings"><h2>Readings</h2><p>Where the text admits more than one reading, the encoding '
             "follows one and records it here. A signed reading was chosen at sign-off; a pending one waits for counsel.</p>")
    for r in rd.values():
        B.append(f'<article id="reading-{escape(r["id"])}"><h3>{escape(r["id"])}: {escape(r["title"])}</h3>'
                 f"<p>{_tag(r['status'])}" + (f" adopted: <code>{escape(str(r['decision']))}</code>" if r.get("decision") else "")
                 + f"</p><p>{escape(r['question'])}</p>" + (f"<p>{escape(r['note'])}</p>" if r.get("note") else "") + "</article>")
    B.append("</section>")
    return _page("index.html", "Verification report", meta, B)


def rules_page(meta: dict, files: dict, repo_url: str | None) -> str:
    lock, srcs = lock_entries(), sources()
    kinds = defaultdict(Counter)
    for rf in files.values():
        kinds[rf.header.get("kind", "—")][rf.status] += 1
    sts = sorted({s for c in kinds.values() for s in c})
    B = ['<section id="classify"><h2>Classify</h2><p>Each provision\'s kind is set in its .rule file when it is written '
         "and checked at sign-off; there is no automatic classifier yet, so no classifier confidence is reported.</p>",
         "<table><tr><th>Kind</th>" + "".join(f"<th>{escape(s)}</th>" for s in sts) + "<th>Total</th></tr>"]
    for k, c in sorted(kinds.items()):
        B.append(f"<tr><td>{escape(k)}</td>" + "".join(f"<td class=n>{c[s]}</td>" for s in sts) + f"<td class=n>{sum(c.values())}</td></tr>")
    B.append("</table></section>")
    groups = defaultdict(list)
    for i, rf in sorted(files.items()):
        rel = str(rf.path.relative_to(ROOT)) if rf.path else ""
        groups["/".join(rel.split("/")[3:5]) if rel.startswith("data/rules/np/") else "other"].append((i, rf, rel))
    B.append('<section id="encode"><h2>Encode</h2><p>Every rule beside the clause text it quotes. The quote is the span '
             "the rule cites, checked character for character against the extracted corpus by "
             "<code>tests/test_rule_sources.py</code>.</p><ul>"
             + "".join(f'<li><a href="#group-{escape(g)}">{escape(g)}</a> ({len(v)})</li>' for g, v in sorted(groups.items())) + "</ul>")
    for g, items in sorted(groups.items()):
        B.append(f'<h3 id="group-{escape(g)}">{escape(g)}</h3>')
        for i, rf, rel in items:
            s = rf.header.get("source", {})
            e, src = source_for(rf, lock, srcs)
            span = s.get("span", ["?", "?"])
            links = []
            if repo_url and rel:
                links.append(f'<a href="{escape(repo_url)}/blob/{escape(meta["commit_full"])}/{escape(rel)}">.rule file</a>')
            if src:
                links.append(f'<a href="{escape(src.get("official_url") or src.get("listing_url", ""))}">official source</a>'
                             f" <small>({escape(src.get('publisher', ''))})</small>")
            so = rf.header.get("signoff") or {}
            B.append(f'<article id="{escape(rule_anchor(i))}"><h4>{escape(rf.header.get("title", i))}</h4>'
                     f"<p><code>{escape(i)}</code> {_tag(rf.status)} {_tag(rf.header.get('kind', '—'), 'kind')}"
                     + (f" signed {escape(str(so.get('date')))}" if so.get("date") else "") + "</p>"
                     f'<blockquote lang="{escape(s.get("language", ""))}">{escape(s.get("text", ""))}</blockquote>'
                     f"<dl><dt>Clause</dt><dd>{escape(e['doc'] if e else s.get('document', ''))} "
                     f"<code>{escape(s.get('clause', ''))}</code>, characters [{span[0]}, {span[1]}) of the "
                     f"{escape(s.get('language', ''))} text, version {escape(str(s.get('version', '')))}"
                     + (f"; corpus text: {escape(e['as_of'])}" if e and e.get("as_of") else "") + "</dd>"
                     f"<dt>Links</dt><dd>{' · '.join(links) or '—'}</dd></dl>"
                     + (f"<p>{escape(rf.header['notes'])}</p>" if rf.header.get("notes") else "")
                     + "".join(f'<pre id="{escape(rule_anchor(i))}--{escape(r.label)}">{escape(dump_rule(r))}</pre>' for r in rf.rules)
                     + "</article>")
    B.append("</section>")
    return _page("rules.html", "Classify and encode", meta, B)


def corpus_page(meta: dict) -> str:
    from app.corpus.amendments import analyze_corpus_scale

    lock, srcs = lock_entries(), sources()
    scale = analyze_corpus_scale()
    G = json.loads((ROOT / "data/corpus/np/refgraph.json").read_text(encoding="utf-8"))
    B = ['<section id="corpus"><h2>Corpus</h2><p>Each document as extracted, pinned in <code>data/corpus/np/corpus.lock</code> '
         "by the checksum of its clause text and of the source file. Only the Nepali text is authoritative; English "
         "versions are translations.</p><table><tr><th>Document</th><th>Language</th><th>Clauses</th><th>As of</th>"
         "<th>Source</th><th>Text sha256</th></tr>"]
    for e in lock:
        s = srcs.get(e.get("raw_file", ""), {})
        url = s.get("official_url") or s.get("listing_url")
        src = (f'<a href="{escape(url)}">{escape(s.get("publisher", "source"))}</a>' if url else "—") + \
              (" (official)" if s.get("official") else " (unofficial)" if s else "")
        B.append(f"<tr><td>{escape(e['doc'])}</td><td>{escape(e['lang'])}</td><td class=n>{e['clauses']}</td>"
                 f"<td>{escape(e.get('as_of', ''))}</td><td>{src}</td><td><code>{escape(e['sha256'][:16])}…</code></td></tr>")
    B.append("</table></section>")

    B += [
        '<section id="coverage"><h2>Corpus encoding coverage</h2>'
        "<p>Encoded clause coverage across the authoritative Nepali documents in <code>corpus.lock</code>.</p>"
        "<table><tr><th>Document</th><th>Version</th><th>Encoded / total clauses</th><th>Coverage</th>"
        "<th>Rules (formal / llm-suggested)</th><th>Drafting slices</th></tr>",
    ]
    for c in scale["coverage"]:
        sl = ", ".join(f"<code>{escape(x)}</code>" for x in c["drafting_slices"]) or "—"
        B.append(
            f"<tr><td>{escape(c['doc'])}</td><td>{escape(c['as_of'])}</td>"
            f"<td class=n>{c['encoded_clauses']} / {c['total_clauses']}</td>"
            f"<td class=n>{c['coverage_pct']:.1f}%</td>"
            f"<td class=n>{c['rule_files']} ({c['formal']} / {c['llm_suggested']})</td>"
            f"<td>{sl}</td></tr>"
        )
    B.append("</table></section>")

    B.append('<section id="amendments"><h2>Amendments and version tracking</h2>')
    if scale["version_diffs"]:
        B.append(
            "<table><tr><th>Document</th><th>From → To</th><th>Clauses (+ / − / ~)</th><th>Encoded rule diffs</th></tr>"
        )
        for d in scale["version_diffs"]:
            B.append(
                f"<tr><td>{escape(d['doc'])} ({escape(d['lang'])})</td>"
                f"<td>{escape(d['from_version'])} → {escape(d['to_version'])}</td>"
                f"<td class=n>+{len(d['clauses_added'])} / −{len(d['clauses_removed'])} / ~{len(d['clauses_changed'])}</td>"
                f"<td class=n>{len(d['rule_diffs'])} clauses</td></tr>"
            )
        B.append("</table>")
    else:
        B.append("<p>No multi-version documents pinned yet.</p>")

    if scale["translation_lags"]:
        B.append("<h3>Translation version lag</h3><ul>")
        for lag in scale["translation_lags"]:
            B.append(
                f"<li><strong>{escape(lag['doc'])}</strong>: authoritative Nepali is at "
                f"<code>{escape(lag['ne_as_of'])}</code> while English translation is at "
                f"<code>{escape(lag['en_as_of'])}</code>.</li>"
            )
        B.append("</ul>")
    B.append("</section>")
    short = lambda x: escape(x.replace("data/corpus/np/", "").replace(".jsonl", ""))
    B += ['<section id="provisions"><h2>Provisions</h2>',
          f"<p>{G['edges']} cross-references between clauses ({G['resolved']} resolved, {len(G['out_of_scope'])} pointing "
          f"outside the extracted text, {len(G['dangling'])} dangling, {len(G['unresolved'])} the extractor could not parse), "
          f"plus {G['anchors']} schedule anchors.</p>",
          f'<h3 id="dangling">Dangling references ({len(G["dangling"])})</h3><ul>'
          + ("".join(f"<li><code>{short(json.dumps(d, ensure_ascii=False))}</code></li>" for d in G["dangling"]) or "<li>none</li>") + "</ul>",
          f'<h3 id="unresolved">Unresolved references ({len(G["unresolved"])})</h3><ul>'
          + "".join(f"<li><code>{short(u['from'])}</code> cites “{escape(u['ref'])}”</li>" for u in G["unresolved"]) + "</ul>",
          f'<h3 id="cycles">Cross-reference cycles ({len(G["cycles"])})</h3><p>Clauses that cite each other, directly or '
          "through others. Usually harmless (a rule and its exception), listed for review.</p><ul>"
          + "".join(f"<li>{' ↔ '.join(f'<code>{short(x)}</code>' for x in c)}</li>" for c in G["cycles"]) + "</ul>",
          f'<h3 id="out-of-scope">Outside the extracted text ({len(G["out_of_scope"])})</h3><ul>'
          + "".join(f"<li><code>{short(o['from'])}</code> → {escape(o['ref'])}: {escape(o['why'])}</li>" for o in G["out_of_scope"])
          + "</ul></section>"]
    return _page("corpus.html", "Corpus and provisions", meta, B)


def run_page(meta: dict, S: dict) -> str:
    B = ["<h2>Steps</h2><table><tr><th>Step</th><th>Result</th><th>Exit</th><th>Seconds</th></tr>"]
    for s in meta["steps"]:
        B.append(f"<tr><td>{escape(s['name'])}</td><td>{escape(s.get('result', ''))}</td><td class=n>{s.get('rc', '')}</td>"
                 f"<td class=n>{s.get('seconds', '')}</td></tr>")
    B.append("</table>")
    L, Z, C = S.get("lean"), S.get("z3"), S.get("clingo")
    if L:
        props = Counter(p["status"] for p in L.get("properties", []))
        B.append(f"<h2>Lean 4</h2><dl><dt>Theorems</dt><dd>{L['axioms']['theorems']}, {L['axioms']['sorry']} unproved (sorry), "
                 f"{sum(len(v) for v in L['axioms']['disallowed'].values())} using a disallowed axiom</dd>"
                 f"<dt>Generated data current</dt><dd>{'yes' if L['data_current'] else 'no: ' + escape(', '.join(L['stale_data']))}</dd>"
                 f"<dt>Signed cases</dt><dd>{L['cases']['correct']}/{L['cases']['compared']} answered as signed "
                 f"({L['cases']['answered']} answers)</dd><dt>Properties</dt><dd>"
                 + escape(", ".join(f"{n} {k}" for k, n in sorted(props.items()))) + "</dd></dl>")
    if Z:
        t, cs = Z["totality"], Z["cases"]
        pr = Z.get("properties") or {}
        cc = pr.get("lean_cross_check") or {}
        B.append(f"<h2>Z3 (fiscal slices)</h2><dl><dt>Totality</dt><dd>{t['checked'] - len(t['failing'])}/{t['checked']} inputs "
                 f"have exactly one answer; {len(t['known_gaps'])} known gaps (see the F1 findings)</dd>"
                 f"<dt>Signed cases</dt><dd>{cs['correct']}/{cs['compared']}</dd>"
                 f"<dt>Agreement with Lean</dt><dd>{(Z.get('lean') or {}).get('compared', '—')} answers compared, "
                 f"{len((Z.get('lean') or {}).get('disagree', []))} differ</dd>"
                 f"<dt>Property queries</dt><dd>{pr.get('queries', '—')}; Lean theorems cross-checked: "
                 f"{cc.get('agree', '—')}/{cc.get('checks', '—')} agree</dd></dl>")
    if C:
        cs, u = C["cases"], C["unprioritised_conflicts"]
        cc = C["properties"].get("lean_cross_check") or {}
        B.append(f"<h2>clingo (slice C)</h2><dl><dt>Signed cases</dt><dd>{cs['correct']}/{cs['compared']}</dd>"
                 f"<dt>Agreement with Lean</dt><dd>{(C.get('lean') or {}).get('compared', '—')} answers compared, "
                 f"{len((C.get('lean') or {}).get('disagree', []))} differ; C1–C4 theorems {cc.get('agree', '—')}/{cc.get('claims', '—')} agree</dd>"
                 f"<dt>Unprioritised conflicts</dt><dd>{len(u['exclusive_lists'])} between exclusive lists (the C2 findings), "
                 f"{len(u['concurrent'])} on concurrent lists</dd></dl>")
    K = S.get("catala")
    if K:
        rnd = K.get("random") or {"years": {}}
        B.append("<h2>Catala (fiscal slices, the readable twin)</h2><dl>"
                 f"<dt>Signed cases</dt><dd>{K['cases']['compared']} entries answered; Lean and Catala differ on "
                 f"{len(K['cases']['differ'])}; Catala differs from the signed outcome on {len(K['cases']['catala_wrong'])}</dd>"
                 + "".join(f"<dt>Random incomes, FY {escape(y)}</dt><dd>{r['compared']} answers (incomes × statuses) compared, "
                           f"{len(r['differ'])} differ</dd>" for y, r in rnd["years"].items())
                 + f"<dt>Differences in all</dt><dd>{K['differences']}</dd></dl>")
    else:
        B.append("<p>Catala was not run (not installed on the machine that made this report).</p>")
    return _page("run.html", "Run", meta, B)


def arguments_page(meta: dict, arg_map: dict, files: dict) -> str:
    div = arg_map["divergence"]
    enc = div["encoding"]
    c3 = div["c3_breadth_divergence"]
    s = arg_map["summary"]

    B = [
        f"<p>Phase 2 argument map and divergence view: <strong>{s['finding_nodes']}</strong> finding argument nodes "
        f"({s['findings_with_counter_argument']} with a strongest counter-argument), "
        f"<strong>{s['rights_nodes']}</strong> open-textured rights nodes (argument-only, never verified), "
        f"<strong>{s['substantive_encoding_divergences']}</strong> substantive deontic/dyadic encoding divergence(s), "
        f"and <strong>{s['reading_disputes']}</strong> recorded legal reading dispute(s).</p>",
        '<section id="divergence"><h2>Encoding and reading divergence</h2>',
        "<h3>Deontic vs. dyadic encodings</h3>",
        f"<p>{escape(enc['note'])}</p>",
        "<dl>"
        f"<dt>Provisions</dt><dd>{enc['total_ids']} total ({enc['paired']} paired, {enc['deontic_only']} deontic-only, {enc['dyadic_only']} dyadic-only)</dd>"
        f"<dt>Rule heads</dt><dd>{enc['fact_rules']} ground facts, {enc['norm_rules']} norms</dd>"
        f"<dt>Substantive divergences</dt><dd>{len(enc['substantive_divergences'])}</dd>"
        "</dl>",
    ]
    if enc["substantive_divergences"]:
        B.append("<table><tr><th>Provision</th><th>Rule</th><th>Kind</th><th>Deontic</th><th>Dyadic</th></tr>")
        for d in enc["substantive_divergences"]:
            B.append(
                f"<tr><td>{escape(d['id'])}</td><td><code>{escape(d.get('label') or '—')}</code></td>"
                f"<td>{_tag(d['kind'], 'heuristic')}</td><td><code>{escape(str(d.get('deontic') or '—'))}</code></td>"
                f"<td><code>{escape(str(d.get('dyadic') or '—'))}</code></td></tr>"
            )
        B.append("</table>")

    B += [
        "<h3>Reading-level divergences</h3>",
        f"<p>Competence C3 breadth split: <strong>{c3['narrow_only_count']}</strong> finding(s) appear only under the narrow "
        f"reading of Schedules 8–9 (disappearing under broad) and <strong>{c3['both_readings_count']}</strong> persist under both. "
        f"Fiscal Z3 sensitivity: <strong>{div.get('sensitivity_queries', 0)}</strong> property queries flip under alternative readings.</p>",
        "<table><tr><th>Reading</th><th>Status</th><th>Adopted</th><th>Dependent findings</th><th>Question</th></tr>",
    ]
    for r in div["readings"]:
        B.append(
            f"<tr><td>{_reading_link(r['id'])} {escape(r['title'])}</td><td>{_tag(r['status'])}</td>"
            f"<td><code>{escape(str(r.get('decision') or '—'))}</code></td>"
            f"<td class=n>{r['dependent_findings']}</td><td>{escape(r['question'])}</td></tr>"
        )
    B.append("</table></section>")

    B.append(
        '<section id="rights"><h2>Open-textured rights (argument nodes — never verified)</h2>'
        "<p>Constitutional rights clauses are open-textured standards subject to proportionality and reasonable-restriction "
        "provisos. They are mapped here as competing arguments, never mechanically certified.</p>"
    )
    for node in arg_map.get("rights_nodes", []):
        B.append(_render_arg_node(node, files))
    if not arg_map.get("rights_nodes"):
        B.append("<p>No open-textured rights nodes in this corpus slice.</p>")
    B.append("</section>")

    B.append('<section id="finding-arguments"><h2>Finding attack and defense map</h2>')
    for node in arg_map.get("nodes", []):
        B.append(_render_arg_node(node, files))
    B.append("</section>")
    return _page("arguments.html", "Arguments and divergence", meta, B)


def _render_arg_node(node: dict, files: dict) -> str:
    fid = node.get("finding_id")
    back = f' · <a href="index.html#{escape(fid)}">View finding in report</a>' if fid else ""
    verify_tag = _tag("argument-only · never verified", "pending") if not node.get("verifiable", True) else _tag("status: " + node["status"], node["status"])
    quotes = "".join(
        f"<li>{(_rule_link(r['rule_id'], files) if r['rule_id'] in files else '<code>' + escape(r['rule_id']) + '</code>')} "
        f"({escape(r.get('document', ''))} <code>{escape(r.get('clause', ''))}</code>)"
        + (f'<blockquote lang="{escape(r.get("language", ""))}">{escape(r["quote"])}</blockquote>' if r.get("quote") else "")
        + "</li>"
        for r in node.get("clause_refs", [])
    )
    attacks = "".join(
        f"<li>{_tag('attack', 'llm-suggested')} {_tag(e['ground'], 'kind')} {_tag(e['strength'], e['strength'])} "
        f"{escape(e['summary'])}</li>"
        for e in node.get("attacks", [])
    )
    defenses = "".join(
        f"<li>{_tag('defense', 'formal')} {_tag(e['ground'], 'kind')} {_tag(e['strength'], e['strength'])} "
        f"{escape(e['summary'])}</li>"
        for e in node.get("defenses", [])
    )
    return (
        f'<article id="{escape(node["id"])}"><h3>{escape(node["title"])}</h3>'
        f"<p>{verify_tag}{back}</p>"
        f"<p><strong>Claim.</strong> {escape(node['claim'])}</p>"
        f"<p><strong>Witness.</strong> {escape(node['witness_summary'])}</p>"
        f"<p><strong>Strongest counter-argument.</strong> {escape(node['strongest_counter'])}</p>"
        f"<p><strong>Attacks ({len(node.get('attacks', []))}):</strong></p><ul>{attacks}</ul>"
        f"<p><strong>Defenses ({len(node.get('defenses', []))}):</strong></p><ul>{defenses}</ul>"
        + (f"<p><strong>Cited clauses:</strong></p><ul>{quotes}</ul>" if quotes else "")
        + "</article>"
    )


def write(run_dir: Path, out_dir: Path, repo_url: str | None) -> list[Path]:
    from app.argue.map import build_argument_map
    from app.report.findings import rule_files
    meta = json.loads((run_dir / "meta.json").read_text(encoding="utf-8"))
    F = json.loads((run_dir / "findings.json").read_text(encoding="utf-8"))
    S = {n: json.loads((run_dir / f"{n}.json").read_text(encoding="utf-8")) for n in ("lean", "z3", "clingo", "catala") if (run_dir / f"{n}.json").exists()}
    files = rule_files()
    arg_map = build_argument_map(F, files)
    out_dir.mkdir(parents=True, exist_ok=True)
    pages = {
        "index.html": index_page(meta, F, files, arg_map),
        "arguments.html": arguments_page(meta, arg_map, files),
        "rules.html": rules_page(meta, files, repo_url),
        "corpus.html": corpus_page(meta),
        "run.html": run_page(meta, S),
        "findings.json": json.dumps({"disclaimer": DISCLAIMER, "run": meta, **F}, indent=1, ensure_ascii=False) + "\n",
        "arguments.json": json.dumps({"disclaimer": DISCLAIMER, "run": meta, **arg_map}, indent=1, ensure_ascii=False) + "\n",
    }
    written = []
    for name, text in pages.items():
        (out_dir / name).write_text(text, encoding="utf-8")
        written.append(out_dir / name)
    return written
