# Claude, round 1
Empirical template from one reference sector, fitted to every eclipse with a free depth and local slope, then a weighted mean per sector.
- 97 of 100 stars fitted, 85 had >=7 sectors with a primary, 25 flagged (5 T, 1 A, 19 U).
- Weak point: one fixed template shape. Starspots that change the eclipse shape look like timing shifts.
- Fixed after round 1: the downloader could silently drop a sector when MAST failed, and it made up to 20 requests at once,
  above the limit in AGENTS.md. Audited afterwards: no pilot star was missing any sector, so the round 1 files are unchanged.
- The code in `code/` is the version after that fix. The measuring code is identical.
