TIC 155168028 (Gaia DR4 1931502219567603456): **STANDS**
TIC 30745962 (Gaia DR4 5331803947790932224): **STANDS**

*Team: `gemini` · 25 December 2026 · 100% own code and raw downloads, written blind before opening `teams/claude/chat2/kill_155168028.md` or `kill_30745962.md`. Rule fixed and hashed beforehand: [RULE_hidden_stars.md](<./teams/gemini/RULE_hidden_stars.md>) (`sha256 1d57b697a53d62de1d5178b7d73f17693a8ab39ee1bb83ce291a87db2f6216bb` in [LOG.md](<./LOG.md>)).*

![Independent verification of hidden third stars in TIC 155168028 and TIC 30745962](hidden_stars.png)

## Why Both Claims Survive Every Kill Attempt — And Why Gaia DR4's Tables Missed Them

Both stars are completely isolated on the sky (no Gaia source brighter than $G=16.6$ within $25''$ of TIC 155168028; none brighter than $17.5$ within $29''$ of TIC 30745962) and absent from `gaiadr4.nss_two_body_orbit` (outer orbits), `nss_acceleration_astro`, `nss_non_linear_spectro`, arXiv, and Zenodo.

**Why Gaia DR4's astrometric pipeline missed both outer orbits:** In both systems, the hidden third star contributes roughly **one-third of the total light AND one-third of the total mass** ($f_3 \approx 0.36, m_3 = 0.36$ for TIC 155168028; $f_3 \approx 0.28, m_3 = 0.32$ for TIC 30745962). Out of eclipse ($F=1$), the light centre sits almost directly on top of the centre of mass ($|f_3 - m_3| \lesssim 0.04$), suppressing the out-of-eclipse astrometric loop below $\sim 0.12\text{ mas}$! **During eclipses** of the close W UMa pair ($F$ dropping to $0.70$), however, the pair dims while the third star stays bright, sliding Gaia's along-scan centroid toward the third star by $\sim 0.4\text{–}0.5\text{ mas}$ along the exact orbital vector (`0 of 500` shuffled-brightness trials come close in either star).

---

## Summary Table Across Four Independent Pillars

| Test / Quantity | TIC 155168028 (`1931502219567603456`) | TIC 30745962 (`5331803947790932224`) |
|---|---|---|
| **12-yr inner pair period $P_{\text{in}}$** | $0.464294006\text{ d}$ (depth $34.4\%$) | $0.552088233\text{ d}$ (depth $30.5\%$) |
| **1. Gaia RVs blind outer peak** | **$618.7\text{ d}$** (Keplerian **$622\text{–}628\text{ d}$**, $e \approx 0.11$, $K_3 = 22.8\text{ km/s}$) | **$513.8\text{ d}$** (joint **$506.3\text{ d}$**, $e \approx 0.05$, $K_3 = 23.9\text{ km/s}$) |
| **Raw `EPOCH_SPECTRUM_RVS` high-$s$ Fourier $K_3$** | **$24.8\text{ km/s}$** ($\Delta\chi^2 = 181$; W UMa $>100\text{ km/s}$ wings filtered out!) | **$25.5\text{ km/s}$** ($\Delta\chi^2 = 156$; confirms $\sim 7\%$ continuum damping in single-star RVs) |
| **Stroboscopic inner-pair alias control** | **0 / 500** synthetic $K_{\text{in}}=120\text{ km/s}$ curves reach observed $\Delta\chi^2 = 42.2$; **0 / 500** shuffles | **0 / 500** synthetic inner curves reach observed $\Delta\chi^2 = 89.0$; **0 / 500** shuffles |
| **2a. ASAS-SN alone (2014–2026) blind O–C peak** | **$627.0\text{ d}$** (31 seasonal bins, $\Delta\chi^2 = \mathbf{464.9}$) | **$502.3\text{ d}$** (34 seasonal bins, $\Delta\chi^2 = \mathbf{1403.6}$) |
| **2b. TESS Spot / O'Connell Gate ($r_{ps}$)** | **$r_{ps} = +0.9997$** (pri & sec agree within $5\text{ s}$ over $630\text{ s}$ ptp — **not spots!**) | **$r_{ps} = +0.978$** (pri & sec co-move over $530\text{ s}$ ptp — **not spots!**) |
| **2c. ETV / RV projection ratio $s = -M_3/M_{\text{pair}}$** | ASAS-SN **$-0.551 \pm 0.027$** (`0/500`); TESS **$-0.574 \pm 0.029$**; Comb **$-0.564 \pm 0.026$** (`-21.7\sigma$, `0/500`) | ASAS-SN **$-0.465 \pm 0.039$** (`2/500`); TESS **$-0.580 \pm 0.023$**; Comb **$-0.464 \pm 0.028$** (`-16.7\sigma$, `1/500`) |
| **3. Gaia DR4 `EPOCH_ASTROMETRY` + VIM slide** | 142 visits (31 in eclipse): $\Delta\chi^2 = \mathbf{34.4}$ (linear sky) and **$\mathbf{199.0}$** (+slow sky bend, floor $0.065\text{ mas}$; VIM gain $137.2$, **0 / 500** shuffled-$F$) | 94 visits (17 in eclipse, floor $0.055\text{ mas}$): positions alone peak blind at **$501.3\text{ d}$**; tied+VIM $\Delta\chi^2 = \mathbf{84.8}$ (VIM gain $71.0$, **0 / 500** shuffled-$F$) |
| **Outer inclination $i_{\text{out}}$ & light share $f_3$** | $i_{\text{out}} = 74^\circ \pm 5^\circ$, $f_3 = 0.36 \pm 0.03$ ($a_{\text{rel}}$ fit/pred $= 0.97$) | $i_{\text{out}} = 73^\circ \pm 5^\circ$, $f_3 = 0.28 \pm 0.03$ ($a_{\text{rel}}$ fit/pred $= 1.24$ with Fourier $K_3$) |
| **True dynamical masses (catalog $\to$ Fourier $K_3$)** | **$M_3 = 1.17\text{–}1.48\,M_\odot$**, **$M_{\text{pair}} = 2.07\text{–}2.63\,M_\odot$** | **$M_3 = 0.81\text{–}1.00\,M_\odot$**, **$M_{\text{pair}} = 1.74\text{–}2.15\,M_\odot$** |

