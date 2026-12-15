# Clause corpus format — `laws-lean/clauses@0`

The extractors in this package turn the raw documents registered in
`data/versions/sources.d/` into clause-level text with stable IDs. The `.rule` files cite these
IDs in `[source].clause`.

## Files

```
data/corpus/np/<kind>/<document_slug>/<lang>.jsonl     # one clause per line, sorted by `seq`
data/corpus/np/<kind>/<document_slug>/<lang>.<tag>.jsonl   # when several versions are kept, e.g. ne.fy2083-84.jsonl
data/corpus/np/lock.d/<extractor>.toml                  # one [[document]] per (document, lang) written
```

- `kind` is `constitution` or `acts`.
- `document_slug` is the slug used in the source register.
- `lang` is `ne` or `en`.
- Files are written by `app.corpus.common.write_clauses` (deterministic: sorted keys, UTF-8, `\n`).
- Re-running an extractor on the same raw bytes must produce byte-identical output.
- The clause files are generated locally and git-ignored, because whole-document text is not
  published until reuse is confirmed. The lock fragments are committed; their sha256 values let
  anyone check that a local rebuild is identical.

## Clause record

| Field | Meaning |
|---|---|
| `id` | Stable clause ID (see below). Unique per (document, lang). The same provision has the same ID in `ne` and `en`. |
| `seq` | Integer document order, starting at 1. |
| `doc` | `document_slug`. |
| `lang` | `ne` or `en`. |
| `level` | `part`, `article`, `section`, `clause`, `subclause`, `item`, `schedule`, `proviso`, `explanation` or `preamble`. |
| `parent` | ID of the enclosing unit, or `null`. |
| `number` | The label as printed, in ASCII digits (`"57"`, `"1"`, `"a"`). |
| `heading` | The heading for articles, sections and schedules, else `null`. |
| `text` | Text of this unit only, without its children, with whitespace normalised to single spaces. |
| `refs` | Clause IDs this text cross-references, as resolved by the extractor, sorted. A reference into another document is `<document_slug>#<id>` (e.g. `constitution-of-nepal-2072#art57`). A reference that cannot be resolved stays as `"?<as printed>"`. |
| `text_quality` | `clean`, or `garbled` when the source's text layer is known to be lossy (e.g. broken Devanagari glyph mapping). Garbled text is kept exactly as extracted and never hand-corrected. |
| `text_normalised` | `null`, or a string: a machine-repaired reading of a garbled `text`, produced by `app.corpus.repair`. It is never the authoritative text (the rule files and citations use `text`), it is `null` when `text_quality` is `clean`, and it is heuristic: expect residual word errors (see `app/corpus/repair.py` for the method and measured accuracy). `text` itself is never altered. |
| `normalised_by` | Present only when `text_normalised` is set: the repair version, e.g. `app.corpus.repair@1`. The repair needs the clean Constitution (`ne.jsonl`) extracted first; without it the suffix `-rules-only` is added and quality is lower. |
| `source` | `{"file": <register local_path>, "sha256": ..., "locator": "p.12" or "para 340"}` |
| `version` | `{"as_of": "<amendment or fiscal-year state this text reflects>"}` |

## Stable IDs

Lowercase, dot-separated, ASCII:

- **Constitution:**
  - parts: `part5`;
  - articles: `art57`, `art57.1`, `art57.1.a`;
  - schedules: `sch5`, `sch5.9` (item 9 of Schedule 5);
  - the preamble: `preamble`.
- **Acts:**
  - sections: `s6`, `s6.2`, `s6.2.a`;
  - inserted sections: `s6a` for 6क;
  - schedules: `sch4`, `sch4.3`.
- **Nepali clause letters** map to Latin by their position in the Devanagari consonant order
  (क→a, ख→b, ग→c …), matching the official English lettering. Use `common.letter_id`.
- **Provisos and explanations:** `s6.2.proviso1` and `s6.2.explanation1`.
- **Repealed or empty slots** keep their ID with `text = ""` and a note in `heading`, so that
  numbering never shifts.

## Lock fragment

Each extractor writes `data/corpus/np/lock.d/<extractor>.toml`. It holds one `[[document]]` per
output file, with:
- `doc`, `lang`, `path`, `clauses` (the count) and `sha256` of the output file;
- `raw_file` and `raw_sha256` of the input;
- `extractor` (module name) and `as_of`.

These fragments are merged into `data/corpus/np/corpus.lock`.
