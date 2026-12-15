# Fetch report: subordinate-acts

Session: subordinate-acts, 2026-12-15. Source records are in `data/versions/sources.d/subordinate-acts.toml`
(7 files). All bytes are stored unmodified, and each sha256 and size was checked against the file on
disk. No file is over 20 MB; the largest is 2.38 MB. Nothing downloaded was executed. Text was extracted
for inspection only, with pypdf in a scratch venv outside the repo, run with `python -I`.

## What was fetched

### Local Government Operation Act, 2074 (स्थानीय सरकार सञ्चालन ऐन, २०७४), slug `local-government-operation-act-2074`

| File | Lang | Version | Source |
|---|---|---|---|
| `lgoa-2074-ne-lawcommission.pdf` | ne | **current consolidation**, amended up to 2081-12-18 | Law Commission (live) |
| `lgoa-2074-ne-lawcommission-2020-12.pdf` | ne | historical, amended up to 2077-04-13 | Law Commission old site, via Internet Archive |
| `lgoa-2074-ne-moljpa-upto-2074-kartik.pdf` | ne (Preeti font) | historical, as enacted | MoLJPA edition, via FAOLEX |
| `_unredistributable/.../local-governance-bill-2073-en-adb.pdf` | en | unofficial translation of the **bill**, not the act | ADB LPR portal |

Amendment status: authenticated 2074-06-29 BS (2017-10-15 AD); Act No. 26 of 2074. Amended by:
1. Finance Act 2075 (2075-03-32)
2. Some Nepal Acts Amendment Act 2075 (2075-11-19)
3. Federation, Province and Local Level (Coordination and Inter-relation) Act 2077 (2077-04-13). Its s.35 repealed LGOA s.105.
4. Act amending some Nepal Acts on good-governance promotion and public-service delivery, 2081 (2081-12-18). The Ordinance of 2081-09-29 that preceded it inserted s.11(2)(n)(11a) (ambulance and fire-engine operation) and replaced s.116 (acting office-holders). I confirmed both in the current text.

I found no later amendment. I text-searched these instruments and none touches the LGOA: Finance Acts
2082 and 2083, the omnibus Some Nepal Acts Amendment Act 2082, and every 2081–2083 ordinance on the Law
Commission's ordinance and recent-act pages (13 instruments). Caveat: pypdf extraction of these Word PDFs
drops some glyphs, so a text search can miss a match. A manual check of the 2083 Finance Act and of the
2083 omnibus ordinances (`/content/13566`, `/13642`, `/13645`) would settle it.

### Federation, Province and Local Level (Coordination and Inter-relation) Act, 2077 (सङ्घ, प्रदेश र स्थानीय तह (समन्वय तथा अन्तरसम्बन्ध) ऐन, २०७७), slug `federal-province-local-coordination-act-2077`

| File | Lang | Version | Source |
|---|---|---|---|
| `coordination-act-2077-ne-lawcommission.pdf` | ne | **current consolidation**, amended up to 2082-04-14 | Law Commission (live) |
| `coordination-act-2077-en-lawcommission-2021.pdf` | en | Law Commission translation **as enacted** (2021-11) | Law Commission old English site via Internet Archive; byte-identical to FAOLEX NEP227032 |

Amendment status: authenticated 2077-04-13 BS (2020-07-28 AD); Act No. 11 of 2077. It has one
amendment, by the Some Nepal Acts Amendment Act 2082 (Act No. 06 of 2082, authenticated 2082-04-14),
s.73, which rewords s.28(3). The current Law Commission text includes that change.

### Supporting instrument, slug `some-nepal-acts-amendment-act-2082`

`some-nepal-acts-amendment-act-2082-ne.pdf` is the omnibus amending act, saved as evidence for the
Coordination Act's status. It amends 76 acts, including the Coordination Act (s.73) but not the LGOA.
The Law Commission site does not list it, so the copy comes from the Ministry of Home Affairs (DAO
Kailali) server.

## Which text is authoritative

The Nepali text is authoritative for both acts. The current Law Commission consolidations
(`*-ne-lawcommission.pdf`) are the working texts. They are consolidations, not Gazette (Rajpatra)
prints; I did not fetch Gazette copies. English translations are reference only.

## Could not find or fetch