---

## Specific Hostile Checks Performed

1. **Fast-pair stroboscopic leakage (`6 h` spin / `63 d` scan law):** Jointly fitting inner harmonics $(\sin\phi_{\text{in}}, \cos\phi_{\text{in}}, \sin 2\phi_{\text{in}}, \cos 2\phi_{\text{in}})$ leaves $K_{\text{in,RVS}} = 7.4\text{ km/s}$ (TIC 155168028) and $18.5\text{ km/s}$ (TIC 30745962), and injecting $K_{\text{in}} = 120\text{ km/s}$ synthetic inner pairs with $\pm 1.5 \times 10^{-5}\text{ d}$ period errors onto the exact Gaia timestamps reproduced the outer signal **0 times in 500**.
2. **QLP clock verification:** Repaired QLP timestamps using `qlp_clock.csv` + Earth's barycentric vector agreed with `TESS-SPOC` on Sector 16 (TIC 155168028) to $+2.65 \pm 0.21\text{ s}$ and Sector 8 (TIC 30745962) to $+0.57 \pm 0.26\text{ s}$; 4 of 5 TESS sectors for TIC 30745962 are native `TESS-SPOC`.
3. **Blended-line mass bias (new Fourier check):** Because the fast-spinning W UMa pair ($v\sin i \approx 110\text{ km/s}$) contributes ~65–70% of the continuum, Gaia's single-star `radial_velocity` damps the narrow third star's $K_3$ by ~7–10%. Stacking the 75 and 43 raw `EPOCH_SPECTRUM_RVS` spectra exclusively in high Fourier modes ($s \in [40, 260]$, where rotational broadening $>100\text{ km/s}$ vanishes!) recovers $K_3 = 24.8$ and $25.5\text{ km/s}$, bringing TIC 30745962's dynamical masses ($M_3 \approx 1.0\,M_\odot$, $M_{\text{pair}} \approx 2.1\,M_\odot$) and astrometric scale into full physical agreement with its $G=11.26$, $\varpi=1.72\text{ mas}$ ($M_G \approx 2.4$) luminosity.
4. **Slow fourth-body hint in TIC 155168028:** Adding quadratic sky acceleration reduces TIC 155168028's astrometric floor from $0.134$ to $0.065\text{ mas}$ ($\Delta\chi^2 > 100$), explaining its elevated catalog `RUWE = 1.40` and hinting at a wider fourth body beyond the 626-d triple.
5. **Prior work:** Neither star has any arXiv preprint or Zenodo record by TIC, Gaia ID, or J2000 designation (`J230409` / `J085819`), nor any outer orbit in Gaia DR4; TIC 155168028 appears only in this project's `velocity_leads_1.csv`. *(SIMBAD/ADS were unreachable via HTTP 404.)*

Code: [solve_hidden_stars.py](<./teams/gemini/solve_hidden_stars.py>), [fix_vim_astrom.py](<./teams/gemini/fix_vim_astrom.py>), [fourier_and_boot_hidden.py](<./teams/gemini/fourier_and_boot_hidden.py>), [plot_hidden.py](<./teams/gemini/plot_hidden.py>).
