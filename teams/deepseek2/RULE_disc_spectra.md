# Rule for 28-ds2-a-disc-spectra (fixed before opening target spectra, colours, IR photometry or age data)

Written 2026-12-25, before querying Gaia DR4 spectra/astrophysical parameters,
IPHAS/VPHAS, LAMOST, Spitzer/AKARI or cluster catalogs for the two targets.
Prior reports already read (as background): `teams/claude/chat2/dark_disc_135917659.md`,
`teams/claude/SPOILER_second_disc_427.md`, `teams/deepseek3/second_disc.md`,
`teams/deepseek/discs_infrared.md`.  Known from those: both are ~2.1 kpc,
A-type (Teff 7600-8300 K) with reddened colours, fade by 30-47% for 27 d
(A, P=583.5 d) or 7 d (B, P=240.45 d), grey in visible and W1/W2, and lie
near the Galactic plane.  Nothing below uses their spectra or age data.

## Question and hypotheses

What are the two stars that fade behind something dark and wide?
TIC 135917659 = Gaia DR4 5404908173836312448 (A; RA 150.6917, Dec -52.3028)
and V339 Cas = Gaia DR4 427087807010098048 (B; RA 9.4907, Dec +60.3732).

- **H_comp (dark disc around a companion).** The visible star is an ordinary
  field star (or the primary of an old binary).  Its photosphere should be
  reddened by line-of-sight dust only; no gas hotter than the photosphere
  shines in H-alpha; no warm inner dust disc; not a member of a young
  cluster.  A cool outer disc can give only far/mid-IR excess, weak or
  absent when edge-on.
- **H_self (young star with its own dusty disc; UXOR-like).** The visible
  star is young.  Expect net H-alpha emission (accretion/outflow), near-IR
  or mid-IR excess from warm dust (usually large at JHK/W1/W2/W3), and/or
  youth indicators or motion consistently with a young cluster/cloud.
- **H_transfer (gas flowing from one star to the other).** Accretion
  stream gas produces strong H-alpha (and usually other emission lines),
  possibly UV/blue excess.  It need not have warm dust, but then the grey,
  sharp-edged, 7-27 d, 30-47% deep fades with repeatable flat-bottom/
  two-dip structure are unexplained unless dust is formed in the stream.
  Strong broad H-alpha + no dust excess + binary line/velocity variability
  would favour this over H_comp.

The four requested observables and the pre-registered tests:

### 1. Glowing hydrogen (H-alpha) and Gaia mean spectra

- Query `gaiadr4.astrophysical_parameters` for all columns whose names
  mention H-alpha, Halpha, `ew`, `ha`, emission/activity, and
  `gaiadr4.gaia_source` RVS fields for both targets.  Read the exact column
  definitions from the Gaia DR4 documentation/table comments before use.
- Get the Gaia DR4 mean blue and red spectra through the official archive
  datalink/data-server, if the DR4 product exists; alternatively use the
  published mean BP/RP continuous coefficients via the official archive.
  Fit/sum the RP flat spectrum around rest-frame H-alpha 6562.8 A (observed
  6562.8*(1+RV/c)) and compare line flux with the local continuum from the
  same spectrum.  Report EW(H-alpha) in A feet at the star's RV.
- Query IPHAS (for B) and VPHAS+ (for A) H-alpha narrow-band photometry via
  VizieR/TAP; compute `r - Halpha` and place the star against field stars
  with the same BP-RP and extinction from the same survey (if available).
  Pre-register: a positive H-alpha detection = **net emission line with
  EW >= 10 A** and S/N >= 3 in Gaia RP or a LAMOST spectrum, **or** IPHAS/
  VPHAS `r-Halpha` at least 0.2 mag below the photospheric locus for the
  same colour (equivalent to clear H-alpha excess).  A negative (absorption)
  H-alpha line is the normal result for A stars and does NOT count as glowing
  hydrogen; report its EW separately.
- Search LAMOST catalogues by position (2 arcsec) for low-resolution
  spectra and report spectra/Teff/RV/quality if present; if the footprint
  does not cover a target, say so.

### 2. SED from blue to far-IR: photosphere plus extinction vs warm dust

