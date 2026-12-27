# 46-ds3-a-kill-dark-weight: own verdict before opening teams/deepseek

STANDS

2026-12-26 02:01 UTC.  I have not opened any file in `teams/deepseek/`.
My rule is `rule_kill_dark_weight.md` (SHA-256
`B7E2BE8AA61B58C33C6A812C542CF8EE87FA4528F862415952B8C43770EE364E`).

* The 84 usable Gaia epoch-astrometry transits (105 photometry visits) give
  null chi2 82.79 for 79 dof.  Adding four Thiele-Innes terms at the Gaia
  VIMO period 1177.513 d, e=0.1522, t_peri=584.741 BTJD lowers chi2 to
  0.170.  I independently fitted P,e,t_peri by local least squares and got
  1178.99 d, e=0.162, t_peri=539.6 BTJD (chi2 0.023 when brightness
  weighting is free).  This is the same outer orbit.
* The apparent transverse TI amplitude is 4.246 sqrt(1+cos^2 i) form:
  sqrt(sum TI^2)=4.246 mas.  With Gaia's inclination 50.788 deg, the
  deprojected variable-component semi-major axis is 4.249 mas (brightness
  weighted fit; 3.589 mas for the diluted constant-light photocenter).
  Gaia NSS reports 4.298 +/-0.058 mas.  My free fit gives 4.155 mas.
* Using my 84-transit mean brightnesses, weighting by `Fcms/F -1` improves
  the fixed-orbit chi2 only from 0.170 to 0.051: the brightness factor is
  not independently significant at my conservative transit errors.  The
  best value is Fcms=27,800 e/s (the catalog's .15835*Fg gives ~29,000);
  the 1-sigma interval is unconstrained below and <75,000 e/s above.
  Thus the outer orbit is not the inner-period or brightness-only
  variability: a P_in orbit gives chi2~81.7 and brightness-only VIM~79.5.
* The pair is a G5/K contact binary.  Corrected parallax 3.317 mas gives
  d=301.4 pc, M_G=4.55.  Two independent photometric parameter sets give
  L~1.06--1.27 Lsun and Teff 5444--5735 K; Roche-lobe contact geometry
  gives M_pair~1.6--1.7 Msun (an envelope over plausible q, L, T is
  ~1.4--1.8).  Combining my deprojected a_var and Fcms with Kepler gives
  M3~1.07--1.23 Msun for that pair range and third light 6.0--6.4 per
  cent; the broad 1-sigma light ceiling is ~17 per cent.
* The predicted TESS light-time semi-amplitude from my a_var is 495 s.
  From 12 TESS sectors I measure 480 +/-36 s (chi2 drops from 111,509
  with a quadratic baseline to 895 with the outer orbit), a direct
  independent confirmation.  ASAS-SN g/V also shows a strong timing
  modulation at the same outer period.
* A single normal star of 1.0--1.25 Msun would have L~1--2.5 Lsun, while
  only 0.06--0.17 of the ~1.2 Lsun pair light is available.  It is
  excluded.  An unresolved pair of two 0.5--0.6 Msun red dwarfs can have
  the required mass and L~0.06--0.12 Lsun and remains.  A single white
  dwarf has too little light to supply the ~6--7 per cent measured third
  light (though if that fraction is only an upper limit it is not
  excluded).  A mistake is disfavoured by the raw positions and TESS
  clock.

**STANDS**, with the companion most plausibly an unresolved pair of red
dwarfs rather than one star.