- **No official English LGOA.** The old Law Commission English site, in the Internet Archive CDX for
  `lawcommission.gov.np/en/wp-content/uploads/*` (2018–2022), has no LGOA translation, and the new
  GIWMS site (`lawcommission.gov.np`, English mode via `/change_language/?lang=en`) serves only the
  Nepali PDF on `/content/12760/...`. FAOLEX `NEP209136.pdf` is the Nepali Law Commission file
  (identical sha256), not English, even though UNEP LEAP labels the record English. The only English
  text found is the ADB bill translation, which is unofficial, third-party and pre-enactment.
- **MoFAGA** (`https://mofaga.gov.np/`, `http://mofaga.gov.np/`, `https://www.mofaga.gov.np/`):
  connections timed out (45–60 s) every time. The archived `/act` page (Wayback 20200201222617) loads
  its table by script, and archived download links are opaque encrypted `download-notice/...` tokens,
  so I could not identify an English act there.
- **Old Law Commission URLs, now 404:** `https://www.lawcommission.gov.np/en/wp-content/uploads/2021/11/Federation-Province-and-Local-Level-Act-2020-.pdf`
  and `https://lawcommission.gov.np/np/wp-content/uploads/2021/01/संघ-प्रदेश-र-स्थानीय-तह-समन्वय-तथा-अन्तरसम्बन्ध-ऐन-२०७७.pdf`.
  The Wayback capture of the latter (20240616121950) is an 813-byte non-PDF, so the as-enacted Nepali
  Coordination Act was **not** obtained. Only the current consolidation and the as-enacted English
  translation are on file.
- Law Commission site search (`/search/?q=...`) returns no results for either English title.
- Not saved, on purpose: DPNet's Nepali LGOA copy (`https://dpnet.org.np/uploads/files/स्थानीय-सरकार-सञ्चालन- ऐन  2019-05-13 09-19-09.pdf`),
  a third-party duplicate; and the 2081 good-governance Ordinance (Law Commission `/content/13505`),
  which the 2081 Act replaced.

## Discrepancies noticed

- **English Coordination Act is out of date.** In the English s.28(3), "Chairperson to the Council
  shall call a meeting" leaves unclear which council it means. The 2082 amendment makes it the Chair of
  the Inter-provincial Council convening that Council.
- FAOLEX metadata calls the Coordination Act "repealed". The Law Commission lists it as in force and it
  was amended in 2082, so the metadata looks wrong.
- The current Nepali Coordination Act PDF differs in form from the other Law Commission PDFs: its pages
  carry no `www.lawcommission.gov.np` header, its PDF author is `opmcm-hp`, and it was created
  2025-10-08 although the landing page is dated २९ साउन, २०८१.
- LGOA naming: the ADB bill uses the short title "The Local Governance Act, 2073", and FAOLEX/UNEP
  also list a "Local Governance Act, 2074". The enacted short title is "स्थानीय सरकार सञ्चालन ऐन, २०७४"
  (Local Government Operation Act). The Law Commission's English page slug says "local-government-regulation-ac".
- The LGOA s.105 slot appears as dots in the current consolidation. This is expected: s.105 was
  repealed by Coordination Act s.35.
- The MoLJPA 2074 edition uses the legacy Preeti font, so text extraction gives mojibake. A Unicode
  conversion step is needed before anyone diffs it against later versions.

## Licence findings

- The Law Commission site publishes no reuse terms; `/pages/disclaimer` and `/pages/terms-and-conditions`
  return empty pages. No licence statement was found on FAOLEX, MoHA or the Internet Archive copies.
- Nepal's Copyright Act 2059 (2002), s.4, removes protection from court judgments, administrative
  decisions and similar material, but statutes are not expressly listed. The Act also says the
  Government of Nepal holds copyright in works it prepares. Every licence field is therefore `unknown`.
- Judgment call: the six government-published texts of enacted law (Law Commission, MoLJPA, MoHA) stay
  in the main raw tree, because they are the state's own public promulgations of law, as the other
  corpus folders already treat them. If the project wants a stricter rule, move them under
  `_unredistributable/`. The **ADB bill translation** is third-party with no stated licence, so it is
  in `data/corpus/np/raw/_unredistributable/local-government-operation-act-2074/`.

DONE
