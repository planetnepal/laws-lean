# Fetch report: fiscal

Task: Nepali fiscal law for a computational pilot. Retrieved 2026-12-15 (UTC). Every file is
listed with URL, sha256, size, fiscal year and licence in `data/versions/sources.d/fiscal.toml`
(25 entries). The files are under `data/corpus/np/raw/<slug>/`, with translations under
`data/corpus/np/raw/_unredistributable/<slug>/`. No file in either folder was executed or
imported. Text was extracted to a scratch directory outside the repo with pypdf and pdfminer,
run under `python -I`.

Dates are Bikram Sambat (BS) unless marked CE. A Nepali fiscal year runs from 1 Shrawan to the
end of Asar: FY 2083/84 began 2083-04-01 BS, which is mid-July 2026 CE.

## 1. What was fetched

| Priority | Document | Files (slug / file) | Fiscal year | English text |
|---|---|---|---|---|
| 1 | Intergovernmental Fiscal Arrangement Act 2074 (अन्तर–सरकारी वित्त व्यवस्थापन ऐन, २०७४) | `np-igfa-2074/lawcommission-np.pdf` (Nepali, consolidated through the 2075 amendments); `_unredistributable/np-igfa-2074/mof-en-version.pdf` (MoF English, original 2017 text) | not year-specific; in force for FY 2082/83 and 2083/84 | MoF "English Version" exists but is not marked authenticated and predates the 2075 amendments |
| 2 | Income Tax Act 2058 (आयकर ऐन, २०५८) | `np-income-tax-act-2058/lawcommission-np.pdf` (through FA 2083); `ird-np-amended-fa2082.pdf` (through FA 2082); `ird-np-amended-fa2081.pdf` (through FA 2081); `_unredistributable/np-income-tax-act-2058/ird-en-unofficial-2078.pdf` | FY 2083/84 / 2082/83 / 2081/82 / 2078/79 | IRD English is "Unofficial Translation", amended only to FA 2078 |
| 2 | Finance Act 2081 (आर्थिक ऐन, २०८१) | `np-finance-act-2081/lawcommission-np.pdf` | FY 2081/82 | none found |
| 2 | Finance Act 2082 | `np-finance-act-2082/lawcommission-np.pdf` | FY 2082/83 | none found |
| 2 | Finance Act 2083 (current baseline) | `np-finance-act-2083/lawcommission-np.pdf` (enacted, Unicode); `ird-np.pdf` (Gazette scan, 50 MB); `mof-finance-bill-2083-np.pdf` (Bill as tabled) | FY 2083/84 | none found |
| 2 | Ordinance amending certain finance-related Acts 2083 (अर्थ सम्बन्धी केही नेपाल ऐनलाई संशोधन गर्ने अध्यादेश, २०८३) | `np-finance-amendment-ordinance-2083/lawcommission-np.pdf` | FY 2083/84, from 2083-08-23 | none found |
| 3 | NNRFC Act 2074 (राष्ट्रिय प्राकृतिक स्रोत तथा वित्त आयोग ऐन, २०७४) | `np-nnrfc-act-2074/lawcommission-np.pdf` (Unicode); `nnrfc-np.pdf` (NNRFC scan, 20.8 MB) | not year-specific | none found on the Law Commission or NNRFC sites |
| 3 | NNRFC revenue-sharing (VAT/excise divisible funds) recommendation | `nnrfc-revenue-sharing-2082-83-to-2086-87/nnrfc-np.pdf` (dated 2081-12-11) | FY 2082/83 to 2086/87, covering 2083/84 | none |
| 3 | NNRFC fiscal-equalisation grant recommendation | `nnrfc-fiscal-equalization-grant-2083-84/nnrfc-np.pdf` (dated 2082-11-29) | FY 2083/84 | none |
| 3 | NNRFC royalty-sharing recommendations | `nnrfc-royalty-sharing-2083-84/nnrfc-np.pdf` (forest, mines, radio frequency; 2083-02-13); `nnrfc-royalty-sharing-hydro-mountaineering-2083-84/nnrfc-np.pdf` (mountaineering, electricity; 2083-02-29) | FY 2083/84 | none |
| 3 | NNRFC recommendation to revise IGFA Schedule 4 | `nnrfc-royalty-structure-review/nnrfc-np.pdf` (dated 2081-11-02) | proposal, no FY | none |
| 3 | MoF intergovernmental fiscal transfer table | `mof-ig-fiscal-transfer-2083-84/mof-np.pdf`; `mof-ig-fiscal-transfer-2082-83/mof-np.pdf` (earlier version) | FY 2083/84; FY 2082/83 | none |
| 4 | VAT Act 2052 (मूल्य अभिवृद्धि कर ऐन, २०५२) | `np-vat-act-2052/lawcommission-np.pdf` (through FA 2083); `ird-np-amended-fa2082.pdf` (through FA 2082); `_unredistributable/np-vat-act-2052/ird-en-unofficial-2078.pdf` and `ird-en-unofficial-schedules-2078.pdf` | FY 2083/84 / 2082/83 / 2078/79 | IRD English is current only to FA 2078 |

