"""Cross-reference graph over the extracted clause files, and the merged corpus.lock.

  python -m app.corpus.graph     merge lock.d/*.toml into corpus.lock, build the reference graph,
                                 write refgraph.json (clause IDs only, no text) and print a summary;
                                 exit 2 if any reference dangles inside the extracted scope

Reference kinds:
- resolved: the target clause exists;
- out_of_scope: the target document or version was only partly extracted (e.g. only Schedule 1
  of the Income Tax Act), so a missing target is expected;
- dangling: the target should exist but does not;
- unresolved: the extractor could not parse the reference (`?<as printed>`).

A schedule's own "relating to Article/section N" line is an *anchor*: it points back at the
provision that brings the schedule in. Anchor edges are counted but kept out of cycle detection, so
that the cycles reported are clauses that genuinely cite each other.
"""

from __future__ import annotations

import json
import re
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

from .common import CORPUS, read_clauses

# Documents whose extraction deliberately covers only part of the text.
PARTIAL = {"np-income-tax-act-2058": "only Schedule 1 is extracted"}
SCHEDULE_ROOT = re.compile(r"^sch\d+$")


def lock_entries(corpus: Path = CORPUS) -> list[dict]:
    out = []
    for f in sorted((corpus / "lock.d").glob("*.toml")):
        out.extend(tomllib.loads(f.read_text(encoding="utf-8"))["document"])
    return sorted(out, key=lambda d: d["path"])


def write_lock(entries: list[dict], corpus: Path = CORPUS) -> Path:
    keys = ("doc", "lang", "path", "clauses", "sha256", "raw_file", "raw_sha256", "as_of", "extractor")
    parts = ["# Merged from data/corpus/np/lock.d/ by app.corpus.graph; do not edit by hand.\n"]
    for d in entries:
        parts.append("[[document]]")
        for k in keys:
            v = d[k]
            parts.append(f"{k} = {v}" if isinstance(v, int) else f"{k} = {json.dumps(str(v), ensure_ascii=False)}")
        parts.append("")
    out = corpus / "corpus.lock"
    out.write_text("\n".join(parts), encoding="utf-8")
    return out


def build(entries: list[dict], root: Path) -> dict:
    files = {}  # path -> (doc, lang, {id: refs})
    for e in entries:
        rows = read_clauses(root / e["path"])
        files[e["path"]] = (e["doc"], e["lang"], {r["id"]: r["refs"] for r in rows})
    by_doc = defaultdict(list)
    for path, (doc, lang, ids) in files.items():
        by_doc[doc].append((lang, path, ids))

    edges, report = [], {"resolved": 0, "anchors": 0, "out_of_scope": [], "dangling": [], "unresolved": []}
    for path, (doc, lang, ids) in sorted(files.items()):
        for cid, refs in ids.items():
            src = f"{path}#{cid}"
            for ref in refs:
                if ref.startswith("?"):
                    report["unresolved"].append({"from": src, "ref": ref})
                    continue
                tdoc, tid = ref.split("#", 1) if "#" in ref else (doc, ref)
                cands = [p for (lg, p, tids) in by_doc.get(tdoc, []) if tid in tids]
                same = [p for p in cands if files[p][1] == lang] or cands
                if tdoc == doc and tid in ids:
                    if SCHEDULE_ROOT.match(cid):
                        report["anchors"] += 1
                    else:
                        edges.append((src, f"{path}#{tid}"))
                    report["resolved"] += 1
                elif same:
                    edges.append((src, f"{same[0]}#{tid}"))
                    report["resolved"] += 1
                elif tdoc in PARTIAL or tdoc not in by_doc:
                    report["out_of_scope"].append({"from": src, "ref": ref,
                                                   "why": PARTIAL.get(tdoc, "document not extracted")})
                else:
                    report["dangling"].append({"from": src, "ref": ref})
    report["edges"] = len(edges)
    report["cycles"] = cycles(edges)
    report["documents"] = [{"path": p, "doc": d, "lang": lg, "clauses": len(ids)}
                           for p, (d, lg, ids) in sorted(files.items())]
    return report


def cycles(edges: list[tuple[str, str]]) -> list[list[str]]:
    """Strongly connected components with more than one clause, or a clause citing itself."""
    graph = defaultdict(list)
    for a, b in edges:
        graph[a].append(b)
    index, low, stack, on, out, counter = {}, {}, [], set(), [], [0]

    def visit(v):  # iterative Tarjan
        work = [(v, iter(graph[v]))]
        index[v] = low[v] = counter[0]
        counter[0] += 1
        stack.append(v)
        on.add(v)
        while work:
            node, it = work[-1]
            for w in it:
                if w not in index:
                    index[w] = low[w] = counter[0]
                    counter[0] += 1
                    stack.append(w)
                    on.add(w)
                    work.append((w, iter(graph[w])))
                    break
                if w in on:
                    low[node] = min(low[node], index[w])
            else:
                work.pop()
                if work:
                    low[work[-1][0]] = min(low[work[-1][0]], low[node])
                if low[node] == index[node]:
                    comp = []
                    while True:
                        w = stack.pop()
                        on.discard(w)
                        comp.append(w)
                        if w == node:
                            break
                    if len(comp) > 1 or node in graph[node]:
                        out.append(sorted(comp))

    for v in list(graph):
        if v not in index:
            visit(v)
    return sorted(out)


def main(argv: list[str] | None = None) -> int:
    root = CORPUS.parents[2]
    entries = lock_entries()
    missing = [e["path"] for e in entries if not (root / e["path"]).is_file()]
    if missing:
        print("clause files missing; run the extractors first:", *missing, sep="\n  ", file=sys.stderr)
        return 1
    lock = write_lock(entries)
    report = build(entries, root)
    out = CORPUS / "refgraph.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{lock.relative_to(root)}: {len(entries)} documents")
    print(f"{out.relative_to(root)}: {report['edges']} edges (+{report['anchors']} schedule anchors), "
          f"{report['resolved']} resolved, "
          f"{len(report['out_of_scope'])} out of scope, {len(report['dangling'])} dangling, "
          f"{len(report['unresolved'])} unresolved, {len(report['cycles'])} cycles")
    return 2 if report["dangling"] else 0


if __name__ == "__main__":
    sys.exit(main())
