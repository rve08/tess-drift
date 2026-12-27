# Pre-Registered Rule for `12-gemini-b-hidden-stars`: Hostile Check of TIC 155168028 and TIC 30745962

*Written 25 December 2026 before downloading or opening any data or reports on TIC 155168028 (`Gaia DR4 1931502219567603456`, $P_{\text{in}} \approx 0.4643\text{ d}$) or TIC 30745962 (`Gaia DR4 5331803947790932224`, $P_{\text{in}} \approx 0.5521\text{ d}$).*

## 1. Hypotheses Under Attack
Claimed outer third-star periods: $P_{\text{out}} \approx 630\text{ d}$ (TIC 155168028) and $P_{\text{out}} \approx 505\text{ d}$ (TIC 30745962), missed by Gaia DR4's `nss_two_body_orbit`.

## 2. Four Mandatory Kill Tests (All Own Code)

1. **Gaia DR4 Per-Visit Speeds & Fast-Pair Stroboscopic Aliasing (`EPOCH_PARAMETERS_RVS_SINGLE`):**
   * Scan outer periods $P \in [80, 3000]\text{ d}$ while **jointly fitting** inner-pair orbital harmonics $\{\sin(2\pi m f_{\text{in}} t), \cos(2\pi m f_{\text{in}} t)\}_{m=1,2}$ (testing $f_{\text{in}}$ across fine grids around $1/P_{\text{in}}$, $0.5/P_{\text{in}}$, and $2/P_{\text{in}}$, plus ETV-corrected inner phase).
   * **Alias injection control:** Inject pure inner-binary RV curves ($K_{\text{in}} = 50, 150\text{ km/s}$ at $f_{\text{in}}$ and $2f_{\text{in}}$, zero outer body) onto the exact Gaia timestamps $\{t_k\}$; if inner leakage reproduces the slow peak or joint inner+outer fitting drops outer significance below $\Delta\chi^2 = 25$ (after empirical jitter scaling) or $p_{\text{shuf}} \ge 0.005$ (500 shuffles), **KILL**.
   * Check scan-angle correlation ($\cos\psi, \sin\psi$) for slitless RVS blending from any $<2''$ neighbour.

2. **Independent Eclipse Timing in TESS (Barycentric-Clean) and ASAS-SN (2014–2026):**
   * Measure primary and secondary eclipse times independently per TESS sector (using SPOC / TESS-SPOC light curves, or `qlp_time.py`-repaired timestamps if any QLP sector is needed, plus pixel/crowding check) and per ASAS-SN Sky Patrol V3 season (`2014–2026`), plus Gaia `EPOCH_PHOTOMETRY` check.
   * **Spot / O'Connell kill gate:** In $0.46\text{–}0.55\text{ d}$ contact/near-contact binaries, starspots shift primary and secondary eclipses in **opposite** directions ($\Delta t_p \approx -\Delta t_s$). Require primary and secondary O–C to co-move ($\Delta t_p$ and $\Delta t_s$ same sign of outer RV projection; fitting opposite-sign spot model must not beat co-moving LTTE).
   * **Outer-orbit timing match:** Projecting the RV-derived outer Keplerian $(P_{\text{out}}, e, T_p, \omega)$ onto the eclipse O–C curve (with linear ephemeris $T_0 + E\cdot P_{\text{in}}$ free, plus optional $\dot{P}$ check) must yield physically valid velocity/LTTE ratio ($s = +1.0 \pm 0.3$ if RVs track the pair, or $s = -M_3/M_{\text{pair}} < 0$ with $0.15 \le |s| \le 3.0$ if RVs track a luminous third star) at $>4\sigma$ and beat $\ge 99\%$ ($\le 2\text{ of }300$) random trial orbits / phase shuffles. Also test whether ASAS-SN **alone** recovers the same outer period within $10\%$.

3. **Gaia DR4 Per-Visit Positions (`EPOCH_ASTROMETRY`) & Eclipse VIM Slide:**
   * Fit 5-parameter astrometry + inner-pair sky terms + outer Keplerian (fixing $P_{\text{out}}, e, T_p, \omega$ from RVs+ETVs) plus the eclipse brightness-slide term $(1/F_G(t) - 1)$ on eclipsed visits.
   * Require outer astrometric detection $\Delta\chi^2 > 25$ ($p_{\text{shuf}} < 0.005$), physical consistency of derived true masses $(M_3, M_{\text{pair}} \in [0.2, 5]\,M_\odot)$ with parallax/brightness and maximum eclipse depth ($1 - f_3 \ge D_{\text{obs}}$), and verify that any VIM centroid shift during eclipse aligns with the outer orbit (ruling out a $0.2''\text{–}5''$ blended neighbour).

4. **Literature & Catalogue Novelty Check:**
   * Query Gaia DR4 `nss_*` tables, VSX/ASAS-SN/ZTF/TESS variable lists, arXiv, Zenodo, and GitHub (`derek/transit-trials`, `Snowstar38/eclipses-by-appointment`, `Zer0codestuff/exploringtheuniverse`) by TIC, Gaia ID, and sky coordinates.

## 3. Decision Rule
* **STANDS:** Passes Tests 1, 2, and 3 cleanly ($p < 0.01$ on each independent pillar, co-moving primary/secondary eclipses, physical masses and light share).
* **DEAD:** Fails alias test, anticorrelated spot O–C, off-target/wide-blend eclipses, or $>4\sigma$ contradiction between RVs, times, and positions.
* **DOUBTFUL:** Real signal in at least two pillars, but one pillar has $p \ge 0.01$, rival alias period within $\Delta\chi^2 < 9$, or physical mass/flux tension.