**No official English text exists** for any of these documents. The English IGFA, Income Tax Act
and VAT Act files are government-published translations. They are labelled unofficial (IRD) or
not labelled authenticated (MoF), and all are out of date. Nothing in English was found for the
Finance Acts 2081-2083, the 2083 Ordinance, the NNRFC Act, the NNRFC recommendations or the MoF
transfer tables.

**Files over 20 MB:**
- `np-finance-act-2083/ird-np.pdf`: 49,961,163 bytes, 415 image-only pages.
- `np-nnrfc-act-2074/nnrfc-np.pdf`: 20,758,974 bytes, 21 image-only pages.

Both duplicate smaller Unicode Law Commission texts and could be dropped from the repo if size
matters.

## 2. Figures requested, as the fetched Nepali text states them

The Law Commission PDFs have a broken font-to-Unicode mapping. Text extracts with substitutions
such as द→ि, श→ि, त→र्त, य→र्, and ध्र dropped in पन्ध्र, but numbers and number words stay
legible. Each figure below is given two ways:
- **Extracted:** the text exactly as extracted from the file. This is what the file states, but
  rendered with the broken glyph mapping.
- **Normalised:** my reading in standard Devanagari.

The IRD consolidation extracts more cleanly.

### 2.1 IGFA section 6 (VAT and excise sharing)

Source: `data/corpus/np/raw/np-igfa-2074/lawcommission-np.pdf`, s.6(1) on p.3 and s.6(2) on p.4.

- **Extracted:** `(२) उपदफा (१) बमोजजम सङ्घीय विभाज्य कोषमा जम्मा भएको रकममध्ये सत्तरी प्रमतशत नेपाल सरकारलाई, पन्र प्रमतशत प्रदेशलाई र पन्र प्रमतशत स्थानीय तहलाई बााँडफााँट गररनेछ ।`
- **Normalised:** "…सत्तरी प्रतिशत नेपाल सरकारलाई, पन्ध्र प्रतिशत प्रदेशलाई र पन्ध्र प्रतिशत स्थानीय तहलाई बाँडफाँट गरिनेछ।"
- **Values:** 70% to the Government of Nepal, 15% to the provinces, 15% to the local levels. The
  base is VAT plus excise on domestic production, credited to the Federal Divisible Fund under
  s.6(1).

Related percentages in the same file:
- **s.5(2), p.3:** "साठ्ठी प्रमतशत … स्थानीय सजञ् र्त कोषमा … र्ालीस प्रमतशत … प्रदेश सजञ् र्त कोषमा".
  Of the house-land registration fee, entertainment tax and advertisement tax, local levels keep
  60% and pay 40% to the province.
- **s.6क (6A), p.4, added by FA 2075:** "साठ्ठी प्रमतशत प्रदेश सरकारलाई र र्ालीस प्रमतशत स्थानीय तहलाई".
  Vehicle tax is split 60% to the province and 40% to the local levels.

The English text agrees on s.6(2), at
`_unredistributable/np-igfa-2074/mof-en-version.pdf` p.4: "seventy percent shall be distributed
to the Government of Nepal, fifteen percent to the State and fifteen percent to the Local Level."

### 2.2 IGFA section 7 and Schedule 4 (royalty sharing)

**Section 7.** Source: `np-igfa-2074/lawcommission-np.pdf` p.5. It states no percentage itself.

