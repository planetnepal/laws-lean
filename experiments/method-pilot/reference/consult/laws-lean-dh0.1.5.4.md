# Does “वित्तीय संस्था” (financial institutions) include banks in item 6.2?

## The item

Item 6.2 is item 2 of Schedule 6 (provincial, exclusive).

### Nepali (authoritative)

Item 6.2, PDF page 179:

> नेपाल राष्ट्र बैंकको नीति अनुरुप वित्तीय संस्थाहरुको सञ्चालन, सहकारी संस्था, केन्द्रको सहमतिमा वैदेशिक अनुदान र सहयोग

- **Text:** नेपालको संविधान, consolidated through the 2nd amendment, Ministry of Law, Justice and Parliamentary Affairs. Link: [Ministry of Law Word file](https://www.moljpa.gov.np/public/uploads/%E0%A4%A8%E0%A5%87%E0%A4%AA%E0%A4%BE%E0%A4%B2%E0%A4%95%E0%A5%8B%20%E0%A4%B8%E0%A4%82%E0%A4%B5%E0%A4%BF%E0%A4%A7%E0%A4%BE%E0%A4%A8.docx), [listing page](https://www.moljpa.gov.np/prevailing-laws?categoryId=14).
- **Pages:** from the Law Commission’s Nepali PDF, where we checked the wording. Printed page numbers are the same. Link: [Law Commission PDF](https://giwmscdnone.gov.np/media/pdf_upload/%E0%A4%A8%E0%A5%87%E0%A4%AA%E0%A4%BE%E0%A4%B2%E0%A4%95%E0%A5%8B%20%E0%A4%B8_%E0%A4%82%E0%A4%B5%E0%A4%BF%E0%A4%A7%E0%A4%BE%E0%A4%A8%20unicode%20%E0%A4%AD%E0%A4%BE%E0%A4%A6%E0%A5%8D%E0%A4%B0%20%E0%A5%A8%E0%A5%A6%E0%A5%AE%E0%A5%A7_mtbuyjt.pdf), [listing page](https://lawcommission.gov.np/category/1807).

### English, Nepal Law Commission (the text we follow)

Item 6.2, PDF page 196:

> Operation of banks and financial institutions in accordance with the policies of Nepal Rastra Bank, cooperative institutions, foreign grants and assistance with the consent of the Centre

- **Text:** The Constitution of Nepal, with the 1st and 2nd amendments. Printed page numbers are the same. Link: [Law Commission PDF](https://giwmscdnone.gov.np/media/files/Constitution%20of%20Nepal%20(2nd%20amd.%20English)_xf33zb3.pdf), [listing page](https://lawcommission.gov.np/content/13437/nepal-s-constitution/).

### English, 2015 official translation (for comparison only)

Item 6.2, PDF page 232:

> Operation of banks and financial institutions in accordance with the policies of Nepal Rastra Bank, cooperative institutions, foreign grants and assistance with the consent of the Centre

- **Text:** The Constitution of Nepal, Ministry of Law, Justice and Parliamentary Affairs, 2015. It predates both amendments and says “State” for “Province”. Printed page numbers are the same. Link: [PDF, archived by the Attorney General’s office](https://ag.gov.np/files/Constitution-of-Nepal_2072_Eng_www.moljpa.gov_.npDate-72_11_16.pdf).

## Why we ask

The Nepali gives the province “वित्तीय संस्थाहरुको सञ्चालन” (operation of financial institutions). The Law Commission says “Operation of banks and financial institutions”, and so does the 2015 translation.

We use the Law Commission’s English and make no recommendation of our own. We ask only what the item covers in law, because that decides which other lists it overlaps.

## Other items it may overlap

| Item | Nepali | Law Commission English | Why it may overlap | Our view |
|---|---|---|---|---|
| 5.5 (federal) | केन्द्रीय योजना, केन्द्रीय बैंक, वित्तीय नीति, मुद्रा र बैंकिङ्ग, मौद्रिक नीति, विदेशी अनुदान, सहयोग र ऋण | Central planning, central bank, financial policies, monetary and banking, monetary policies, foreign grants, aid and loans | Banking is federal, and meets 6.2 if financial institutions include banks. Monetary policy and the central bank are federal too, and item 6.2 itself makes the province follow the central bank’s policy. | Banking: likely. Monetary policy: possible |

**Local Government Operation Act 2074.** No function depends on this point. Section 11(2)(ख) (cooperative institutions) falls under items 8.2 and 9.1, and concerns only the cooperatives named in item 6.2.

## Questions for counsel

(a) What does “वित्तीय संस्थाहरुको सञ्चालन” cover in law: does it include banks (commercial and development banks), or only financial institutions that are not banks?

(b) Does the Law Commission’s “banks and financial institutions” reflect the intended meaning?

(c) Does item 6.2 overlap federal banking and monetary policy (item 5.5)? If so, how is the subject divided?

## For our records

Left out of the packet.

- **Bead:** `laws-lean-dh0.1.5.4` (parent `laws-lean-dh0.1.5`). Prepared 2026-12-15. Open.
- **Verdict entry:** `ids = ["sch6.2"]` (`consult = true`) in `data/corpus/np/align/review-verdicts.toml`.
- **Files:** checksums are in `SOURCES.md` (CON-ne-docx, CON-ne-lc, CON-en-lc, CON-en-moljpa).

### Entries in matters.json

Edges are from `experiments/method-pilot/reference/matters.json` (`#n` is the atom number in the item). Only edges whose result turns on the scope of the words in question are listed.

- `e003` (overlaps, high, C2): `sch5.5` "केन्द्रीय योजना, केन्द्रीय बैंक, वित्तीय नीति, मुद्रा र बैंकिङ्ग, मौद्रिक नीति, विदेशी अनुदान, सहयोग र ऋण" (LC: "Central planning, central bank, financial policies, monetary and banking, monetary policies, foreign grants, aid and loans") (atom 5, banking) with `sch6.2#1`.
- `e004` (overlaps, medium, C2): `sch5.5#6` (monetary policy; central bank) with `sch6.2#1`.
- The other sch6.2 edges (`e005`, `e006`, `e031`, `e064`, `e065`, `e143`, `e144`) concern foreign grants, aid and cooperatives, and do not turn on this question.

**LGOA s.11.** No `lgoa_links` entry maps a s.11 function to `sch6.2#1`. LGOA s.11(2)(b) (cooperative institutions) is linked to `sch8.2` and `sch9.1`, which concern the cooperatives atom only.
