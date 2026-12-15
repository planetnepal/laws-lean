# Fetch report: constitution

Task: Constitution of Nepal 2015 (नेपालको संविधान, 2072 BS). This covers the authoritative Nepali text as amended, every English translation found, and the two amendment Acts.
Retrieved: 2026-12-15 (UTC). Sources file: `data/versions/sources.d/constitution.toml` (18 entries; every hash and size was checked against the bytes on disk).

## What was fetched

Redistributable corpus (`data/corpus/np/raw/`), all published by Government of Nepal bodies:

| Slug / file | What it is | Amended up to |
|---|---|---|
| `constitution-of-nepal-2072/ne-lawcommission-unicode-bhadra-2081.pdf` | Law Commission, current Nepali consolidated text | 2nd amendment (2077-03-04) |
| `constitution-of-nepal-2072/ne-lawcommission-2021-wayback-20231114.pdf` | Law Commission, earlier (2021) Nepali upload, from the Wayback Machine | 2nd amendment |
| `constitution-of-nepal-2072/ne-moljpa-as-promulgated-2072.pdf` / `.docx` | MoLJPA, text as promulgated (Gazette 2072-06-03) | none |
| `constitution-of-nepal-2072/ne-moljpa-consolidated-1st-amendment.pdf` | MoLJPA, consolidated after the 1st amendment | 1st amendment (2072-11-16) |
| `constitution-of-nepal-2072/ne-moljpa-consolidated-2nd-amendment.pdf` / `.docx` | MoLJPA, current consolidated text (the DOCX is clean Unicode, the best parse base) | 2nd amendment |
| `constitution-of-nepal-2072/en-lawcommission-2nd-amendment.pdf` | Law Commission, current English translation | 2nd amendment |
| `constitution-of-nepal-2072/en-lawcommission-2023-wayback-20240717.pdf` | Law Commission, earlier English upload, from the Wayback Machine | 2nd amendment |
| `constitution-of-nepal-2072/en-moljpa-official-translation-2015-ag-wayback-20261021.pdf` | MoLJPA official 2015 English translation (hosted at ag.gov.np), from the Wayback Machine | none (see note) |
| `constitution-of-nepal-first-amendment-2072/ne-moljpa-first-amendment-act-2072.pdf` | **First Amendment Act, 2072** (Arts. 42, 84, 286) | n/a |
| `constitution-of-nepal-second-amendment-2077/ne-moljpa-second-amendment-act-2077.pdf` / `.doc` | **Second Amendment Act, 2077**, the map amendment (Schedule 3) | n/a |

Not redistributable (`data/corpus/np/raw/_unredistributable/constitution-of-nepal-2072/`):

| File | What it is |
|---|---|
| `en-constituteproject-nepal-2016.pdf` | Constitute Project, "2015 (rev. 2016)", unofficial translation by Nepal Law Society, International IDEA and UNDP |
| `en-constituteproject-nepal-2015.pdf` | Constitute Project, original 2015 text, same translators |
| `en-constitutionnet-with-1st-amendment.pdf` | ConstitutionNet copy of the government English translation with 1st-amendment annotations |
| `en-constitutionnet-moljpa-official-translation-2015-wayback-20160615.pdf` | ConstitutionNet copy of the MoLJPA official 2015 translation (Wayback) |
| `en-wipolex-np029en.pdf` | WIPO Lex copy of the government English translation (2015) |

No file is over 20 MB (the largest is 6.1 MB).

Handling notes:
- The two Law Commission files from the Wayback Machine came back with `Content-Encoding: gzip`. I stored the decoded PDF, which is the document itself, and recorded the hash of the gzip body in the notes.
- MoLJPA's main "Download PDF" link (`cff6c0ea-….pdf`) is byte-identical to its "consolidated with 2nd amendment" PDF, so that file is stored once.
- Nothing downloaded was run. Text was extracted only for the comparison, from a scratch directory outside the repo, using macOS PDFKit, `textutil` (for the DOCX/DOC files) and `python3 -I`.