- **Extracted, 7(2):** `(२) उपदफा (१) बमोजजमको कोषमा रहेको रोयल्टीको बााँडफााँट नेपाल सरकारले अनुसूर्ी -४ बमोजजम िावषिक रूपमा गनेछ ।`
- **Normalised:** "…रोयल्टीको बाँडफाँट नेपाल सरकारले अनुसूची-४ बमोजिम वार्षिक रूपमा गर्नेछ।"

**Schedule 4** (अनुसूची-४, "प्राकृ मतक स्रोतको रोयल्टीको बााँडफााँट (प्रमतशतमा)"). Source: same file,
p.20.

| क्र.सं. | रोयल्टीको शीर्षक | नेपाल सरकार | सम्बन्धित प्रदेश | सम्बन्धित स्थानीय तह |
|---|---|---|---|---|
| १ | पर्वतारोहण (extracted: पिितारोहण) | ५० | २५ | २५ |
| २ | विद्युत | ५० | २५ | २५ |
| ३ | वन (extracted: िन) | ५० | २५ | २५ |
| ४ | खानी तथा खनिज | ५० | २५ | २५ |
| ५ | पानी तथा अन्य प्राकृतिक स्रोत | ५० | २५ | २५ |

Note (२) to the schedule: the Government may review these shares every five years on NNRFC
recommendation, by notice in the Nepal Gazette. The English text (p.27) gives the same 50/25/25
for all five heads.

### 2.3 Individual income-tax rate bands, FY 2082/83

Source: `data/corpus/np/raw/np-income-tax-act-2058/ird-np-amended-fa2082.pdf`, Schedule 1
(अनुसूची-१) s.1(1), PDF page 157 (printed "(157)"). This is the IRD consolidation as amended by
Finance Act 2082. FA 2082 itself (`np-finance-act-2082/lawcommission-np.pdf`, s.37) did not
replace these bands.

Resident individual (बासिन्दा प्राकृतिक व्यक्ति):

- **(क)** `पााँच लाख रुपैयााँसम्म रोजगारीको करयोग्य आय भएमा एक प्रमतित` = up to Rs 5,00,000: **1%**.
  The 1% is not charged on the income of sole-proprietor-firm taxpayers, on pension income, or on
  income of a person contributing to the pension fund or the contribution-based social security
  fund.
- **(ख)** `पााँच लाख रुपैयााँभन्दा बढी तर सात लाख रुपैयााँसम्म … पााँच हजार रुपैयााँ र पााँच लाख रुपैयााँभन्दा बढी करयोग्य आयमा दि प्रमतित` = Rs 5-7 lakh: Rs 5,000 plus **10%** of the excess.
- **(ग)** `सात लाख रुपैयााँभन्दा बढी तर दि लाख रुपैयााँसम्म … पच्चीस हजार रुपैयााँ र … बीस प्रमतित` = Rs 7-10 lakh: Rs 25,000 plus **20%**.
- **(घ)** `दि लाख रुपैयााँभन्दा बढी तर बीस लाख रुपैयााँसम्म … पचासी हजार रुपैयााँ र … तीस प्रमतित` = Rs 10-20 lakh: Rs 85,000 plus **30%**.
- **(ङ)** `बीस लाख रुपैयााँभन्दा बढी पचास लाख रुपैयााँसम्म करयोग्य आय भएमा खण्ड (घ) बमोशजम लागेको करको दरमा थप बीस प्रमतित र पचास लाख रुपैयााँभन्दा बढी करयोग्य आय भएमा बढी भए जमत करयोग्य आयको खण्ड (घ) बमोशजम लागेको करको दरमा थप तीस प्रमतित अमतररि कर।`
  - Rs 20-50 lakh: an additional tax of 20% of the clause (घ) rate.
  - Above Rs 50 lakh: an additional 30% of that rate on the excess.
  - As commonly applied, this gives 36% and 39%. That arithmetic is my reading; the text states
    it as "additional 20/30 percent of the rate".

