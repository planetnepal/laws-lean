# Local-model bake-off, 2026-12-17 (laws-lean-a8h.1)

Which local model should draft rules in Phase 1 (docs/PLAN.md section 9, item 2)? Each model read
Nepali clause text and wrote facts in the `.rule` vocabulary; `bakeoff.py` asked, `score.py` scored
the drafts against rules already signed off. Prompts and answers hold clause text, so they stay in
`runs/` (gitignored). Temperature 0, thinking off unless marked, one worked example per prompt from a
different file.

- **F (19 files, 64 facts):** F1 revenue shares and F2 income tax bands, numbers read from Nepali.
- **L (15 LGOA s11 headings, 19 facts):** which Schedule 8 or 9 items a heading's functions fall under.
- **O (12 pairs):** relation between two schedule phrases (same, broader, overlaps), signed edges only.

| Model (where) | F precision / recall (files exact) | L precision / recall (headings exact) | O right | Time, 46 tasks |
|---|---|---|---|---|
| Qwen4-35B-A3B 4-bit (macstudio rMLX) | 62% / 61% (6/19) | 76% / 100% (10/15) | 5/12 | 50 s |
| Qwen4-35B-A3B NVFP4 (DGX Spark vLLM) | 59% / 58% (6/19) | 68% / 100% (11/15) | 4/12 | 46 s |
| same, thinking on | 68% / 50% (6/19)* | 85% / 90% (11/15) | 6/12 | 468 s |
| qwen3.8:27b (Ollama, macstudio) | 67% / 66% (7/19) | 54% / 100% (9/15) | 7/12 | 134 s |
| qwen3.5:9b (Ollama, macstudio) | 43% / 45% (2/19) | 42% / 90% (8/15) | 5/12 | 94 s |
| flint:40b-a2b (Ollama, macstudio) | 6% / 25% (2/19) | 75% / 79% (10/15) | 4/12 | 153 s |

F is from the corrected run (`runs/bakeoff-20261217c`); L and O from `runs/bakeoff-20261217b`.
*The thinking-on F score used the first vocabulary, whose surcharge facts had the wrong shape.

Findings:

- No installed model drafts the fiscal facts well enough: the best gets two thirds of the facts right
  and two files in three wrong. Every model missed all ten surcharge-rate facts, which need a
  computed rate under two readings.
- All Qwen models find nearly every Schedule 8/9 item for an LGOA heading but add wrong ones; Qwen4
  with thinking on was the most precise (85%) at ten times the time.
- The ontology relation task is near chance for every model (4 to 7 of 12).
- Llama 3.3 70B was not run: 42 GB does not fit beside the model macstudio already serves.

Harness fixes made during the run: Ollama's OpenAI-compatible endpoint ignores `think: false` (the
model spent the token budget thinking and returned nothing), so Ollama goes through its native API;
vLLM's Qwen template thinks unless `enable_thinking` is false; the first F vocabulary described the
surcharge facts with the wrong arity.

Public evidence (Warnan, arXiv 2612.23864; tokenizer study, arXiv 2610.33016): Gemma 4 31B has the strongest
published Nepali results and the most efficient Devanagari tokenizer; none of the models above has a
published Nepali score.

## Claude Opus through the drafting step (2026-12-17)

`python -m app.translate eval` (laws-lean-a8h.2): Claude Opus 5.5 through the Claude Code CLI redrafted
every signed clause in the four slices, with the clauses each one refers to as context and its own
signed rule never shown. Facts whose quote was not in the text were rejected (1 of all facts).

| Slice | Precision | Recall | Clauses exact |
|---|---|---|---|
| F1 revenue shares | 100% | 100% | 4/4 |
| F2 income tax, FY 2082/83 | 100% | 100% | 10/10 |
| F2 income tax, FY 2083/84 | 100% | 86% | 4/5 (missed the two surcharge rates) |
| LGOA s11 headings (functions, schedule items, uncovered functions) | 99% | 91% | 20/38 |

Read with care: the signed rules were themselves drafted by the same model before sign-off, so agreement
here is partly consistency, not independent accuracy; and the F2 examples are neighbouring bands of the
same table. The LGOA misses are mostly `uncovered` functions and single Schedule 9 items, the area held
for counsel (C3-breadth).
