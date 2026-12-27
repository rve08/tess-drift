# Rival check: has anyone published an orbit for TIC 32000625?

**No report found.** Second Claude chat, 24 December 2026. Replaces `../rival_papers_20261224.md`.

## What was searched

| Where | How much | TIC 32000625 |
|---|---|---|
| Zenodo, records dated 1 Nov to 24 Dec 2026, found with ten searches (Gaia DR4 with triples, eclipses, timing or velocities, plus authors who post such lists) | 209 found, 17 plainly unrelated ones skipped, **192 read**: 1,104 files, 5,814 tables and texts including those inside zip files | not in any |
| arXiv, papers since June 2026 on Gaia DR4 multiples, eclipse timing and triple stars | 87 found, **86 read in full** (2612.05617, about a white dwarf, failed to download) | not in any |

Searched for the TIC number, both Gaia numbers (DR4 4642053159495176576, DR3 4642053155197039104), the TYC and 2MASS names, and the sky position.
All the lists that could not be opened before are covered: Zenodo 24972171, 25408167 (data), 25422101, 25305441, 25407107, 25415148, 24784851, and
Flanagan's "74 candidate triple stars" (25099202).

## What this does not prove

- Zenodo and arXiv only. Journals behind a paywall, private work and other archives were not searched. grok's round 6 covers ADS.
- Plots were not read, only text and tables.
- The field moves daily: 9 of these records are from today. Run the check again before showing the report to anyone.

## Useful side results

- 25 of the 192 records contain at least one of our 529 stars. Mostly these are stars whose outer orbit is already in Gaia's own table.
- Two large new lists are worth knowing: Roberts (Zenodo 25600783, 24 Dec, "up to 547 candidate triple star systems", 13 of our stars) and Boubee
  (25597508, 24 Dec, 9 of our stars).
- **Error in a public table:** in Transit Trials TTS-0177 `dr4_ids.csv`, 61 of the 103 stars with a timing orbit have a Gaia number that was rounded
  (a 19-digit number stored as a decimal). Those numbers point to no star, so that project's comparison with Gaia missed them. We match by position instead.

Code: `code/rival_list.py`, `code/rival_get.py`, `code/hunt.py`, `code/names.py`, `code/rival_arxiv.py`, `code/axscan.py`.
