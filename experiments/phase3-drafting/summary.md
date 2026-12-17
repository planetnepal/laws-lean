# Phase 3 zero-shot batch two-reader drafting (2026-12-17, laws-lean-uks.2)

First batch runs of `tools/laws encode --draft` (`agy:gemini-4-neon-low` + `agy:claude-sonnet-5-5-low`,
`--workers 3`) on two brand-new unsigned slices with **zero** signed examples. Draft `.rule` files and
review queues stay in `runs/` (gitignored because they quote Nepali clause text).

| Slice | Clauses | Valid `.rule` drafts | Exact 2-reader agreement | Facts: agreed / primary-only / secondary-only | Quote rejections (P / S) | Errors | Wall |
|---|---:|---:|---:|---|---:|---:|---:|
| `constitution/art273-274` (Emergency & Amendment) | 23 | 20* | 5/23 (`art273.1`, `art273.13`, `art274.3`, `art274.8`, `art274.10`) | 14 / 26 / 20 | 0 / 0 | 1† | 2.3m |
| `acts/coordination` (Coordination Act 2077) | 11 | 11 | 0/11 | 5 / 54 / 46 | 0 / 0 | 0 | 1.4m |

\*`art273.5` and `art273.11` yielded 0 facts from both readers under the slice vocabulary (no file written).
†`art273.10` failed JSON decoding due to trailing braces in a multi-block response; fixed in
`app/translate/draft.py:parse_answer` via `JSONDecoder.raw_decode` fallback.

## Findings for Phase 3 corpus scaling

1. **Zero quote rejections across 34 unsigned clauses (0 primary, 0 secondary).** Every drafted fact
   quoted its Nepali statutory text verbatim after the `<cid>: ` prefix normalization fix (`laws-lean-a8h.4`),
   and all 31 emitted `.rule` files passed `app.rulespec validate`.
2. **Closed vocabularies reach clean zero-shot agreement; open-ended slugs diverge lexically.**
   - Every exact zero-shot agreement in `constitution/art273-274` (`art273.1`, `art273.13`, `art274.3`,
     `art274.8`, `art274.10`) involved closed-domain predicates (`deadline_days`, `threshold`, `authority`
     with enumerated actors/actions).
   - In `acts/coordination`, both readers extracted nearly identical fact counts per clause (e.g. `s3.1`:
     18 vs 16; `s6.1`: 11 vs 11; `s4.1`: 3 vs 3; `s5.1`: 3 vs 3), but invented different English
     `snake_case` `TOPIC` constants because the vocabulary left `TOPIC` open-ended with no signed examples.
   - Takeaway: for new acts in Phase 3, seed 1–2 signed reference rules (or enumerate fixed constants in
     `app/translate/vocab.toml`) before running batch two-reader drafting so agreement reflects legal
     consensus rather than slug naming.