## What could not be fetched (URLs tried)

- **Nepal Gazette (राजपत्र) copies of the amendment Acts and the constitution.** `https://rajpatra.dop.gov.np/` and `http://rajpatra.dop.gov.np/` both timed out twice (60 s and 45 s connection timeouts). The amendment Acts above are MoLJPA's Word-generated reproductions (PDFs created 2025-03-18), not Gazette scans.
- **Official English text of the two amendment Acts.** No standalone English version was found. Searches turned up only consolidated English texts.
- **Madhesh Province copy** (`https://oca.madhesh.gov.np/upload_file/files/post/1691747887_1552386218_नेपालको संविधान दोश्रो संशोधन सहित.pdf`) returned 404. It would only have duplicated the government text.
- **Old Law Commission WordPress URLs** (`/np/wp-content/uploads/2021/01/नेपालको-स‌ंविधान.pdf`, `/en/wp-content/uploads/2021/01/Constitution-of-Nepal.pdf`) return 404 since the site moved. I fetched both from the Wayback Machine instead (above).
- **ag.gov.np English file** (`https://ag.gov.np/files/Constitution-of-Nepal_2072_Eng_www.moljpa.gov_.npDate-72_11_16.pdf`) returns 404 live. I fetched it from the Wayback Machine.
- **ConstitutionNet official translation** (`http://www.constitutionnet.org/files/nepal_constitution_-_official_translaiton_eng_mljpa.pdf`) returns 404 live. I fetched it from the Wayback Machine.
- **MoLJPA 2017 "English with 1st Amendment"** (`moljpa.gov.np/en/wp-content/uploads/2017/12/Constitution-of-Nepal-_English_-with-1st-Amendment_2.pdf`) has no Wayback capture. The ConstitutionNet copy appears to be the same edition.
- **Refworld** "as amended up to 2020" (`https://www.refworld.org/legal/legislation/natlegbod/2015/en/107437`) returned HTTP 403.
- **UN Women constitutions database** has no file of its own. It links to the two old Law Commission URLs above, which I fetched from the Wayback Machine.
- **Not attempted:** HeinOnline (subscription), the Berkeley Law catalogue records (catalogue entries, not texts), Scribd and Google Drive copies (unattributed re-uploads), Wikisource (a transcription of the ag.gov.np file) and the nepallaws.com HTML.

## Which text is authoritative

The authoritative text is the **Nepali text as published in the Nepal Gazette** (promulgated 2072-06-03 BS / 2015-09-20) as amended by:
1. **नेपालको संविधान (पहिलो संशोधन), २०७२**: Gazette 2072-11-16 BS (2016-02-28). Amends Art. 42(1), Art. 84(1)(a) and Art. 286(5)–(6).
2. **नेपालको संविधान (दोस्रो संशोधन), २०७७**: authenticated and published 2077-03-04 BS (2020-06-18). Replaces Schedule 3 (the national emblem with the revised map).

Art. 7(1) makes Nepali in Devanagari script the official language. Every English version is a translation, and none of the files claims legal authority.

No Gazette copy could be fetched, so the best available stand-ins are:
- **Primary: MoLJPA consolidated text** (`ne-moljpa-consolidated-2nd-amendment.docx` and `.pdf`). The Ministry is the government's legislative ministry, and its DOCX is clean Unicode. A diff against MoLJPA's as-promulgated DOCX shows substantive changes only in Arts. 42(1), 84(1)(a) and 286(5)–(6), plus the amendment table. That matches the First Amendment Act exactly. Schedule 3 is an image in both.
- **Secondary: Law Commission consolidated text** (`ne-lawcommission-unicode-bhadra-2081.pdf`). It is the Law Commission's official publication of existing law, but its PDF text layer has broken Devanagari glyph mapping, so a reliable machine diff against MoLJPA was not possible. The structure, amendment table and dates agree.

