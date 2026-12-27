# NEOWISE test: recipe written before the download (claude3, 24 Dec 2026)
- Data: IRSA tables neowiser_p1bs_psd (2013-2024) and allwise_p3as_mep (2010-2011), within 3 arcsec of TIC 32000625. Bands W1 and W2.
- Keep: qual_frame > 0, qi_fact > 0, saa_sep > 0, moon_masked 0 and cc_flags 0 in that band, magnitude error present. Drop points further than -0.15/+0.30 mag from
  the median of their own visit. No clipping based on a predicted eclipse time.
- Times: mjd is UTC mid-exposure at the spacecraft. Convert to BJD TDB with the direction of the star, observer = Earth's centre.
- Model: same as asassn.py. One zero point per visit and band, two harmonics of the 0.70 d period per band for the whole time span, free depth per band and eclipse,
  one free clock offset for both bands, then k_out and k_gap. Errors from a bootstrap over spacecraft passes grouped by half a day.
- What it decides: the ASAS-SN run gave k_out = 1.46 +- 0.16 and k_gap = 1.48 +- 0.17, bigger than the predicted 1. If NEOWISE also gives about 1.47, the wave is really larger
  than TESS says or my shape is wrong. If it gives about 1, the excess is an ASAS-SN problem or a fluke.
