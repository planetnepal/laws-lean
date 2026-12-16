# Encoding brief: one arm of the method pilot

You are building one **arm** of a pilot that compares formal methods for Nepali law: Lean 4, Z3,
clingo and Catala. Every arm encodes the same provisions from this same packet, and the results are
scored against the same signed-off cases. Your arm, its tool and its folder are named in the message
that started you. `protocol.md` is the pilot protocol: read sections 2 to 9 before you start.

## The rules of the comparison

- **Read only this packet and your own arm folder.** Do not open anything else in the repository:
  not the other arms, not `reference/` or `cases/` outside the packet, not the build scripts, not the
  git history. The tool's own documentation and its standard library are fine, and so is the web
  for the tool's documentation only. Never search the web for the law or for answers.
- **Write only inside your arm folder.** Do not commit, push or install anything system-wide. Use
  the toolchain named in your start message.
- **No tool's output is the oracle** (protocol section 3.3). Where your tool and a case disagree,
  record it; do not tune the encoding to a case. The law and `interpretation.md` decide.
- **Time budget: 6 hours of wall-clock time** from the first line of your effort log, for phase 1
  and phase 2 together. When it runs out, stop, freeze what you have and record what is missing.
- **No agent attribution** in any file: no `Co-Authored-By`, "Generated with" or similar lines.

## What is in the packet

| File | What it is |
|---|---|
| `protocol.md` | The pilot protocol. The FY 2083/84 material is withheld until every arm freezes. |
| `interpretation.md` | The signed reference interpretation: one entry per provision, with a reading, a formal statement, decisions and alternatives. **This is what you encode.** |
| `matters.json` | The matter ontology for slice C: schedule items as nodes, with `same`, `broader` and `overlaps` edges. |
| `clauses/*.jsonl` | The pinned clauses. The Nepali (`ne`) is authoritative; `en` is the Law Commission English, for the Constitution only. `text_quality = "garbled"` means the text layer is damaged: trust `interpretation.md` over a garbled clause. |
| `cases/*.jsonl` | The signed expected cases (format below). |
| `cases/f2.random-incomes.txt` | 10,000 incomes in paisa, with no expected values. |
| `cases/faults.toml` | The seeded faults, for phase 2 only. |

## Disputes and readings

`interpretation.md` section 1 lists the disputes. Each is either **signed** (one alternative
adopted: encode that one) or **pending** (with counsel). For a pending dispute, encode **every named
alternative as a reading that can be switched**: a parameter, a flag, a hypothesis, a separate rule
set, whatever suits your tool. Some answers are `unsettled` under a reading: the text gives no single
answer. Your encoding should report that, with the range where the case gives one, rather than pick
a number. A case's `assumes` lists the agreed readings it relies on.

## Phase 1: encode slices C, F1 and F2 (FY 2082/83)

1. **Encode** the provisions as the tool-neutral model in protocol section 4 describes. Keep a
   comment at each rule naming its clause ID, so a reader can trace it to the law.
2. **Answer every case.** A case has `id`, `input`, and `expected`: a list of
   `{"readings": {...}, "outcome": {...}}`. For **each** entry, run your encoding under that entry's
   readings and write your own outcome, in the same shape, to `results/answers.jsonl`:
   `{"id": ..., "readings": {...}, "outcome": {...}, "note": "..."}`. Amounts are whole paisa; a
   fraction of a paisa is a string `"p/q"`. If your tool cannot produce an answer, write
   `"outcome": {"unsupported": "why"}`. Compare with `expected` and list every mismatch, with your
   diagnosis, in `results/mismatches.md`. The scoring script will do its own comparison.
3. **Random incomes.** For each income in `f2.random-incomes.txt` and each F2 status that appears in
   `f2.fy2082-83.jsonl`, write the tax to `results/random.tsv` as `income<TAB>status<TAB>tax`, under
   the adopted readings and, for each pending dispute, its first alternative in `interpretation.md`.
   Set the other inputs as the cases do for that status: all the income is employment income,
   except `individual-other` (all of it other income) and `woman-mixed` (the first Rs 1 lakh,
   10,000,000 paisa, is other income and the rest employment income).
4. **Properties.** Check every property in protocol section 5 that applies to your slices, except
   F2g, which needs FY 2083/84. First check that the premises are satisfiable, so no result is
   vacuous. Report each in `results/properties.toml` as one of the five result classes in section 5,
   with the readings it holds under, the witness or counterexample (replayable: say the command that
   replays it), and for Z3 the unsat core. Where a property fails, say whether the law or a
   rounding convention causes it.
5. **Freeze.** Write `FROZEN` in your arm folder with the time and a sha256 of every file in it.
   From then on do not change the encoding; phase 2 works on copies.

## Phase 2: seeded faults

For each fault in `cases/faults.toml` that touches your slices: copy your frozen encoding to
`faults/<fault id>/`, re-encode the edited provision as if the law said that, and run your property
checks and cases again. Record in `results/faults.toml` whether anything flagged the fault, which
property or case did, and the witness.

## The effort log, `EFFORT.md`

Start it before anything else and keep it as you go, with a timestamp (`date -u +%FT%TZ`) on every
entry:
- when you start and finish each provision or group of provisions;
- lines written, not counting quoted law;
- for Lean, every manual proof step that `decide`, `omega` or `simp` did not close, and its length;
- every automation failure: timeouts, `unknown`, blow-ups in grounding, and what you did;
- for clingo, grounding size and time for each slice;
- the trusted base: every component the result relies on (solver, kernel, libraries, your glue code);
- at the end: what is missing, and what was hard to express in your tool.

Scripts that run longer than a few seconds log with timestamps to a file in `runs/`, and their first
line names the log. Every external command has a timeout.

## When you finish

Reply with: the arm folder; whether it is frozen; counts of answers matching, not matching,
unsettled and unsupported; the property results; fault detection; hours used; and the three hardest
things to express in this tool. State results, not plans.
