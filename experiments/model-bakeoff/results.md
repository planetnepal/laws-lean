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

## Cross-model drafting comparison across tiers and thinking effort (2026-12-17, laws-lean-a8h.3)

`python -m app.translate eval` over all 57 signed clauses (428 signed facts across F1, F2 FY 2082/83,
F2 FY 2083/84 and LGOA s11), fanning out across cloud subscription CLIs (`claude`, `codex`, `agy`),
open-weight models via `pi` + OpenRouter, and the local Mac Studio Splash server (`Qwen4-35B-A3B-4bit`).
All runs used the exact same prompt (`app/translate/vocab.toml`) and strict verbatim quote verifier;
runs marked `*` were sequential (`--workers 1`), others used `--workers 3` or `4`.

| Model (backend) | Tier / thinking | Overall P / R | Exact | Rej | Err | Wall | F1 (4) | F2 82–83 (10) | F2 83–84 (5) | LGOA s11 (38) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `gemini-4-neon-high` (`agy`) | Google mid, high | 97.9% / 98.1% | **45/57** | 0 | 0 | 50.6m* | 4/4 | 10/10 | 4/5 | 27/38 (98%/98%) |
| `gemini-4-neon-low` (`agy`) | Google mid, low | **98.3% / 97.0%** | **42/57** | 0 | 0 | **5.5m** | 4/4 | 10/10 | 4/5 | 24/38 (98%/97%) |
| `gpt-6.3-astra:low` (`codex`) | OpenAI top, low | 97.9% / 95.8% | 40/57 | 0 | 0 | 4.6m | 4/4 | 9/10 | 3/5 | 24/38 (98%/96%) |
| `gpt-6.3-astra:med` (`codex`) | OpenAI top, med | 98.1% / 95.6% | 39/57 | 1 | 0 | 12.6m* | 4/4 | 10/10 | 3/5 | 22/38 (98%/96%) |
| `gpt-6.2-sol:low` (`codex`) | OpenAI go-to, low | 97.7% / 97.2% | 39/57 | 0 | 0 | 5.0m | 4/4 | 8/10 | 4/5 | 23/38 (98%/98%) |
| `claude-opus-5-5` (`claude`) | Anthropic frontier | 99.0% / 91.8% | 38/57 | 1 | 0 | 7.1m* | 4/4 | 10/10 | 4/5 | 20/38 (99%/91%) |
| `gemini-4-hydrogen-high` (`agy`) | Google fast, high | 98.0% / 93.5% | 38/57 | 15† | 0 | 8.9m | 4/4 | 10/10 | 4/5 | 20/38 (98%/93%) |
| `claude-sonnet-5-5-low` (`agy`) | Anthropic mid, low | 98.8% / 94.2% | 37/57 | 2 | 0 | 2.5m | 4/4 | 8/10 | 4/5 | 21/38 (99%/94%) |
| `deepseek-v4.1-flash:high` (`pi`/OR) | Open-weight MIT, high | 97.8% / 94.4% | 37/57 | 4 | 0 | 9.9m | 4/4 | 9/10 | 3/5 | 21/38 (98%/94%) |
| `gemini-4-hydrogen-low` (`agy`) | Google fast, low | 98.7% / 91.1% | 36/57 | 18† | 0 | 3.0m | 4/4 | 9/10 | 3/5 | 20/38 (98%/91%) |
| `gpt-6.1-terra:high` (`codex`) | OpenAI mid, high | 96.5% / 96.7% | 36/57 | 0 | 0 | 4.1m | 4/4 | 8/10 | 4/5 | 20/38 (96%/97%) |
| `claude-sonnet-5-5-high` (`agy`) | Anthropic mid, high | 98.5% / 94.2% | 34/57 | 0 | 0 | 3.2m | 4/4 | 9/10 | 3/5 | 18/38 (99%/94%) |
| `gpt-6.1-terra:low` (`codex`) | OpenAI mid, low | 97.3% / 93.2% | 33/57 | 8 | 0 | 3.5m | 3/4 | 7/10 | 3/5 | 20/38 (97%/94%) |
| `gemini-4-carbon-low` (`agy`) | Google top, low | 95.5% / 88.3% | 32/57 | 33† | 0 | 5.5m | 4/4 | 7/10 | 3/5 | 18/38 (95%/88%) |
| `kimi-k3.1-pro:off` (`pi`/OR) | Open-weight, off | 94.0% / 73.6% | 29/57 | 2 | 9 | 2.1m | 4/4 | 9/10 | 2/5 | 14/38 (93%/72%) |
| `gemma-4-31b-it:high` (`pi`/OR) | Open-weight 31B, high | 96.1% / 87.4% | 28/57 | 31 | 0 | 3.1m | 3/4 | 6/10 | 2/5 | 17/38 (96%/88%) |
| `gemma-4-26b-a4b-it:off` (`pi`/OR) | Open-weight MoE, off | 93.4% / 83.2% | 23/57 | 10 | 3 | 0.9m | 2/4 | 3/10 | 1/5 | 17/38 (97%/88%) |
| `deepseek-v4.1-flash:off` (`pi`/OR) | Open-weight MIT, off | 94.2% / 88.1% | 21/57 | 10 | 0 | 0.5m | 4/4 | 4/10 | 1/5 | 12/38 (98%/88%) |
| `qwen3.8-flash:off` (`pi`/OR) | Open-weight, off | 94.8% / 85.7% | 21/57 | 17 | 1 | 1.8m | 3/4 | 3/10 | 0/5 | 15/38 (97%/87%) |
| `gemma-4-31b-it:off` (`pi`/OR) | Open-weight 31B, off | 90.9% / 70.3% | 20/57 | 96 | 0 | 1.0m | 3/4 | 4/10 | 1/5 | 12/38 (94%/70%) |
| `gpt-6-luna:med` (`codex`) | OpenAI nano, med | 89.6% / 88.6% | 20/57 | 6 | 0 | 3.6m | 1/4 | 3/10 | 1/5 | 15/38 (92%/91%) |
| `macstudio-local:off` (`pi`/Splash) | Local Qwen4-35B-A3B, off | 82.4% / 68.7% | 15/57 | 61 | 2 | 5.0m* | 1/4 | 2/10 | 1/5 | 11/38 (89%/69%) |

