# Slice F1 — Intergovernmental Fiscal Arrangement Act 2074: revenue sharing

## Scope

IGFA `s5` (focus on `s5.2`), `s6` and its sub-sections, `s6a`, `s7` and `sch4` (items 1–5 and its
explanations). All of it is garbled: read the page images (pp. 3–6 and 20–21).

## Entries

One entry for each clause ID that carries substance. Fold empty heading records into their first
child. Keys in `decisions`, wherever they apply:
- `pool`: what is being divided, and who collects it.
- `shares`: an object mapping each recipient (`federation`, `provinces`, `locals`,
  `affected_province`, `affected_local`, …) to an exact rational as a string, e.g. `"7/10"`. Give
  every recipient the text names.
- `sum_is_one`: true or false.
- `rounding`: `stated:<rule>` or `not_stated`.
- `allocation_among_units`: how a level's share is split among its units (e.g. by formula,
  commission recommendation, or the affected unit), or `not_stated`.
- `deposit_to`: the fund or account each share goes to, where stated.
- `timing`: when it is distributed, where stated.

## Disputes

- `dispute:F1-round` (protocol §3.2): how to round a share of a pool in paisa that does not divide
  exactly. Give the candidate rules, at least:
  - truncate each share and give the remainder to the federation;
  - largest remainder;
  - round half-even per share, with a residual adjustment;
  - "the Act does not say, so the model must not assume".

  Say which you prefer, with reasons.
- Also, for royalties: what does "affected" (प्रभावित) mean? How is a share split when two or three
  local levels are affected? Is it equal, or by some measure, or left to the commission?
