# What transmission lines does “अन्तरदेशीय” (inland) cover in item 5.12?

## The item

Item 5.12 is item 12 of Schedule 5 (federal, exclusive).

### Nepali (authoritative)

Item 5.12, PDF page 177:

> अन्तरदेशीय तथा अन्तरप्रदेश विद्युत प्रसारण लाइन

- **Text:** नेपालको संविधान, consolidated through the 2nd amendment, Ministry of Law, Justice and Parliamentary Affairs. Link: [Ministry of Law Word file](https://www.moljpa.gov.np/public/uploads/%E0%A4%A8%E0%A5%87%E0%A4%AA%E0%A4%BE%E0%A4%B2%E0%A4%95%E0%A5%8B%20%E0%A4%B8%E0%A4%82%E0%A4%B5%E0%A4%BF%E0%A4%A7%E0%A4%BE%E0%A4%A8.docx), [listing page](https://www.moljpa.gov.np/prevailing-laws?categoryId=14).
- **Pages:** from the Law Commission’s Nepali PDF, where we checked the wording. Printed page numbers are the same. Link: [Law Commission PDF](https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%A8%E0%A5%87%E0%A4%AA%E0%A4%BE%E0%A4%B2%E0%A4%95%E0%A5%8B%20%E0%A4%B8_%E0%A4%82%E0%A4%B5%E0%A4%BF%E0%A4%A7%E0%A4%BE%E0%A4%A8%20unicode%20%E0%A4%AD%E0%A4%BE%E0%A4%A6%E0%A5%8D%E0%A4%B0%20%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A7_mtbuyjt.pdf), [listing page](https://lawcommission.gov.np/category/1807).

### English, Nepal Law Commission (the text we follow)

Item 5.12, PDF page 194:

> Inland and inter-Province electricity transmission lines

- **Text:** The Constitution of Nepal, with the 1st and 2nd amendments. Printed page numbers are the same. Link: [Law Commission PDF](https://giwmscdnone.gov.np/media/files/Constitution%20of%20Nepal%20(2nd%20amd.%20English)_xf33zb3.pdf), [listing page](https://lawcommission.gov.np/content/13437/nepal-s-constitution/).

### English, 2015 official translation (for comparison only)

Item 5.12, PDF page 230:

> Inland and inter-State electricity transmission lines

- **Text:** The Constitution of Nepal, Ministry of Law, Justice and Parliamentary Affairs, 2015. It predates both amendments and says “State” for “Province”. Printed page numbers are the same. Link: [PDF, archived by the Attorney General’s office](https://ag.gov.np/files/Constitution-of-Nepal_2072_Eng_www.moljpa.gov_.npDate-72_11_16.pdf).

## Why we ask

अन्तरदेशीय is ordinarily read as “between countries”, that is, cross-border. The Law Commission’s “Inland” is ordinarily read as “within the country”. The 2015 translation also says “Inland”.

We use the Law Commission’s English and make no recommendation of our own. We ask only what the item covers in law, because that decides which other lists it overlaps.

## Other items it may overlap

| Item | Nepali | Law Commission English | Why it may overlap | Our view |
|---|---|---|---|---|
| 9.5 (all three levels) | विद्युत, खानेपानी, सिंचाइ जस्ता सेवाहरू | Services such as electricity, water supply, irrigation | Electricity service is shared by all three levels. | Doubtful |
| 6.7 (provincial) | प्रदेश स्तरको विद्युत, सिचाइ र खानेपानी सेवा, परिवहन | Province level electricity, irrigation and water supply services, navigation | If 5.12 reaches every domestic line, it also reaches lines wholly inside one province. | Depends on the answer |

**Local Government Operation Act 2074.** No function is made under item 5.12. The nearest are s. 11(2)(ध) (water supply, small hydropower and alternative energy, with local electricity distribution at (५)) and s. 11(4)(ग), which fall under items 8.19 and 9.5.

## Questions for counsel

(a) Which transmission lines does item 5.12 cover in law, besides lines between provinces: lines that cross the national border, all lines within Nepal, or both?

(b) Does the Law Commission’s “Inland” reflect the intended meaning of अन्तरदेशीय?

(c) Does item 5.12 overlap item 9.5 (electricity services)? Does it overlap item 6.7 (province-level electricity) for a line wholly inside one province?

## For our records

Left out of the packet.

- **Bead:** `laws-lean-dh0.1.5.2` (parent `laws-lean-dh0.1.5`). Prepared 2026-12-15. Open.
- **Verdict entry:** `ids = ["sch5.12"]` (`consult = true`) in `data/corpus/np/align/review-verdicts.toml`.
- **Files:** checksums are in `SOURCES.md` (CON-ne-docx, CON-ne-lc, CON-en-lc, CON-en-moljpa).

### Entries in matters.json

Edges are from `experiments/method-pilot/reference/matters.json` (`#n` is the atom number in the item). Only edges whose result turns on the scope of the words in question are listed.

- `e106` (overlaps, low, no C2 effect): `sch5.12` with `sch9.5` "विद्युत, खानेपानी, सिंचाइ जस्ता सेवाहरू" (LC: "Services such as electricity, water supply, irrigation").
- If the item reaches every domestic line, it also reaches lines inside one province. matters.json records no edge between `sch5.12` and `sch6.7` "प्रदेश स्तरको विद्युत, सिचाइ र खानेपानी सेवा, परिवहन" (LC: "Province level electricity, irrigation and water supply services, navigation"); whether one is needed depends on the scope.

**LGOA s.11.** No `lgoa_links` entry names sch5.12. LGOA s.11(2)(s) (drinking water, small hydropower, alternative energy; s.5 local electricity distribution) and s.11(4)(c) are linked to `sch8.19` and `sch9.5`, the other end of `e106`.
