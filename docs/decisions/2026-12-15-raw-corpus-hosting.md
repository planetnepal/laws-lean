# Raw source documents: register publicly, host privately

- **Date:** 2026-12-15
- **Status:** accepted

## Context

The Phase 0 corpus is 50 documents (177 MB):
- the Constitution of Nepal, its amendment Acts and its English translations;
- two subordinate Acts;
- the fiscal Acts and Finance Acts, Finance Commission recommendations and Ministry of Finance
  tables.

They are recorded in `data/versions/sources.d/*.toml` and described in
`data/versions/fetch-reports/`.

No source site states reuse terms, and the Inland Revenue Department's site says "All Rights
Reserved". Nepal's Copyright Act 2059, section 4, removes protection from court judgments and
administrative decisions but does not name statutes, and section 40 reportedly vests copyright in
works the Government prepares. Third-party translations (Constitute Project, ConstitutionNet, WIPO
Lex) are separate works with no licence that fits a public repository.

The files are also large: one Gazette scan is 62 MB.

## Decision

1. **The register is public; the bytes are not.** This repository keeps, for every file, its URL,
   publisher, version, retrieval date, size and sha256. `data/corpus/np/raw/` is git-ignored.
2. **Anyone can rebuild the corpus and prove it is identical.**
   - `python3 tools/corpus.py verify` checks every registered file.
   - `python3 tools/corpus.py fetch` downloads whatever is missing from its recorded URL, or from
     the recorded archive capture where the official URL has died. It keeps a file only if its
     sha256 matches.
3. **A private Git mirror backs up the exact bytes**, for files whose URLs die or change. It is
   maintained by the project owner outside this repository and backed up encrypted. `fetch` uses it
   only for files it could not recover from their URLs, and only when given its URL in `--mirror`
   or `LAWS_LEAN_CORPUS_MIRROR`.
4. **Derived text is published sparingly.** The verbatim spans quoted in `.rule` files and reports
   are short extracts used for legal analysis. Whole documents and full clause-level text dumps are
   not published until reuse is confirmed.

## Revisit when

- **The Nepal Law Commission or another competent body confirms that official texts may be
  republished.** Then publish the official Nepali texts and official translations (Git LFS or
  release assets) and keep third-party translations private.
- **A source changes or disappears.** `fetch` reports a hash mismatch or a dead URL. The register
  then gets a new dated entry, and the old one is kept for history.