None of the amendments touched Arts. 57–60, 134, 136 or Schedules 5–9. All differences reported below in those provisions come from translation, not from amendments.

## Discrepancies between versions

### Nepali texts and amendment Acts
- **Second Amendment date.** MoLJPA's Second Amendment Act (both the PDF and the `.doc`) prints the Gazette date as **२०७७।०३।१८**. Both consolidated Nepali texts give **२०७७।०३।०४**, the Law Commission English gives "June 18, 2020", and Ratopati (2020-06-19) reports that it was authenticated and published in the Gazette on Thursday 2020-06-18, which is 2077-03-04 BS. The "18" looks like the Gregorian day written into the BS field. **Use 2077-03-04.**
- **Mislabelled file.** On the MoLJPA page, item 5 ("…दोस्रो संशोधन समेत मिलाईएको") links a `.doc` that holds only the Second Amendment Act, not the consolidated text. It is filed under the amendment slug.
- **ag.gov.np English file name.** The name says `Date-72_11_16` (the First Amendment date), but the PDF was created 2015-11-01 and its text is the unamended 2015 translation.

### English translation families
Word-sequence comparison groups the English texts into three families:
- **M**: MoLJPA official translation, 2015/16. Files: ag.gov.np, ConstitutionNet 2015, WIPO, and ConstitutionNet "with 1st amendment". Each pair is ≥99.2% identical.
- **L**: Law Commission English, current and 2023. A revision of M (about 92% identical to M).
- **C**: Constitute Project (Nepal Law Society, International IDEA and UNDP). An independent translation (about 50% similar to L and M).

L-current and L-2023 differ in one word only: **Art. 113(4)** reads "within *fifty* days" in 2023 and "within *fifteen* days" now. The Nepali says पन्ध्र दिन (fifteen); the 2023 file was wrong.

### Articles 57–60
Checked against the Nepali (MoLJPA DOCX):
- **Terminology (L vs M).** L uses "Province / Provincial" for प्रदेश and "Rural Municipal Assembly" for गाउँ सभा. M uses "State" and "Village Assembly". The Nepali itself still says गाउँ सभा, so L's term is an interpretive modernisation following the 2017 renaming of गाउँपालिका, not a literal rendering. Other differences: 58 "Residuary" (L) vs "Residual" (M, C); 59(1) "competence" (L) vs "jurisdictions" (M); 57(4)–(5) L adds "as the case may be".
- **C does not match the Nepali in these places:**
  - **57(2):** C says the province's powers are exercised under "this Constitution and the *Federal* law". The Nepali says प्रदेश कानून (provincial law), and L and M agree.
  - **57(4):** C adds "Federal law, provincial law" for local-level powers. The Nepali names only the Constitution and law made by the गाउँ सभा or नगर सभा.
  - **57(6):** C says "pursuant to clause (5)". The Nepali says उपधारा (३) वा (५), clause (3) or (5), and L and M agree.
  - **59(3):** C says "budget shall be presented in accordance with Federal law" and drops the point that the *time* of submission (बजेट पेश गर्ने समय) is set by federal law.
  - **59(5):** C paraphrases the provision on investment priority for local communities loosely.
  - **60(4):** C adds "and the efforts made by them" as a criterion for fiscal equalization grants. The Nepali has only expenditure need and revenue capacity.
  - **60(6):** C omits that the distribution rules are "as provided for in the federal law".
  - **60(7):** C omits "balanced" (सन्तुलित).

### Articles 134 and 136
- L and M are nearly identical ("Judge" in M vs "Justice" in L; "judicial bodies" in M vs "judicial institution" in L).
- **C, Art. 134:** a loose paraphrase ("invite the case and decide it together"). No substantive error.
- **C, Art. 135** (the article between them): refers to a "Judge of the *Constitutional Court*". The enacted constitution has no Constitutional Court, only a Constitutional Bench (Art. 137). This is draft-era wording.
- **C, Art. 136:** omits "specialized courts" (विशिष्टीकृत अदालत) from the Chief Justice's responsibility. L and M include it.

