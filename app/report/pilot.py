"""Render the pilot report as a self-contained HTML document."""

from html import escape

from app.rulesolve import Result
from app.rulespec.model import RuleFile
from app.rulespec.parser import dump_rule


def render(files: list[RuleFile], result: Result) -> str:
    parts = ['''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Article 57 and Schedule 5 | Consistency pilot</title>
<style>
body {max-width: 54rem; margin: auto; padding: 2rem 1rem; color: #172b33;
      font: 1rem/1.55 system-ui, sans-serif; background: #faf9f5}
a {color: #005c66} code, pre {overflow-wrap: anywhere; white-space: pre-wrap}
section {border-top: 1px solid #9eaca9; margin-top: 2rem} li {margin-bottom: .6rem}
blockquote {border-left: 3px solid #708782; margin-left: 0; padding-left: 1rem}
:target {outline: 2px solid #936928; outline-offset: 3px}
</style>
<main><h1>Article 57(1) and Schedule 5, items 2–5</h1>
<p>Nepal Constitution · Z3 consistency pilot · Deontic encoding</p>''']
    if result.core:
        clauses = {a.provision.id: a.provision for a in result.core}
        links = [f'<a href="#{rf.id}">{escape(rf.header["source"]["clause"])}</a>'
                 for rf in clauses.values()]
        parts.append('<h2>UNSAT · Inconsistent pilot rules</h2><p>The seeded fixture contains '
                     'incompatible requirements. See ' + ', '.join(links) +
                     ' and the <a href="#witness">ground witness</a>.</p>')
        parts.append('<section id="witness"><h2>Ground witness</h2><p>Each row is necessary '
                     'for this unsatisfiable core. The arrows show which facts activate a norm.</p><ul>')
        for a in result.core:
            ground = " ∧ ".join(map(str, a.premises))
            ground = (ground + " → " if ground else "") + str(a.head)
            parts.append(f'<li><code>{escape(ground)}</code> · '
                         f'<a href="#rule-{a.rule.label}">{a.rule.label}</a></li>')
        parts.append('</ul><p>The permission for provincial central-bank legislation was inserted '
                     'as a test fault. The opposing prohibition depends on the fixture’s '
                     'interpretation of federal exclusivity. The result applies to these draft '
                     'rules.</p></section>')
    else:
        parts.append('<h2>SAT · The pilot rules are consistent</h2>')
    parts.append('<section><h2>Verbatim fixture clauses and encoded rules</h2>')
    for rf in files:
        src = rf.header["source"]
        start, end = src["span"]
        parts.append(f'<article id="{rf.id}"><h3>{escape(rf.header["title"])}</h3>'
                     f'<blockquote>{escape(src["text"])}</blockquote>'
                     f'<p>{escape(src["translation"])} · {escape(src["version"])} · '
                     f'characters [{start}, {end}) · {escape(rf.status)} · '
                     f'{"verified" if src["verified"] else "unverified excerpt"}</p>')
        if rf.header.get("notes"):
            parts.append(f'<p>{escape(rf.header["notes"])}</p>')
        for rule in rf.rules:
            parts.append(f'<pre id="rule-{rule.label}">{escape(dump_rule(rule))}</pre>')
        parts.append('</article>')
    parts.append('</section></main></html>')
    return "\n".join(parts) + "\n"