Couple (दम्पती) electing under s.50, s.1(2), same file p.158:
- up to Rs 6 lakh: 1%;
- Rs 6-8 lakh: Rs 6,000 plus 10%;
- Rs 8-11 lakh: Rs 26,000 plus 20%;
- Rs 11-20 lakh: Rs 86,000 plus 30%;
- above Rs 20 lakh and above Rs 50 lakh: the same additional 20% / 30% as clause (ङ).

### 2.4 Individual income-tax rate bands, FY 2083/84 (baseline)

Source: `data/corpus/np/raw/np-finance-act-2083/lawcommission-np.pdf`, s.57(26)(क), p.198.
Finance Act 2083 replaces Schedule 1 s.1(1), retitles it "प्राकृतिक व्यक्ति वा दम्पतीको", and
under (ख) deletes s.1(2), the separate couple schedule.

The same text appears in:
- the Law Commission consolidation `np-income-tax-act-2058/lawcommission-np.pdf`, p.150, annotated
  "आर्थिक ऐन, २०८३ द्वारा संशोधित";
- the MoF Bill `np-finance-act-2083/mof-finance-bill-2083-np.pdf`, PDF p.230-231 (printed
  228-229).

Resident individual or couple:

- **(क)** Extracted: `िि लाख रुपैर्ााँसम्म रोजगारीको करर्ोग्र् आर् भएमा एक प्रर्तित`. Normalised:
  "दश लाख रुपैयाँसम्म रोजगारीको करयोग्य आय भएमा एक प्रतिशत". Up to Rs 10,00,000: **1%**, with
  the same sole-proprietor, pension and social-security proviso as FY 2082/83.
- **(ख)** Extracted: `िि लाख रुपैर्ााँभन्िा बढी तर पन्र लाख रुपैर्ााँसम्म … िि हजार रुपैर्ााँ र िि लाख रुपैर्ााँभन्िा बढी करर्ोग्र् आर्मा िि प्रर्तित`. Normalised: "दश लाख … पन्ध्र लाख … दश हजार … दश प्रतिशत". Rs 10-15 lakh: Rs 10,000 plus **10%**.
- **(ग)** Extracted: `पन्र लाख रुपैर्ााँभन्िा बढी तर पशचचस लाख रुपैर्ााँसम्म … साठी हजार रुपैर्ााँ र … र्बस प्रर्तित`. Rs 15-25 lakh: Rs 60,000 plus **20%**.
- **(घ)** Extracted: `पशचचस लाख रुपैर्ााँभन्िा बढी करर्ोग्र् आर् भएमा … िुई लाख साठी हजार रुपैर्ााँ र … सत्ताईस प्रर्तित`. Above Rs 25 lakh: Rs 2,60,000 plus **27%**.
- **(ङ)** Extracted: `चार्लस लाख रुपैर्ााँभन्िा बढी करर्ोग्र् आर् भएमा बद्धढ भए जर्त करर्ोग्र् आर्मा खण्ड (घ) बमोशजम लागेको करको िरमा थप िुई प्रर्तित द्धवन्िुले अर्तररि कर।`
  Normalised: "चालीस लाख … थप दुई प्रतिशत विन्दुले अतिरिक्त कर". Above Rs 40 lakh: an additional
  **2 percentage points** on the excess, i.e. 29% at the margin.

Consistency check: the stated fixed amounts agree with the bands (10 lakh × 1% = 10,000;
+5 lakh × 10% = 60,000; +10 lakh × 20% = 2,60,000). The Law Commission consolidation (p.150) reads
the number words cleanly: "दश लाि … दश प्रमिशि … मबस … सत्ताईस … दुई प्रमिशि ववन्त्दुले".

## 3. Which text is authoritative

1. **Nepal Gazette (नेपाल राजपत्र) publication.** The only one fetched is the IRD image-only scan
   of Finance Act 2083 (`np-finance-act-2083/ird-np.pdf`), which needs OCR before it can be
   compared with the Unicode texts.
2. **Law Commission (lawcommission.gov.np) consolidated Nepali texts.** These are the standard
   working texts and the best machine-readable base:
   - IGFA: through 2075-11-19.
   - Income Tax Act and VAT Act: through FA 2083.
   - NNRFC Act: through 2075-11-19.
   - Finance Acts 2081, 2082 and 2083 as enacted.
3. **IRD consolidations.** Official department compilations, useful for the FY 2082/83 and
   2081/82 snapshots.
