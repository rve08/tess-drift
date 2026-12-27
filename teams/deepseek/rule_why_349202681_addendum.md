# Addendum to rule_why_349202681 (2026-12-26 11:30 UTC)

1. Available TESS data: MAST/deepseek2 and my own MAST product list agree there is
   **no TESS-SPOC/SPOC 120-s light curve** for this TIC.  The only TESS photometry is
   QLP sectors 7, 34, 61 and 88 (1800, 600, 200, 200 s), with QLP SAP_FLUX as the
   primary series; KSPSAP_FLUX (S7/S34) and DET_FLUX (S61/S88) are independent
   apertures used as the pre-registered SAP cross-check.  I copied the four QLP FITS
   into my cache; see `cache/why_349202681/tess`.  TGLC/GSFC/T16 exist for S7 only
   and were not primary.  Times use the qlp_time CADENCENO repair for all four
   sectors (it changes them by 2-4 s here) and QUALITY=0.
2. The linear limb-darkening coefficient was fixed to u=0.5 for the primary fit
   after this check, before inspecting the fitted parameters.  u=0.3 and u=0.7
   were then run as systematics (they change omega_dot by -7%/+13% and leave
   i_dot within 0.61-0.72 deg/yr).
3. The orbit/folding period was left free because apsidal motion changes the
   observed primary-to-primary interval.  The fitted mean-motion P is 9.041688 d,
   while Gaia's SB1 period is 9.04029 d; a forced Gaia-P fit is much worse
   (chi2 31005 vs 24389) and did not converge to a sensible limiting solution.
   This period difference (2.4 sigma against the Gaia error, but Gaia did not fit
   precession) is recorded in the report rather than hidden.
4. The Gaia outer orbit is a photocenter orbit; the N-body run used its elements
   as the inner-COM-to-third relative orbit, with a 180 deg/flip test saved as
   `nbody_fit_flip.json` if completed.  Only the free inner node and the Gaia
   outer parameters within their stated errors were adjusted in the N-body fit.
5. The zero-point/normalisation of each equivalent width is the same as the rule;
   free-shape and fixed-p=4 QLP fits are both saved because the p=4 width is the
   stable quoted FWHM, while p free is a systematic.  No points were invented.
