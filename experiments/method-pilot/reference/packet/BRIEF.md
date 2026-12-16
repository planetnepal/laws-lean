# Reading brief: independent legal reading of pinned provisions

You are one legal reader in a method pilot that will encode Nepali law in several formal tools
(Lean 4, Z3, clingo, Catala). Your reading becomes part of the reference interpretation that every
tool is tested against, so it must be careful, explicit and traceable to the source text. You are
not encoding anything. You are stating, provision by provision, what the law says and what a
formal model must capture.

`protocol.md` in this folder is the pilot protocol. Read sections 2, 3, 4 and 5. Section 3 lists the
disputes already known. Section 5 lists the properties the encodings will check, so your reading
must give them what they need.

## Sources and how to weigh them

- The **Nepali text is authoritative**. English is an aid only.
- `clauses.jsonl` in your slice folder has one record per clause:
  - `id` is the stable clause ID;
  - `text` is the extracted Nepali;
  - `text_quality` is `clean` or `garbled`;
  - `text_normalised` is a machine repair of garbled text;
  - `source` gives the file and page;
  - `en_lawcommission` is the Law Commission English, for the Constitution only.
- **Garbled text.** When `text_quality` is `garbled`, the text layer is broken and
  `text_normalised` contains real errors. For example, "दश" (ten) can come out as "दि", which
  changes the numbers. For every garbled clause you rely on, read the printed page image in
  `pages/`. The file name ends in the page number. Treat the image as the text, and use
  `text_normalised` only to find your place.
- The Constitution Nepali is clean (from the official DOCX), so you need no images there.
- Footnote markers in the page images (small raised numbers such as ⁴²⁴) mark amendments. Note
  them, but read the text as it stands.
- If you need a clause outside your packet for context, the full clause files are at (paths from the repo root):
  - `data/corpus/np/constitution/constitution-of-nepal-2072/{ne,en}.jsonl`;
  - `data/corpus/np/acts/<act>/ne*.jsonl`.

  Cite any clause you use this way under `context_ids`.

## What you must not do

- Do not use the web.
- Do not read anything outside this packet folder, the clause files named above, and your own
  output folder. In particular, do not read:
  - other folders under the scratchpad;
  - anything under `experiments/`, `docs/` (apart from the protocol copy given here), `app/`,
    `tests/`, `reports/`, `data/corpus/np/rules/` or `data/corpus/np/align/`;
  - any notes or research repositories.

  This reading must be your own, not anchored on someone else's.
- Do not "fix" the law. Where the text is odd, inconsistent or silent, say so: that is a finding.
- Quote Nepali only as short phrases (at most about 15 words) where a word choice matters.
  Paraphrase in English otherwise.

## Output

Write to your output folder (given in your task):

1. **`readings.jsonl`**: one JSON object per entry, in document order, with these fields:

   ```json
   {
     "entry": "<entry id, usually the clause id; for disputes 'dispute:<name>'>",
     "clause_ids": ["<every clause id this entry reads>"],
     "context_ids": ["<clauses consulted outside the entry, may be empty>"],
     "reading": "<plain-English statement of what the provision says and does, <= 150 words>",
     "formal": "<tool-neutral sketch of what a model must capture: predicates, quantities as exact rationals, amounts in paisa (1 rupee = 100 paisa), defaults and priorities>",
     "decisions": { "<slice-specific keys, below>": "..." },
     "alternatives": [ {"name": "<short>", "reading": "<...>", "why": "<textual basis>"} ],
     "confidence": "high | medium | low",
     "text_basis": "<what you actually read: 'docx clean', 'page image p.157', 'text_normalised only' ...>",
     "translation_flags": ["<where the English differs in meaning from the Nepali; empty if none or no English>"],
     "notes": "<anything else; empty string if none>"
   }
   ```

   - Give `alternatives` only for readings a competent lawyer could genuinely hold. Do not invent
     disputes.
   - For each known dispute in protocol §3.2 that touches your slice, write one entry
     `dispute:<name>`. It must:
     - state each candidate reading precisely;
     - say which one you prefer and why;
     - put your preferred reading's label in `decisions.position`.
   - Add `dispute:<new-name>` entries for any genuine new dispute you find.

2. **`notes.md`**: a short memo (≤ 600 words) covering:
   - how you worked;
   - which clauses you could not read with confidence;
   - anything a formal encoder could easily get wrong.

Validate `readings.jsonl` before finishing: one JSON object per line, all fields present. Then
reply with a 5-line summary.