4. **English translations.** Not authoritative; the Nepali text governs.

For FY 2083/84 the Ordinance of 2083-08-23 must be layered on top of the Law Commission
consolidations. It amends the Income Tax Act (ss.10, 11(3ङ), 12घ, disposal rules) and the VAT
Act, but not the Schedule 1 rate bands.

NNRFC recommendations are authoritative for formula and allocation but are not statutes. The
IGFA gives them effect: s.6(4) for divisible-fund shares, s.8 for equalisation grants, and
Schedule 4 notes for royalty.

## 4. Discrepancies noticed

1. **Finance Act 2083 file is labelled a Bill.** The Law Commission page "आर्थिक ऐन, २०८३" serves
   a CDN file named "आर्थिक विधेयक, २०८३" (Bill). The content is the enacted Act: Gazette
   2083-03-30, Act no. 10 of 2083, 389 pp. MoF hosts the 450-page Bill. The rate bands in the
   Bill and the Act are identical.
2. **The English IGFA (MoF, PDF dated 2018-03-05) is the unamended 2017 text.**
   - It lacks s.6A (vehicle-tax 60/40 sharing).
   - It has the old s.5 single-tax-administration wording, without the 60/40 split in s.5(2).
   - It says "State" for प्रदेश ("Province" after the 2075 amendment that conformed the Act to the
     Constitution).
   - Sections 6(2) and 7 and Schedule 4 percentages agree with the Nepali text.
3. **Schedule 4 vs the NNRFC review.**
   - The NNRFC recommended on 2081-11-02 (`nnrfc-royalty-structure-review`, p.6) replacing the
     uniform 50/25/25 with source-specific shares, e.g.:
     - mountaineering 49/24/27;
     - electricity 46/24/30 on 80%, with 20% to transmission-affected local levels;
     - national forest 23/48/29; protected areas 48/22/30;
     - mines and minerals 41/27/32; radio frequency 55/21/24; other 50/25/25.
   - The Law Commission IGFA text (PDF dated 2024-08-07) still shows 50/25/25.
   - Both FY 2083/84 royalty recommendations (2083-02-13 and 2083-02-29) still cite and apply
     50/25/25.
   - No Gazette notice amending Schedule 4 was found. For the pilot, treat 50/25/25 as the law in
     force.
4. **Finance Act 2081 date.** The Law Commission Income Tax Act amendment table gives
   "आर्थिक ऐन, २०८१ … २०८१।०४।०१", but the Finance Act 2081 PDF header gives authentication and
   publication as 2081-4-4.
5. **Amendment tables differ.** The Law Commission tables for the Income Tax Act and VAT Act start
   at 2063 / 2058 and omit the Finance Ordinances 2059-2062 and Finance Acts 2063-2074 that the
   IRD consolidations list. Use the IRD tables for amendment history.
6. **FY 2083/84 rate structure changed substantially from FY 2082/83:**
   - the 1% band rose from Rs 5 lakh to Rs 10 lakh;
   - the separate couple schedule was deleted;
   - the top marginal structure (30% plus additional 20%/30%) was replaced by 27% plus 2 points
     above Rs 40 lakh.
   This is not an extraction error: three independent files agree (FA 2083, the Law Commission
   consolidation and the MoF Bill).
7. **The Law Commission consolidations predate the 2083 Ordinance.** The Income Tax and VAT
   consolidations were built 2026-07-27 and 2026-07-31; the Ordinance came on 2083-08-23. They do
   not include it.
8. **Interim provisions bearing on IGFA s.5.** FA 2082 s.33 and FA 2083 s.53 provide interim
   administration of the IGFA house-land registration fee: federal offices collect it at
   province/local rates until those levels have capacity. These are not textual amendments to
   IGFA.
9. **Text extraction.**
   - The MoF FY 2083/84 transfer table uses a legacy non-Unicode font, so its figures cannot be
     machine-read without OCR or font remapping.
   - The FY 2082/83 table is extractable.
   - All Law Commission PDFs have the lossy glyph mapping noted in §2.
10. **NNRFC "date" labels.** The NNRFC listing pages show "१० भदौ, २०८३" for everything. That
    looks like a site-migration date, not a publication date; the recommendation dates above are
    taken from the documents.

