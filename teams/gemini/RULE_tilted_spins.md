# Pre-Registered Rule for `8-tilted-spins`: Rossiter–McLaughlin Spin–Orbit Obliquities in Gaia DR4 Per-Visit Speeds

*Written 25 December 2026 before opening `teams/claude/shared/eclipse_speeds.csv` or `README_eclipse_speeds.md`.*

## 1. Physical Coordinate Convention and Basis Decomposition

Consider an eclipse of half-duration $\tau_{1/2} = T_{14}/2 > 0$ centered at $t_{\text{mid}}$, where the RVS-dominant star (star 1) is **occulted** (passing behind its companion, i.e., star 1's orbital radial velocity transitions from receding $+K_1$ before eclipse to approaching $-K_1$ after eclipse, $\frac{dv_{1,\text{orb}}}{dt}\big|_{t_{\text{mid}}} < 0$).

Define the dimensionless eclipse chord coordinate:
$$u = \frac{t - t_{\text{mid}}}{\tau_{1/2}} \in (-1, +1)$$
so $u \in (-1, 0)$ is **ingress** (before mid-eclipse) and $u \in (0, +1)$ is **egress** (after mid-eclipse). Let $\Delta v$ (km/s, positive = away from us) be the residual Gaia DR4 per-visit radial velocity after subtracting star 1's orbital motion, with quoted error $\sigma_v$.

For fractional eclipse depth $D \in (0, 1)$, approximate the normalized limb-darkened eclipse profile by $f(u) = D\,(1 - u^2)_+$ (or exact measured Gaia transit dimming where available) and define the flux-loss weight $w_{\text{dip}}(u) = \frac{\min(f(u), 0.85)}{1 - \min(f(u), 0.85)}$ (capped at $0.85$ to prevent singular leverage at totality $u \approx 0$ where star 1 vanishes!). The Ohta–Taruya–Suto / Hirano Rossiter–McLaughlin anomaly decomposes linearly into two orthogonal basis functions on $u \in (-1, +1)$:

1. **Antisymmetric (prograde vs retrograde) basis:**
   $$\psi_{\text{odd}}(u) = -u \, (1 - u^2)_+ \quad\text{(or }-u\,w_{\text{dip}}(u)/D\text{)}$$
   Notice $\psi_{\text{odd}}(u) > 0$ on ingress ($u < 0$) and $\psi_{\text{odd}}(u) < 0$ on egress ($u > 0$), vanishing at $u \in \{-1, 0, +1\}$.
   * **$A_{\text{odd}} > 0$ ($\Delta v > 0$ first, then $\Delta v < 0$):** **Normal / prograde spin** ($|\lambda| < 90^\circ$, $\cos\lambda > 0$).
   * **$A_{\text{odd}} < 0$ ($\Delta v < 0$ first, then $\Delta v > 0$):** **Backwards / retrograde spin** ($|\lambda| > 90^\circ$, $\cos\lambda < 0$).

2. **Symmetric (sideways / polar) basis:**
   $$\psi_{\text{even}}(u) = (1 - u^2)_+ - c_0$$
   (mean-subtracted or fitted alongside an out-of-eclipse / star zero-point check so systemic RV offset $\delta\gamma$ is not confused with a polar shift!).
   * **$A_{\text{odd}} \approx 0$ and $|A_{\text{even}}| > 0$ (for non-central impact parameter $b > 0$):** **Sideways / polar spin** ($\lambda \approx \pm 90^\circ$, where $-A_{\text{even}} \propto v\sin i_\star \, b \sin\lambda$).

*(If an entry in `eclipse_speeds.csv` instead corresponds to a secondary eclipse where the RVS-dominant star is in front — $\frac{dv_{1,\text{orb}}}{dt} > 0$ — it is analyzed separately as a secondary-occultation control group, never pooled blindly with primary occultations.)*

---

## 2. Step 3 — Crowd (Population) Test: "First Away, Then Towards?"

Restrict to primary occultations ($|u| < 0.98$, excluding exact mid-totality $|u| < 0.05$ if $D > 0.75$, and requiring clean orbital RV fit).
1. **Non-parametric sign & ingress-minus-egress test:** Compare the inverse-variance-weighted (with a $1.5\text{ km/s}$ error floor plus empirical scatter) and median residual speed on ingress ($-0.95 < u < -0.10$) versus egress ($+0.10 < u < +0.95$), both across all visits and using **one star-level antisymmetric slope $\hat{A}_{\text{odd},i}$ per star** so no single star with 15 visits dominates the crowd.
2. **Pass criterion for the crowd:**
   * Weighted mean $\bar{A}_{\text{odd}} > 0$ at $> 5\sigma$, **and**
   * Star-level median $\text{median}_i(\hat{A}_{\text{odd},i}) > 0$ with Wilcoxon / sign-test $p < 10^{-4}$, **and**
   * Exceeds **all 10,000** random sign-flip / ingress-egress-shuffled realizations ($p < 10^{-4}$), **and** scales positively with rotational broadening `vbroad` (faster spinners produce larger RM swings).

---

## 3. Step 4 — Individual Retrograde ("Backwards") and Polar ("Sideways") Candidates

### 3.1 Pre-Screening Eligibility (Enough Visits to Be Sure)
To prevent single-outlier glitches across thousands of stars:
* **Backwards (retrograde) screen:** $\ge 4$ valid in-eclipse visits spanning **both** ingress ($N_{\text{ing}} \ge 2$ with $-0.95 < u < -0.08$) and egress ($N_{\text{egr}} \ge 2$ with $+0.08 < u < +0.95$), with fitted $\hat{A}_{\text{odd}} < 0$, $\Delta\chi^2(\text{retrograde vs } A_{\text{odd}} \ge 0) > 16$ ($>4\sigma$ after empirical error scaling), **and** leave-one-visit-out (jackknife) keeping $\Delta\chi^2 > 9$ ($>3\sigma$) on every drop!
* **Sideways (polar) screen:** $\ge 5$ valid in-eclipse visits (at least 2 on ingress and 2 on egress) plus well-determined out-of-eclipse systemic velocity $\gamma$, where $|\hat{A}_{\text{even}}| / \sigma_{\text{even}} > 4.5$, $|\hat{A}_{\text{odd}}| < 0.5\,|\hat{A}_{\text{even}}|$, jackknife $> 3.2\sigma$ on every drop, **and** eclipse depth/shape rules out central total eclipse ($b = 0$, where polar RM vanishes identically).

### 3.2 Mandatory Five-Impostor Vetting Gates (Every Candidate Tried to Be Killed)
Before any screened star is called a candidate, it must survive five physical kill tests:
1. **Wrong eclipse date / ETV / wrong period gate:** Check Gaia's *simultaneous* photometric brightness (`g_mag` / `g_flux` on the exact same `transit_id` or Gaia epoch photometry) and TESS light curves. If the star did not actually dim during the in-eclipse RVS visits, or if an ETV / period offset shifted mid-eclipse by $> 0.25\,\tau_{1/2}$, **KILL** (re-time and re-evaluate).
2. **Unmodeled eccentricity ($e\sin\omega < 0$) / orbital-$K$ slope gate:** An eccentric orbit at apastron fitted as circular leaves a positive linear RV residual across conjunction ($-$ on ingress, $+$ on egress — a fake retrograde RM!). **Test:** Re-fit the star's full Gaia DR4 `EPOCH_PARAMETERS_RVS_SINGLE` series with an eccentric Keplerian (fixing $e\cos\omega$ and $e\sin\omega$ from secondary eclipse phase/duration where available) **and** check the immediate out-of-eclipse shoulders ($1.1 < |u| < 3.0$). If the retrograde slope continues outside $|u| = 1$ or disappears under an eccentric orbit fit, **KILL**.
3. **SB2 secondary-star line-blending gate (the #1 astrophysical retrograde mimic!):** Near conjunction, an unresolved secondary star moving opposite to star 1 pulls Gaia's single-star CCF toward $\gamma$ ($-$ on ingress, $+$ on egress — identical in sign to retrograde RM!). **Test:** Check secondary-to-primary depth ratio $D_s/D_p$, Gaia `assumed_sb2` / `EPOCH_PARAMETERS_RVS_DOUBLE`, and compute the maximum two-Gaussian CCF blending pull from $(K_1 + K_2)\sin(\pi T_{14}/P)$ and the RVS flux ratio $L_{2,\text{RVS}}/L_{1,\text{RVS}}$; for top survivors, inspect raw `EPOCH_SPECTRUM_RVS` Ca II line profiles directly. If SB2 line blending accounts for $\ge 50\%$ of the retrograde amplitude, downgrade to **DEAD (SB2 blend)** or **DOUBTFUL**.
4. **Third-star (SB3) stationary-line gate (the #1 polar/sideways mimic!) & neighbour scan-angle gate:** During primary eclipse of AB, a luminous third star C at velocity $v_C \ne \gamma_{AB}$ gains light share $f_C/F(u)$, pulling the blended RV symmetrically toward $v_C$ at mid-eclipse (faking a sideways/polar RM bump!). **Test:** Check third-light dilution, Gaia `ruwe` / neighbours within $2''$ (scan-angle $145\text{ km/s/arcsec}$ shift), outer systemic RV drift $\gamma(t)$ across 2014–2020 (an orbiting tertiary changes $v_C - \gamma_{AB}$ over years, whereas true polar RM stays constant!), and raw `EPOCH_SPECTRUM_RVS` spectra.
5. **Fast-spinner / contact-binary template-bias gate:** Flag overcontact/ellipsoidal W UMa binaries ($P < 0.6\text{ d}$ or `morph > 0.6`) where Roche tidal distortion + gravity darkening + Paschen/Ca II blending distort single-star RVS templates continuously around the orbit; require detached eclipse morphology (`morph <= 0.5` or flat out-of-eclipse shoulders) for any clean spin-tilt claim.

---

## 4. Self-Calibration Controls and Honest Odds

1. **Shuffled-phase / sign-permutation control (5,000 trials):** Randomly permute $u_j$ signs (ingress $\leftrightarrow$ egress) within each star — and separately draw random out-of-eclipse windows of equal width — across the entire sample to measure the exact empirical false-alarm count $N_{\text{FA}}(\Delta\chi^2)$ under real non-Gaussian Gaia RV tails.
2. **Planted tilted-star recovery test:** Take real stars' actual sampling $(u_j, \sigma_{v,j})$ and `vbroad`, wipe or invert their signal, and plant synthetic Ohta–Taruya–Suto RM curves at $\lambda \in \{0^\circ, +90^\circ, -90^\circ, 180^\circ\}$ across realistic $b \in [0, 0.85]$ to report exact completeness as a function of $N_{\text{visits}}$ and `vbroad`.
3. **Honest posterior odds per candidate:** Combine the empirical permutation tail probability $p_{\text{emp}}$ (not naive Gaussian $\chi^2$!), Benjamini–Hochberg $q$-value across all tested stars, an explicit conservative astrophysical prior ($\pi_{\text{retro}} = 0.02$, $\pi_{\text{polar}} = 0.05$ for detached binaries), and quantitative survival penalties for any residual SB2/SB3/eccentricity ambiguity. Report each survivor's odds plainly (`STRONG`, `MODERATE / UNDECIDED`, or `KILLED` with exact reason).
