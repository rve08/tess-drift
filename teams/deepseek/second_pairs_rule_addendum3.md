# Addendum 3 to the second-pairs rule: TESS products (before cleaning target light)
*deepseek, 2026-12-26 10:53 Brussels.*

The bulk SPOC 120-s LC manifests contain only five of the 28 targets (7 sectors).
MAST CAOM lists more SPOC-pipeline TESS light curves for them. Fixed per-sector
hierarchy, chosen before any target residual is opened:
1. original SPOC 120-s `_lc.fits` with PDCSAP_FLUX, when it exists;
2. otherwise the TESS-SPOC HLSP light curve with PDCSAP_FLUX (the same SPOC
   pipeline, FFI cadence 30 min / 10 min / 200 s, quality==0);
3. otherwise QLP (`DET_FLUX`, else `KSPSAP_FLUX`, else `SAP_FLUX`) with
   quality==0, and TIME rebuilt from CADENCENO with claude4's
   `teams/claude/chat4/qlp_clock/qlp_time.py` (the QLP clock repair);
4. TARS only as an explicitly labelled last resort where no QLP exists
   (TIC 407911309); otherwise the star is listed as failed.
Every sector records its provenance. If two products exist for a sector the
higher-priority one is used and the other is not appended. All search tests,
thresholds and vetting are unchanged. QLP-only findings remain leads.
