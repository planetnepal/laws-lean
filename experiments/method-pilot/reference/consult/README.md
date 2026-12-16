# Consultations for counsel

These are points in the pilot's reference interpretation that need a lawyer's view. There is one
brief per point, written for a lawyer to read on its own. Each gives:
- our recommendation and how confident we are in it, except on translation questions;
- the exact provisions, with a link to the official source and the PDF page;
- the Nepali text, and the English from the Law Commission where it exists;
- the disputed words, the alternative readings and what each would lead to;
- lettered questions for counsel;
- last, "For our records": bead, dispute ID, clause IDs, checksums and what the answer changes in the
  pilot. The packet leaves this section out. Keep internal terms there and nowhere else.

## The packet

`python3 build_packet.py` builds all nineteen briefs into one document, `lawyer-packet.md` and
`lawyer-packet.docx`. Edit the sources and rebuild; never edit the packet. Its other sources are:
- `ABOUT.md`: how to answer, and short forms;
- `OVERVIEW.md`: how the questions depend on each other, and the opening of each part;
- `ADOPTED.md`: the readings already signed off, in plain words. The build stops if it and
  `../signoffs.toml` do not list the same decisions;
- `SOURCES.md`: every document cited, with its link and checksum.

The builder adds the question numbers, section numbers, contents, summary, answer boxes and index of
provisions. Link one brief to another as `[text](laws-lean-….md)`; the packet prints "Question N".
Word shows page numbers in the contents after "Update field". The packet is published under bead
`laws-lean-dh0.7.12`, which records where.

When a point is decided:
1. Record the decision in `../signoffs.toml`, under `dispute:<ID>` or the verdict entry.
2. Close the bead with the decision.
3. Rebuild `../interpretation.md` and the packet.

## Reference interpretation disputes (parent `laws-lean-dh0.7.9`)

| No. | Bead / brief | Dispute | Question |
|---|---|---|---|
| 8 | [laws-lean-dh0.7.9.1](laws-lean-dh0.7.9.1.md) | F2-first-band-scope | Does the 1% first band of income tax (ITA Sch 1 §1(1)(क)) cover only employment income? |
| 6 | [laws-lean-dh0.7.9.2](laws-lean-dh0.7.9.2.md) | F1-round | How is a revenue share rounded to the paisa (IGFA ss5(2), 6, 6A, 7, Sch 4)? |
| 7 | [laws-lean-dh0.7.9.3](laws-lean-dh0.7.9.3.md) | F1-dcc | Is the District Coordination Committee a royalty recipient (IGFA Sch 4, Expl. 1)? |
| 1 | [laws-lean-dh0.7.9.4](laws-lean-dh0.7.9.4.md) | C3-breadth | How broadly are Schedule 8 and 9 items read when checking LGOA s11 functions? |
| 4 | [laws-lean-dh0.7.9.5](laws-lean-dh0.7.9.5.md) | C2-dup | Is an LGOA function listed under both s11(2) and s11(4) exclusive or concurrent? |
| 3 | [laws-lean-dh0.7.9.6](laws-lean-dh0.7.9.6.md) | C2-s11.7 | How far does local law-making under LGOA s11(7) reach? |
| 2 | [laws-lean-dh0.7.9.7](laws-lean-dh0.7.9.7.md) | C2-additional | Can LGOA s11(5) give municipalities functions outside Schedules 8 and 9? (working reading already adopted) |
| 5 | [laws-lean-dh0.7.9.8](laws-lean-dh0.7.9.8.md) | C2-sch8-qualifier | Can LGOA s11(2) make exclusive local powers subject to federal and provincial law? (working reading already adopted) |
| 9 | [laws-lean-dh0.7.9.10](laws-lean-dh0.7.9.10.md) | F2-1pct | Who is exempt from the 1% first band, and how does it work for couples? (partly open) |
| 10 | [laws-lean-dh0.7.9.11](laws-lean-dh0.7.9.11.md) | F2-womens-rebate | Who gets the women's rebate, and on what amount? (partly open) |

## Translation and scope questions (parent `laws-lean-dh0.1.5`)

The Law Commission English is always cited. These briefs ask what each item covers in law, not
how to translate it.

| No. | Bead / brief | Item | Law Commission wording |
|---|---|---|---|
| 11 | [laws-lean-dh0.1.5.1](laws-lean-dh0.1.5.1.md) | Sch 5.4, 6.1 (शान्ति सुरक्षा) | law and order |
| 12 | [laws-lean-dh0.1.5.2](laws-lean-dh0.1.5.2.md) | Sch 5.12 (अन्तरदेशीय) | Inland |
| 13 | [laws-lean-dh0.1.5.3](laws-lean-dh0.1.5.3.md) | Sch 5.23 (वायुमण्डल र अन्तरिक्ष) | air space and astronomy |
| 14 | [laws-lean-dh0.1.5.4](laws-lean-dh0.1.5.4.md) | Sch 6.2 (वित्तीय संस्था) | banks and financial institutions |
| 15 | [laws-lean-dh0.1.5.5](laws-lean-dh0.1.5.5.md) | Sch 6.4 (पर्यटन) | tax on tourism |
| 16 | [laws-lean-dh0.1.5.6](laws-lean-dh0.1.5.6.md) | Sch 6.7 (परिवहन) | navigation |
| 17 | [laws-lean-dh0.1.5.7](laws-lean-dh0.1.5.7.md) | Sch 6.19 (राष्ट्रिय वन) | Use of forests |
| 18 | [laws-lean-dh0.1.5.8](laws-lean-dh0.1.5.8.md) | Sch 7.15 (खनिज) | mines |
| 19 | [laws-lean-dh0.1.5.9](laws-lean-dh0.1.5.9.md) | Sch 7.23 (उपयोग) | Utilization of forests, Himalayan … and waters |