## 5. Could not find or fetch

- **Old MoF URLs** (site migrated; all return 404):
  - `https://www.mof.gov.np/public/uploads/document/file/An Act Made to Intergovernmental Fiscal Arrangement final 11-15_20180305120026.pdf`
  - the same path under `https://mof.gov.np/uploads/...`
  - `.../1702795515_अन्तर–सरकारी-वित्त-व्यवस्थापन-ऐन-२०७४.pdf`
  - `.../राष्ट्रिय प्राकृतिक स्रोत तथा वित्त आयोग ऐन, २०७४_20171114092248.pdf`
  - The English IGFA was found instead at its new CDN location via
    `https://mof.gov.np/content/576/`.
- **Old IRD URLs** (site migrated; all return 404): `https://ird.gov.np/public/pdf/2055579511.pdf`,
  `https://www.ird.gov.np/public/pdf/379988550.pdf`, `.../1747549774.pdf` and
  `.../1140227555.pdf`. Current equivalents were fetched from the IRD category pages.
- **FCGO copy of IGFA:** `https://old.fcgo.gov.np/storage/uploads/publications/20220214130917_अन्तरसरकारी-वित्त-व्यवस्थापन ऐन.pdf` failed because the host does not resolve. Not needed.
- **Wayback Machine:** the availability API returned no snapshot for the MoF English IGFA URL, and
  the CDX endpoint returned "Temporarily Offline".
- **NNRFC old URL:** `https://nnrfc.gov.np/uploads/resources/2025-03-25/राजस्व_वाँडफाँड_सिफारिस_final.2082.831.pdf`
  returns 404. The same recommendation was fetched from `https://nnrfc.gov.np/content/84/`.
- **No FY 2083/84-only VAT/excise revenue-sharing recommendation exists on nnrfc.gov.np.** The
  five-year recommendation for 2082/83-2086/87 is the operative one.
- **Not fetched (out of scope or secondary):**
  - NNRFC conditional-grant and internal-loan recommendations for 2083/84
    (`/content/212/`, `/content/213/`);
  - provincial-to-local grant and vehicle-tax recommendations (`/content/272/`, `/content/273/`,
    `/content/276/`);
  - royalty source-data files (`/content/279/`, `/content/283/`);
  - IRD Finance Act 2083 information booklet (`/content/13632/`);
  - the FAOLEX/LEAP English listing for the NNRFC Act (a third-party translation, which would be
    unredistributable anyway).
- **No official English text exists** for any of the four priorities. The English files fetched
  are unofficial or unauthenticated translations, current only to 2017 (IGFA) or FA 2078
  (Income Tax Act, VAT Act).

## 6. Licence findings

- **No reuse terms on any source site.** lawcommission.gov.np, mof.gov.np, nnrfc.gov.np and
  ird.gov.np state no licence. The IRD site footer reads "© Copyright Inland Revenue Department.
  All Rights Reserved".
- **Nepal Copyright Act 2059**, read via WIPO Lex text 189129:
  - s.4 excludes from protection thoughts, news, concepts, principles, court judgments,
    administrative decisions, folklore and general data. It does **not** name statutes.
  - The table of contents lists s.40 "Copyright Government of Nepal". Its body could not be read
    verbatim; secondary summaries say it vests copyright in works the Government prepares.
  - So redistribution of official statutory texts is not expressly established.
- **What I did:**
  - Official Nepali statutes, Finance Acts, the Ordinance, IRD consolidations, MoF tables and the
    Bill are kept in the main raw folder as official publications of enacted law or government
    data, with `licence = "unknown: …"` explaining this. This matches the sibling constitution
    task.
  - NNRFC recommendations are also kept there. As a constitutional body's recommendations to the
    government, they are arguably "administrative decisions" under s.4.
  - All English translations (MoF IGFA, IRD Income Tax Act, IRD VAT Act and schedules) are under
    `_unredistributable/`. Each is a separate translated work with no stated reuse terms, and IRD
    asserts "All Rights Reserved".
- **For the maintainers to settle:** if the repo should only hold files with an established
  licence, the official Nepali files would also have to move to `_unredistributable/`. Settling
  s.40 against the Nepali text of the Copyright Act would decide it.

DONE
