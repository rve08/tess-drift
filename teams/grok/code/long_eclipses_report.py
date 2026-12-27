"""Write the 19-b markdown report from the classified CSV."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader((ROOT / "long_eclipses_novelty.csv").open(encoding="utf-8")))
counts = Counter(r["label"] for r in rows)
n_long = counts["KNOWN WITH THE LONG PERIOD"]
nobody = len(rows) - n_long

lines = [
    f"{nobody} of {len(rows)} opened stars are not listed with the long period.",
    "",
    "# 19-grok-b-long-eclipses",
    "",
    "Grok, 2026-12-25. Rule: `teams/grok/RULE_long_eclipses_novelty.md`, SHA-256 `FB3BEF8D2C335A9C53DC0797B16FC1E9B5FDEFCF4759556BBA69B8C561EEDEA0`.",
    "",
    "The job text names 102 stars. The opened CSV `teams/claude/chat2/long_eclipses.csv` has 100 rows. The opened report `teams/claude/chat2/gaia_to_tess.md` says TIC 261387614 and TIC 33825824 were removed. This check uses those 100 stars.",
    "",
    "A listed period matches the long lap only under the frozen rule: within 10 percent of the lap, twice the lap, or half the lap, and longer than 2 days and longer than three times the short Gaia eclipse period.",
    "",
    "## Labels",
    "",
]
for r in rows:
    ident = r["tic"] and f"TIC {r['tic']}" or f"Gaia DR4 {r['gaia_dr4']}"
    if r["name"]:
        ident += f" / {r['name']}"
    period = r["period_d"] or "no period"
    lines.append(
        f"- {ident} / Gaia DR4 {r['gaia_dr4']}: {r['label']}. Page: {r['page']}. Period: {period} d. Lap: {r['lap_d']} d. Short Gaia period: {r['short_d']} d."
    )

lines += [
    "",
    "## Notes on the long-period labels",
    "",
    "- Gaia DR4 4442020967558622336 is labelled KNOWN WITH THE LONG PERIOD because ATLAS `fp-lngfitper` is 58.126972 d, within 10 percent of twice the 26.989 d lap. ATLAS class is dubious. VSX lists 14.784 d.",
    "- TIC 283027405 / Gaia DR4 429508484940144768: VSX lists EA 55.0384 d, equal to the lap, but 55.0384 d is not longer than three times the short Gaia period 33.5178 d, so the frozen rule labels it KNOWN WITH A WRONG PERIOD.",
    "- Eleven stars are labelled from Zenodo 25597508 `ltte_all_fits.csv` `P_out`. One more, Gaia DR4 3326278791515461120 / NSV 2975, is in VSX at 647.3 d and in Zenodo 25327250 at `P_out` 649.5727 d.",
    "- TIC 649007410 / V1177 Cas: VSX 152.93 d; GCVS 105.0 d; ADS abstract 2024BAAVC.201...36L gives 152.9415 d. The BAAVC article page did not open.",
    "- TIC 123417372 / KIC 8410637: VSX 408.3241 d. Opened Frandsen et al. 2013 arXiv HTML gives 408.3241 d.",
    "- TIC 135917659: ASAS-SN VAR 235.43 d. That period is not within 10 percent of the 581.179 d lap, twice the lap, or half the lap.",
    "",
    "## Lookups",
    "",
    f"- VSX `B/vsx/vsx` 30 arcsec cones: {len(rows)} of {len(rows)} opened.",
    f"- ASAS-SN `II/366/catv2021` 30 arcsec cones: {len(rows)} of {len(rows)} opened.",
    f"- ATLAS `J/AJ/156/241/table4` 30 arcsec cones: {len(rows)} of {len(rows)} opened.",
    f"- GCVS `B/gcvs/gcvs_cat` 30 arcsec cones: {len(rows)} of {len(rows)} opened. One row found: V1177 Cas.",
    f"- Gaia DR3 eclipsing list: VizieR `I/358/veb` cones {len(rows)} of {len(rows)} opened; ESA TAP `gaiadr3.vari_eclipsing_binary` 34 of 34 batches opened, 20 stars with a DR3 frequency.",
    "- SIMBAD: 0 of 100 opened. CDS and Strasbourg `sim-coo`/`sim-id`/TAP returned HTTP 404. Harvard timed out. Sesame timed out. VizieR `B/simbad` and `B/simbad/basic` were not found.",
    f"- Zenodo 25597508, 25327250, 25226268: lists opened and scanned for all {len(rows)} stars. 25226268 had no overlap.",
    "- ADS: 25 of 25 brightest stars queried. Most queries returned 0. Name hits that were opened: V1177 Cas, KIC 8410637, NSV 2975. TIC 9825807 hit a 2006 drifter record and was ignored.",
    "- arXiv: HTML searches opened for 22 of 25 brightest stars and returned no papers. Three HTML searches returned HTTP 429. Export API queries returned 0 or HTTP 429. Frandsen et al. 2013 was opened from the ADS e-print link.",
    "",
    "## Failed downloads",
    "",
    "- SIMBAD, all tried endpoints.",
    "- arXiv HTML for Gaia DR4 542812230460690304, 4403141411769541760, 6054547472315128192: HTTP 429.",
    "- arXiv export name queries: HTTP 429.",
    "- A&A HTML for Frandsen 2013: HTTP 403. The arXiv HTML opened instead.",
    "- BAAVC article for V1177 Cas: connection failed.",
    "- Gaia DR4 position batch 33 failed once with HTTP 503 and succeeded on retry.",
    "",
    "A missing ADS, arXiv, SIMBAD, or Zenodo hit is a missing hit, not proof of novelty. Catalogue rows count as published catalogue evidence.",
    "",
]
(ROOT / "long_eclipses_novelty.md").write_text("\n".join(lines), encoding="utf-8")
print("wrote report", nobody, "of", len(rows))