`gemini-4-carbon-high` was also attempted and cancelled after 69–95 s on simple F1 clauses and >540 s
without returning on `f1 s7.2`. `grok` CLI (`grok-4.7` / `grok-4.7-build-fast`) was not signed in.

†**Checker mismatch discovered:** `app/translate/draft.py` renders clause lines in the prompt as
`<cid>: <text>` (e.g. `s11.2.i: आधारभूत स्वास्थ्य र सरसफाई`), while `check_fact` verifies quotes
against `<text>` without the `<cid>: ` prefix. When a model copies the exact shown line verbatim,
every fact in that clause is rejected (14/15 of `hydrogen-high`'s rejections on `s11.2.i`, 15/18 of
`hydrogen-low`'s on `s11.2.t`, and 29/33 of `carbon-low`'s on `s11.2.a` and `s11.2.t`). Kept unchanged
during this run so all 22 configurations are strictly comparable; fixing this is queued for the next
Phase 1 step.

### Key findings for Phase 1 drafting

How far to trust the ranking: each configuration ran once on 57 clauses, the leading models differ by
a few exact clauses, and the signed rules were first drafted by Claude Opus before sign-off, which may
favour it. The table supports choosing a default, not a strict order among the leaders.

1. **Frontier closed models do not need high thinking here; mid-tier and open-weight models do.**
   - `gemini-4-neon-low` (42/57 exact, 98.3% P / 97.0% R, 0 rejections, 5.5 m) beats Claude Opus 5.5
     (38/57), GPT-6.3 Astra medium (39/57) and Astra low (40/57), and is ~9× faster than
     `gemini-4-neon-high` (45/57, 50.6 m). `gpt-6.2-sol:low` (39/57, 97.7% P / 97.2% R, 0 rej) and
     `claude-sonnet-5-5-low` (37/57, 98.8% P / 94.2% R, 2.5 m) both match or beat higher-priced peers
     at `low` effort.
   - Conversely, turning thinking on (`high`) produces major gains on smaller/open models:
     `deepseek-v4.1-flash` jumps from 21/57 to **37/57** (+16 exact clauses, MIT open-weight, matching
     `sonnet-low` and beating Opus on LGOA recall 94% vs 91%); `gemma-4-31b-it` jumps from 20/57 to
     **28/57** (+17.1 pp recall, 3× fewer rejections, far ahead of local Splash `Qwen4-35B-A3B:off` at
     15/57); `gpt-6.1-terra` rises from 33/57 (8 rej) to **36/57** (0 rej); and `gemini-4-hydrogen`
     rises from 36/57 to **38/57** (tying Opus 5.5).
2. **Gemini 4 Neon & Hydrogen beat Carbon on structured extraction** in this test.
3. **Nano / ultra-small cloud (`gpt-6-luna:med`, 20/57) and non-thinking local (`Qwen4-35B-A3B`, 15/57)**
   remain too weak on fiscal arithmetic (`f2`). Every tested model still misses the two F2 FY 2083/84
   computed surcharge rates on `sch1.1.1.e`.
4. **Two-reader ensembles (primary drafter + independent second reader flagging disagreements):**

   | Reader pair | Agreement P / R (FP) | Union P / R (FN) | Clauses flagged for review |
   |---|---:|---:|---:|
   | `neon-low` + `sonnet-low` (Google + Anthropic) | **99.5%** / 93.9% (2 FP) | 97.7% / 97.2% (12 FN) | 16/57 (22 facts) |
   | `neon-low` + `sol-low` (Google + OpenAI) | 98.3% / **96.7%** (7 FP) | 97.7% / 97.4% (11 FN) | **6/57** (6 facts) |
   | `neon-low` + `deepseek-v4.1-flash:high` (closed + open MIT) | 98.8% / 94.4% (5 FP) | 97.4% / 97.0% (13 FN) | 13/57 (17 facts) |
   | `hydrogen-high` + `terra-high` (budget pair) | 98.3% / 92.8% (7 FP) | 96.3% / 97.4% (11 FN) | 11/57 (29 facts) |

   Pairing two independent low-effort readers (`neon-low` + `sonnet-low` for maximum precision on
   agreement, or `neon-low` + `sol-low` for minimal review volume) gives both high precision and a
   compact, targeted human review queue.
