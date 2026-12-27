# Pre-Registered Rule for `12-gemini-c-four-laps`: Independent Timing & Luck Audit of Four 2+2 Quadruples

*Written 25 December 2026 before reading the target rows of `more_laps.csv`, downloading light curves, or opening `teams/claude/chat3/more_laps_test.md`.*

## 1. Targets and Data Hygiene
Targets: `TIC 470026602`, `TIC 306768262`, `TIC 11479549`, and `TIC 195335089`.
* **Clock-clean TESS photometry:** Prefer `SPOC` (2-min) and `TESS-SPOC` (FFI) light curves wherever available; for any sector available only as `QLP`, repair every timestamp from `CADENCENO` using `qlp_clock.csv` + Earth's barycentric Rømer vector (eliminating the up-to-600 s QLP clock errors in S14, S15, S80, S85, S100–104).
* **Iterative 2-pair disentangling (own code):** In every TESS sector, iteratively fit and subtract Pair B's phase-shifted Fourier/binned template before measuring Pair A's sector delay (and vice versa, 4 outer iterations, masking double-eclipse collisions if residual scatter spikes), measuring both full-curve sector shifts and separate primary/secondary shifts (`p` and `s`) with half-sector + Fisher errors (5 s floor). Supplement with ASAS-SN Sky Patrol V3 seasonal timings if TESS has $<5$ sectors.

## 2. Orbit Model and Opposite-Motion Test (Consistent with `RULE_quad_laps.md`, Tightened Against Post-Hoc Tweaks)

For Gaia DR4's outer orbit $(P_{\text{out}} \pm \sigma_P, e, T_p \pm \sigma_{Tp}, \omega)$:
1. **Light-travel shape:** $G(t) = \frac{1 - e^2}{1 + e\cos\nu(t)}\sin(\nu(t) + \omega) + e\sin\omega$ (identical up to sign/zero-point to $(\cos E - e)\sin\omega + \sqrt{1-e^2}\sin E\cos\omega$).
2. **Coplanar dynamical perturbation shape:** Include $M(t) = \nu(t) - \ell(t) + e\sin\nu(t)$ with $d_k \ge 0$ **only** when $\frac{P_k^2}{2\pi P_{\text{out}}} \ge 30\text{ s}$; otherwise $d_k \equiv 0$.
3. **Joint two-pair fit:** Fit linear ephemerides $(c_{0,A} + c_{1,A} t, \; c_{0,B} + c_{1,B} t)$ plus outer amplitudes $(s_A, s_B)$, allowing $(P_{\text{out}}, T_p)$ to vary **only within $\pm 2\sigma_{\text{Gaia}}$** (with a Gaussian penalty $(\Delta P/\sigma_P)^2 + (\Delta T_p/\sigma_{Tp})^2$ so loose Gaia errors cannot mimic a free search!).
   * **Opposite-sign requirement:** In a genuine bound 2+2 quadruple, the two pairs sit on opposite sides of the barycentre, so **$s_A \cdot s_B < 0$ strictly** ($s_A$ and $s_B$ opposite in sign, with mass ratio $M_B / M_A = |s_A / s_B|$). Also report the model-free correlation $r_{AB}$ between linearly detrended $\Delta t_A(t)$ and $\Delta t_B(t)$ without using Gaia!

## 3. Invented-Orbit Control and Family-Wise "How Many Pass by Luck?" Audit

1. **500 Invented Orbits (Matched Fairly!):** Generate 500 synthetic Gaia-like catalog orbits with $\ln P_{\text{fake}} \sim \mathcal{U}(\ln 100\text{ d}, \ln 1500\text{ d})$, $e_{\text{fake}} \sim \mathcal{U}(0, 0.7)$, $\omega_{\text{fake}} \sim \mathcal{U}(0, 2\pi)$, $T_{p,\text{fake}} \sim \mathcal{U}(0, P_{\text{fake}})$, giving each fake orbit **the exact same fractional parameter freedom** ($\pm 2\sigma_P / P_{\text{out}}, \pm 2\sigma_{Tp} / P_{\text{out}}$) and **applying the exact same opposite-sign constraint ($s_A \cdot s_B < 0$)** as the real orbit!
   * *(Crucial fairness check:* If the real fit restricts $s_A \cdot s_B < 0$ or allows $\pm 2\sigma$ wiggles on $(P, T_p)$, the 500 invented orbits MUST get the exact same $\pm 2\sigma$ wiggle and opposite-sign evaluation; otherwise the false-alarm rate is underestimated!)*
2. **Per-Star Verdict:**
   * **PASS:** Joint $\Delta\chi^2(\text{Gaia opposite-sign orbit vs steady clocks}) > 25$ ($>5\sigma$, after empirical error scaling if post-fit $\chi^2_\nu > 1$), **both** $s_A$ and $s_B$ have opposite signs (at least one $>5\sigma$ and the second $>2\sigma$ in the opposite direction, or clearly measurable opposite correlation), **and** fewer than 5% ($\le 24\text{ of }500$) of fairly matched invented opposite-sign orbits achieve $\Delta\chi^2 \ge \Delta\chi^2_{\text{obs}}$ ($p_{\text{inv}} < 0.05$; flag $0.01 \le p_{\text{inv}} < 0.05$ explicitly as a marginal pass vulnerable to multiple-testing across a 12-star sample!).
   * **FAIL:** Timing precision is sufficient to detect a $M_A \approx M_B \approx 2\,M_\odot$ orbit at Gaia's $P_{\text{out}}, i_{\text{out}}$ at $>5\sigma$, yet $s_A, s_B$ contradict Gaia's phase/sign ($>4\sigma$ mismatch or same-sign shift from a shared clock/blend artifact).
   * **UNDECIDED:** Too few TESS epochs ($\le 3$ seasons have zero degrees of freedom after fitting 2 linear + 1 amplitude parameter per pair!) or $p_{\text{inv}} \ge 0.05$ without contradicting Gaia.
3. **Portfolio Luck Calculation:** Sum the exact per-star false-pass probabilities across the tested sample (both the 4 stars here and the 12 testable stars of `more_laps`) and compute binomial/Poisson probabilities of seeing $k$ passes by chance.