### Schedules 5–9
Item counts agree in every version: 35, 21, 25, 22 and 15 items.
- **C, Schedule 5 order:** C's items are **in a different order** from the enacted text. For example, C item 2 is "Central police…", while the Nepali item 2 is युद्ध र प्रतिरक्षा (war and defence). C item numbers cannot be used to cite Schedule 5.
- **Schedule 9 item 2:** the Nepali is **शिक्षा, खेलकूद र पत्रपत्रिका** (education, *sports*, newspapers). **M and C both say "Education, *health* and newspapers"**. L corrected it to "sports". Health is item 3, so M and C list it twice.
- **C, other divergences from the Nepali:**
  - 5.25: "Standards and metrology" for नाप–तौल (weights and measures).
  - 7.23: adds "wildlife, birds… national parks".
  - 8.21: adds "wetland".
  - 9.6: "registration fee, fine" for दस्तुर, दण्ड जरिवाना.
  - 6.19: L drops "national" from राष्ट्रिय वन (national forests); C keeps it.
- **L vs M (besides the State/Province change):**
  - 5.4: शान्ति सुरक्षा is "law and order" in L and "peace, security" in M.
  - 6.1: "law and order" in L, "peace and order" in M.
  - 5.30: "Enactment of criminal and civil laws" in L, "Criminal and civil laws making" in M.
  - 7.17: "natural and non-natural disasters" in L, "man made calamities" in M.
  - 7.23: L adds "Himalayan (mountains)".
  - 8.4: सम्पत्ति कर is "property tax" in L and "wealth tax" in M.
  - 8.12: L uses "Rural Municipal Assembly".
  - 8.21: "Conservation" in L, "Protection" in M.
  - 9.13: L says "Squatters management"; M says "Landless squatters management", which is closer to सुकुम्बासी.
- **Readings shared by L and M that a modeller should know:**
  - 5.23: वायुमण्डल र अन्तरिक्ष (atmosphere and space) is rendered "air space and astronomy". C's "atmosphere and space" is closer.
  - 6.7: परिवहन (transport) is rendered "navigation". C's "transport" is closer.

Several of C's divergences (the Schedule 5 order, the Constitutional Court reference, the 57(6) clause reference) suggest it was translated partly from a pre-promulgation draft. For the Art. 57–60 and schedule pilot, **use the Nepali MoLJPA DOCX as the source of truth and L as the reference English**, and do not rely on C.

## Licence findings
- **Nepal Copyright Act 2059 (2002), s. 4** excludes court judgments, administrative decisions, news, general data and similar items from protection. It **does not expressly exclude statutes or the constitution**, and I found no general exemption for government works.
- **lawcommission.gov.np:** no copyright or reuse statement on the pages fetched.
- **moljpa.gov.np:** footer says "Copyright © Ministry of Law, Justice and Parliamentary Affairs". No reuse licence.
- **Constitute Project:** own content is CC BY-NC 3.0 "except for material identified as copyrighted by other parties". The Nepal translation is credited to Nepal Law Society, International IDEA and UNDP, with no licence. The NonCommercial terms do not fit a public repo, so these files are in `_unredistributable/`.
- **ConstitutionNet:** the site terms forbid redistribution or derivative works of content without authorization, so its copies are in `_unredistributable/`.
- **WIPO Lex:** no reuse terms established for this file, so it is in `_unredistributable/`.

**Decision (project owner, 2026-12-15):** official Government of Nepal publications of the enacted text and its official translations are treated as public and stay in the main raw folder. They are recorded with `licence = "public: official Government of Nepal legal text; no explicit licence published; treated as public by project decision 2026-12-15"`. No published licence statement backs this, and the MoLJPA footer asserts site copyright. The five third-party files stay in `_unredistributable/`.

DONE
