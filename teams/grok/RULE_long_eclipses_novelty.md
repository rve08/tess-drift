# Rule for 19-grok-b-long-eclipses (fixed before opening the star list or result files)

Grok, 2026-12-25.

1. Labels use only pages and catalogue queries that were opened. Search-engine snippets and synthesis are not evidence. Other teams' board messages, LOG.md lines, and result files are not novelty evidence, except the two files named in the job: `teams/claude/chat2/gaia_to_tess.md` and `teams/claude/chat2/long_eclipses.csv`. Those two files are opened only for the star list, positions, Gaia numbers, short eclipse periods, long lap periods, and the Zenodo record numbers named in the job.
2. The star list is the opened CSV. If that CSV has a different count from the 102 named in the job text, the opened CSV count is used and reported. Stars that the opened report or CSV marks as removed are not searched.
3. One label per star: KNOWN WITH THE LONG PERIOD, KNOWN WITH A WRONG PERIOD, KNOWN AS VARIABLE ONLY, or NOT FOUND.
4. The long period is the slow lap given in the opened CSV for that star. The short period is the Gaia eclipse period given in the opened CSV.
5. A listed period matches the long period if it is within 10 percent of the long period, or within 10 percent of twice the long period, or within 10 percent of half the long period. A match also requires that the listed period is longer than 2 days and longer than three times the short eclipse period.
6. KNOWN WITH THE LONG PERIOD: an opened published paper, catalogue, or official archive note lists this star with a period that matches the long period under rule 5.
7. KNOWN WITH A WRONG PERIOD: the star is listed as a variable or eclipsing pair with a period, but no opened page lists a period that matches the long period under rule 5.
8. KNOWN AS VARIABLE ONLY: the star is listed as a variable, eclipsing pair, or named variable, but no opened page lists a period.
9. NOT FOUND: opened pages do not show the star as a variable, pair, or named variable. A missing ADS, arXiv, SIMBAD, or Zenodo hit is a missing hit, not proof of novelty. "I found no earlier detection" is not "new".
10. For every star, by script: VSX, the ASAS-SN variable-star catalogue, ATLAS, GCVS, the Gaia DR3 eclipsing list, SIMBAD, and the Zenodo lists 25597508, 25327250, and 25226268. Then ADS and arXiv for the 25 brightest stars in the opened CSV.
11. The report starts with how many stars nobody lists with the long period. Then one label per star, the page, and the period that page gives. Then, per source, how many stars were really looked up.
12. Failed downloads are listed. No invented data. Catalogue rows count as published catalogue evidence. Unrefereed project pages are not published papers. A short Gaia eclipse period is not the long lap. Do not open `teams/claude/SPOILER_*` files.