- Get photometry: Gaia DR4 G/BP/RP; 2MASS J,H,Ks; AllWISE W1-W4; Spitzer
  IRAC/MIPS (GLIMPSE/MIPSGAL/SSTGCS or any catalogue return) and AKARI
  FPS/IRC; 2MASS/WISE quality flags.  Match within 2 arcsec and report
  neighbours that could contaminate a band.
- Fit the **stellar photosphere plus line-of-sight dust** to the
  stellar-dominated bands (BP through Ks, or at least G/BP/RP/J/H/Ks) with
  a reddened A-star atmosphere/blackbody: free Teff/R/dilution and one
  extinction A_V with a standard law, Teff bounded by the Gaia value
  +- 1000 K (or free).  Also, independently, fit the optical-only and
  optical+JHK variants.  Compute the ratio observed/predicted flux in
  W1,W2,W3,W4 and Spitzer/AKARI bands and the significance from the quoted
  photometric errors plus a 0.05 mag systematic floor.
- Pre-register: **warm-dust excess = at least one of W1/W2 (or IRAC 3.6/
  4.5/5.8/8) is more than 3 sigma and more than 20% in flux above the best
  normal-star+extinction model, or W3/W4 (AKARI 9/18, MIPS 24) is >3 sigma
  and >0.5 mag above it**, with the optical/JHK fit acceptable (chi2/dof < 3
  or residual rms < 0.15 mag).  A pure reddened photosphere is consistent
  with no warm dust.  Report the excess in each band and the putative dust
  temperature/luminosity fraction if a single blackbody extra component fits.
  Also compare `K-W1`, `W1-W2`, `W2-W3` with empirical normal A-star colours
  from reddened field stars (or a model); no strong IR excess is expected
  for H_comp.

### 3. Age: cluster/cloud association

- Query Gaia DR4 for astrometry (parallax, PM, RUWE, radial velocity) and
  known cluster membership (`gaiadr4.cluster_members`/`cluster` if present;
  otherwise Gaia DR3 Cantat-Gaudin and Hunt-Reffert/Bouy-Alves young
  cluster/association catalogs via VizieR/TAP).  Find every cluster/
  association whose sky area could contain the star and compare its
  distance/parallax and mean proper motion with the star's.
- Pre-register: a **young-cluster/cloud association is supported** if a
  catalogued cluster or star-forming association lies within its member
  radius of the star, its parallax agrees within 2 sigma (and distance
  within ~20%), and its proper motion agrees within 2 sigma of the cluster
  mean (or the star is a listed member with membership probability >0.5).
  Separately, check whether the star lies within the spatial footprint and
  distance of a named star-forming cloud/complex (from published distances,
  e.g. Vela/Perseus/Cepheus clouds) and whether its extinction is cloud-like.
- Even without a match, report the star's 3D velocity/motion and whether
  it is consistent with disc field stars; lack of association is not proof
  of old age (runaway young stars exist), but a positive association plus
  emission/IR excess favours H_self.

### 4. Synthesis

Pick, for each star, the best explanation among H_comp, H_self, H_transfer
and "undetermined", from the pre-registered predicates:
- H_self supported if strong net H-alpha emission (criterion above) **and**
  (warm-dust excess **or** positive young-cluster association) - or warm-
  dust excess strong in several bands plus either emission or youth.
- H_transfer supported by strong H-alpha emission without warm-dust excess
  and with evidence of gas kinematics/accretion (e.g. double/peculiar RV,
  UV excess or He lines); but state that it does not by itself explain the
  grey long fades unless dust is invoked.
- H_comp supported if no strong net H-alpha emission, no significant warm
  dust excess in W1/W2, and no youth association, AND the SED is a normal
  reddened star.  Even then call it the best-fitting explanation given the
  already-known grey geometry, not proof.
- If emission and IR/youth tests disagree, say undetermined and state which
  observation would decide (e.g. a spectrum during eclipse, or deep
  near-IR interferometry).

## Bookkeeping

- Every failed query/absent catalog is listed with reason; no numbers are
  invented.
- Code/data in `teams/deepseek2/` and cache in `teams/deepseek2/cache/`.
- Output: `disc_spectra.md` plus tables/csv of the numbers used.
- This rule is hashed and the hash logged in `LOG.md` before the target
  data are opened.
