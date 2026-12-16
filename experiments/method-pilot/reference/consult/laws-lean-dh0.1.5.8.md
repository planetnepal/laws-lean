# Does “खनिज” (mines) in item 7.15 cover minerals, mines, or both?

## The item

Item 7.15 is item 15 of Schedule 7 (federal and provincial, shared).

### Nepali (authoritative)

Item 7.15, PDF page 180:

> उद्योग तथा खनिज र भौतिक पूर्वाधार

- **Text:** नेपालको संविधान, consolidated through the 2nd amendment, Ministry of Law, Justice and Parliamentary Affairs. Link: [Ministry of Law Word file](https://www.moljpa.gov.np/public/uploads/%E0%A4%A8%E0%A5%87%E0%A4%AA%E0%A4%BE%E0%A4%B2%E0%A4%95%E0%A5%8B%20%E0%A4%B8%E0%A4%82%E0%A4%B5%E0%A4%BF%E0%A4%A7%E0%A4%BE%E0%A4%A8.docx), [listing page](https://www.moljpa.gov.np/prevailing-laws?categoryId=14).
- **Pages:** from the Law Commission’s Nepali PDF, where we checked the wording. Printed page numbers are the same. Link: [Law Commission PDF](https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%A8%E0%A5%87%E0%A4%AA%E0%A4%BE%E0%A4%B2%E0%A4%95%E0%A5%8B%20%E0%A4%B8_%E0%A4%82%E0%A4%B5%E0%A4%BF%E0%A4%A7%E0%A4%BE%E0%A4%A8%20unicode%20%E0%A4%AD%E0%A4%BE%E0%A4%A6%E0%A5%8D%E0%A4%B0%20%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A7_mtbuyjt.pdf), [listing page](https://lawcommission.gov.np/category/1807).

### English, Nepal Law Commission (the text we follow)

Item 7.15, PDF page 199:

> Industries and mines and physical infrastructures

- **Text:** The Constitution of Nepal, with the 1st and 2nd amendments. Printed page numbers are the same. Link: [Law Commission PDF](https://giwmscdnone.gov.np/media/files/Constitution%20of%20Nepal%20(2nd%20amd.%20English)_xf33zb3.pdf), [listing page](https://lawcommission.gov.np/content/13437/nepal-s-constitution/).

### English, 2015 official translation (for comparison only)

Item 7.15, PDF page 235:

> Industries and mines and physical infrastructures

- **Text:** The Constitution of Nepal, Ministry of Law, Justice and Parliamentary Affairs, 2015. It predates both amendments and says “State” for “Province”. Printed page numbers are the same. Link: [PDF, archived by the Attorney General’s office](https://ag.gov.np/files/Constitution-of-Nepal_2072_Eng_www.moljpa.gov_.npDate-72_11_16.pdf).

## Why we ask

खनिज is ordinarily read as “minerals”. The Law Commission says “mines”, the word it uses elsewhere for खानी (items 5.26 and 6.17, and “Mines and minerals” for खानी तथा खनिज in item 9.8). The 2015 translation also says “mines”.

We use the Law Commission’s English and make no recommendation of our own. We ask only what the item covers in law, because that decides which other lists it overlaps.

## Other items it may overlap

| Item | Nepali | Law Commission English | Why it may overlap | Our view |
|---|---|---|---|---|
| 5.26 (federal) | खानी उत्खनन | Mines excavation | Digging of mines is federal. | Likely |
| 6.17 (provincial) | खानी अन्वेषण र व्यवस्थापन | Exploration and management of mines | Exploring and managing mines is provincial. | Likely |
| 8.21 (local) | जलाधार, वन्यजन्तु, खानी तथा खनिज पदार्थको संरक्षण | Conservation of watersheds, wildlife, mines and minerals | Conservation of minerals is local. | Likely |
| 9.8 (all three levels) | खानी तथा खनिज | Mines and minerals | Mines and minerals are shared by all three levels. | Likely |

Each overlap turns on whether खनिज in item 7.15 reaches mines as well as minerals.

**Local Government Operation Act 2074.** No function depends on this word alone. Section 11(5)(घ) (micro, cottage and small industries) concerns only “industries” in item 7.15. Section 11(2)(प) (conservation of watersheds, wildlife, mines and minerals, with permits for stone, gravel and sand at (७)) falls under items 8.21, 9.7 and 9.8.

## Questions for counsel

(a) What does खनिज cover in law in item 7.15: minerals as a resource, mines and mining, or both?

(b) Does the Law Commission’s “mines” reflect the intended meaning?

(c) Which of the overlaps in the table exist in law?

## For our records

Left out of the packet.

- **Bead:** `laws-lean-dh0.1.5.8` (parent `laws-lean-dh0.1.5`). Prepared 2026-12-15. Open.
- **Verdict entry:** `ids = ["sch7.15"]` (`consult = true`) in `data/corpus/np/align/review-verdicts.toml`.
- **Files:** checksums are in `SOURCES.md` (CON-ne-docx, CON-ne-lc, CON-en-lc, CON-en-moljpa).

### Entries in matters.json

Edges are from `experiments/method-pilot/reference/matters.json` (`#n` is the atom number in the item). Only edges whose result turns on the scope of the words in question are listed.

- `e118` (overlaps, high): `sch5.26` "खानी उत्खनन" (LC: "Mines excavation") with `sch7.15#2`.
- `e163` (overlaps, high): `sch6.17` "खानी अन्वेषण र व्यवस्थापन" (LC: "Exploration and management of mines") with `sch7.15#2`.
- `e213` (overlaps, high): `sch8.21` "जलाधार, वन्यजन्तु, खानी तथा खनिज पदार्थको संरक्षण" (LC: "Conservation of watersheds, wildlife, mines and minerals") (atom 4, mineral conservation) with `sch7.15#2`.
- `e221` (overlaps, high): `sch7.15#2` with `sch9.8` "खानी तथा खनिज" (LC: "Mines and minerals").

All four are recorded in matters.json with `property_impact = "none"` (no C2 effect), but each turns on whether खनिज reaches mines.

**LGOA s.11.** No `lgoa_links` entry maps a s.11 function to `sch7.15#2`. LGOA s.11(5)(d) (micro, cottage and small industries) lists sch7.15 for the industry atom only. LGOA s.11(2)(u) (watershed, wildlife, mines and minerals conservation; u.7 permits for stone, gravel, sand) is linked to `sch8.21`, `sch9.7` and `sch9.8`, the other ends of `e213` and `e221`.
