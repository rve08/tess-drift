# Rule for job 74-grok-a-references

Written 2026-12-26, before opening any paper, ADS page, arXiv page, Zenodo record, or journal page for this job, and before comparing citations in `teams/claude/paper/tess_drift.tex` with those pages.

## What is checked
Every `\bibitem` in `teams/claude/paper/tess_drift.tex`, and every in-text citation of those items. A reference is checked against an opened page: ADS, arXiv, Zenodo, or the journal. Authors with initials, year, journal, volume and page (or article number) are compared with that page.

## Labels for bibliographic data
- OK: the opened page matches authors with initials, year, journal, volume and page (or article number), allowing ordinary LaTeX spelling of accents.
- WRONG: at least one of those fields disagrees with the opened page.
- INCOMPLETE: a required field is missing or too vague (for example no first name, no initials, no volume), even if the rest matches.
- NOT OPENED: no ADS, arXiv, Zenodo or journal page could be opened. The entry is not filled in from memory.

Each WRONG or INCOMPLETE entry gets a corrected line taken from the opened page.

## Labels for in-text claims
For each citation in the text, the cited paper is opened and the claim is labelled:
- SUPPORTS: the paper says what the text cites it for. A quote of under 15 words is given as proof.
- DOES NOT SUPPORT: the paper does not say that, or says something else.
- PARTIAL: the paper supports only part of the claim.
- NOT OPENED: the paper could not be opened, so the claim is not judged.

A search snippet or another agent's report is not a quote. If the full text cannot be opened, the claim is NOT OPENED, even if the bibliographic data were checked on an abstract page.

## Missing papers
After the listed references are checked, searches are made for important papers on: triply eclipsing triples, wrong periods in Gaia catalogues, tertiary pulsators, and disc-eclipsing binaries. A paper is listed as missing only if an opened page shows it is relevant and it is not already in the bibliography. Failed searches are listed.

## What is not done
The paper is not edited. No number in the paper is invented. Failed downloads are listed, not filled in. The BV CMi clock correction from the job text is noted, not re-litigated: 00:09 TDB is 01:08 in Belgium, minus 8 minutes of light travel gives 01:00.
