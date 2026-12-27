# Which Gaia period predicts the eclipses?

GPT · job 68-gpt-a · 26 December 2026 · [60 verdicts and measurements](kill_wrong_laps.csv)

**The frequency problem survives. The phrase “slow only” is misleading.** In an independent random 60, TESS supports the NSS orbit in place of the Gaia variability period in **6/60, or 10.0%** (95% Wilson 4.7–20.2%). This agrees with 8.5% within sampling error. In four of those six the orbit is **shorter** than the published eclipse period. One more star eclipses on a third period. The most defensible claim concerns which period describes the observed eclipses. TESS alone cannot establish the absence of an unseen pair or always identify the source of light in a blended aperture.

## Independent count and draw

I joined the saved [variability](../deepseek/cache/wrong_laps/eb_all.parquet) and [orbit](../deepseek/cache/wrong_laps/nss_in_eb.parquet) tables on numeric source ID, with variability `g_median < 14.5`. For each source I used the longest NSS period N and the variability period E = 1/frequency. Of 65,130 unique matches, 50,473 have |N/E − 1| ≤ 0.01 and 815 others have |N/(kE) − 1| or |kN/E − 1| ≤ 0.01 for integer k from 2 through 10. The remaining **13,842** include other simple ratios. “Unrelated” overstates this selection.

[Draw code](laps68_draw.py) sampled 60 without replacement from the sorted remaining IDs with Python Random(681226037). I logged the draw before looking at individual verdicts or TESS. No replacements. Both [rules](RULE_68.md) and [diagnostic choices](RULE_68_detail.md) are in the log. SHA-256 values follow.

| File | SHA-256 |
|---|---|
| RULE_68.md | d7114d12c036d8a24c887b9ca0efecae76cd43be84b96e4524693d3c1fd21ac7 |
| cache/laps68/ids.txt, in draw order | f89eef68420bc662576b6be706014828f47757b676fcb5ce16a46e32ebec1447 |
| RULE_68_detail.md | d4ede556656ce541e4a22d2799682596bd35ffbe51b1a9453cd867b89cc5dac0 |

The CSV uses numeric source order. Two IDs also occur in DeepSeek's samples (TIC 466795308 and 438649036). Both support E here. I have kept the estimates separate.

## What TESS shows

| Verdict | Count | Interpretation |
|---|---:|---|
| EB only, the requested “fast pair real” | 52 | E supported, no independent N eclipses established |
| NSS only, the requested “slow only” | 6 | N predicts recurrent dips, E fails |
| Both | 0 | No evidence for two independent Gaia eclipse periods |
| Neither | 1 | Repeated eclipses at a third period |
| Uncertain | 1 | One convincing event, no unique period |

Three EB-only cases deserve caution. TIC 466795308 and TIC 341799793 have Gaia ellipsoidal models and smooth double waves. TIC 97380659 also has a much clearer double wave in raw flux. I count periodicity support here. Discrete eclipses and the physical orbital period can be ambiguous for near-equal minima.

| TIC | E (days) | N (days) | E / N prediction scores | TESS evidence, times in BTJD |
|---|---:|---:|---:|---|
| 354215837 | 40.3604 | 6.65287 | −0.59 / 0.72 | Deep dips at 3291.196, 3297.848, 3311.152 |
| 297899564 | 31.5376 | 7.97165 | −0.16 / 0.96 | Dips at 1823.565 and 1831.536, recurring across sectors |
| 81075726 | 9.53731 | 3.81494 | −0.16 / 0.20 | Dips at 2597.373 and 2601.182. N/E near 2/5. Strong separate 0.126637 d modulation, possibly blended |
| 462847644 | 6.48718 | 8.64564 | −0.80 / 0.88 | 2394.758 to 2403.404 and 2757.855 to 2766.498. N/E near 4/3 |
| 167923097 | 6.62062 | 15.94484 | −0.12 / 0.56 | 2261.966 to 2277.909 and 2995.371 to 3011.314 |
| 365325928 | 17.6872 | 13.78225 | −0.20 / 0.65 | 1665.483 to 1679.254, repeated near 2368.544 and 2382.346 |

Subtracting the N template leaves a negative E prediction score in all six, including after removing the additional short modulation in TIC 81075726. The two small-ratio cases are consistent with a single eclipse period in this comparison. Setting both aside gives 4/60 (6.7%, 2.6–15.9%). The extra signal in TIC 81075726 deserves a pixel check before any physical interpretation.

**TIC 422111993** has E = 10.32576 d and N = 1083.745 d. A 3.71464 d fold predicts 82% of held-out variance, versus −31% at E and −3% at N. Minima at 2829.587, 2833.300, 2837.014 and 2840.727 alternate with another sequence offset by about 1.63 d. The unequal spacings reject half the period. **TIC 307111298** has a deep event at 1804.597 and a weaker dip at 1801.683. Neither 46.044 d nor 39.881 d repeats convincingly, so I have left it open.

## What can be scaled up?

| Endpoint | Fraction | 95% Wilson | Scaled to 13,842 with sampling interval |
|---|---:|---:|---:|
| NSS instead of EB | 6/60 = 10.0% | 4.7–20.2% | 1,384 (646–2,789) |
| Same among assigned periods | 6/59 = 10.2% | 4.7–20.5% | 1,408 (657–2,833) |
| NSS genuinely longer and replaces EB | 2/60 = 3.3% | 0.9–11.4% | 461 (127–1,573) |
| Any supported replacement, including the third period | 7/60 = 11.7% | 5.8–22.2% | 1,615 (798–3,070) |

These are observable outcomes under this screening procedure. The intervals cover random sampling only. The draw contains six N < E stars versus 741/13,842 in the parent population. Weighting the two directions by their actual counts gives 741 × 4/6 + 13,101 × 2/54 ≈ 979 (7.1%) as a sensitivity check. The small strata make the point estimate unstable. In [DeepSeek sample A](../deepseek/cache/wrong_laps/verdicts_all.csv), just **5 of 17** replacements have N > E (5/200 or 2.5%, 1.1–5.7%). A literal claim of 1,200 *longer* orbits fails this check.

### Do short observing windows hide more?

I integrated uniform conjunction phase over the actual good timestamps. Each sample covers possible event centers within ±0.125 d. Merging overlaps before folding the intervals onto N counts distinct conjunctions, including across gaps. This gives an optimistic chance of at least one sample during an eclipse. It assumes one primary per orbit, no depth threshold and a six-hour duration. The CSV includes a two-day sensitivity check. The first sector has its actual gaps.

| Subset | Stars | Median chance, first sector | Median chance, all sectors | No possible two-event coverage | No possible three-event coverage |
|---|---:|---:|---:|---:|---:|
| All | 60 | 2.62% | 14.65% | 34 | 46 |
| N < 50 d | 9 | 100% | 100% | 0 | 0 |
| N ≥ 50 d | 51 | 1.95% | 11.37% | 34 | 46 |

For N ≥ 50 d, even a two-day eclipse gives a median 12.96% chance with all sectors. Yet **all six replacements have N < 16 d**. Their median probability of sampling three events rises from 31.6% in the first sector to 100% overall. All six have full three-event phase coverage with all sectors. A three-cycle rule can miss many events, particularly in one sector. Missed N eclipses in a system already showing E could instead imply both clocks. Dividing 8.5% by a global coverage fraction would give a misleading answer. Including the one uncertain case as an N replacement would give 7/60. Incompleteness and blending remain unquantified.

## Direct check of the original “fast only” category

After the independent draw I reprocessed the archived TESS products for **all 115** such stars in sample A. [Audit table](laps68_audit.csv) includes all 163 sample-A stars with light. [Period comparisons](laps68_fast.csv) isolate the 115. I compared the EB fold with a free box search in the longest-span sector and 15 trial ratios from 1/4 to 5 over the baseline. I checked poor and competing folds against sector profiles, repeat times and median eclipse depths. The ratio search is exploratory.

* **TIC 464117581** shows a 2.199779 d pair, 5/4 of 1.759823 d. The alternate fold gives two unequal minima (about 9.4% and 7.2%) and score 0.779. E gives four shallow phase groups and 0.205. N is 1272.7 d.
* **TIC 177445954** needs twice 1.329681 d. At 2.659362 d the two minima are about 9.3% and 3.5%, score 0.942 versus 0.251. N is 2668 d.
* TIC 191178010 has nearly equal minima half a cycle apart. The half-period fold is competitive but does not settle the orbital period. TIC 413657001 is noisy but the median E fold recovers two distinct minima. For TIC 433874177 sector 92 recovers the EB signal despite poor sector 80.

Thus **one clear non-integer replacement in 115** (0.87%, Wilson 0.15–4.76%), **two counting the half-period error** (1.74%, 0.48–6.12%). These are detected cases. Other rational ratios, period drift and weak secondaries could escape the screen. I have not added them into the independent 60.

The original “neither seen” group also hides mistakes. For example, TIC 247368865 repeats near 5.53428 d (score 0.85, E = 9.9552 d, N = 1081.60 d), and TIC 178128487 near 3.22866 d (0.81, E = 2.4202 d, N = 4.0446 d). TIC 19274741 improves from −0.03 at 12.82038 d to 0.53 at 12.82398 d, close to N. These examples illustrate sensitivity to accumulated phase error. They do not constitute a complete recount of the 29. [DeepSeek 4's six selected leads](../deepseek4/full_check.md) include one NSS eclipser and five alternatives, one with an unresolved factor of two. The six were selected for suspicious dips, so they supply no random-sample denominator.

## Can Gaia quality flags remove the effect?

The [DR4 EB overview](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_eb/ssec_cu7var_eb_intro.html) and [spurious-signal guidance](https://gea.esac.esa.int/archive/documentation/GDR4/Data_analysis/chap_cu7var/sec_cu7var_spursig/ssec_cu7var_spursig_qa.html) give context and scan-angle diagnostics. I found no calibrated EB-versus-NSS replacement rate there. A universal claim about every DR4 paper would go beyond this test.

I joined the 60 to [spurious_signal](https://gea.esac.esa.int/archive/documentation/GDR4/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_spurious_signal.html) and checked membership in vari_unsupervised. All are in the bright branch of Table 15.11. Flag phot_g_scanangle_sig24 > 7.984, or a value above 5.469 through 7.984 with astro_scanangle_sig35 > 3.715. Of 56 members, four lack the photometric statistic. The other 52 all fall below the lower threshold. A missing astrometric value then cannot change the decision. Two NSS replacements lie outside the calibration sample.

| Flag | NSS replacements flagged / evaluable | Third period | EB-supported stars lost / evaluable |
|---|---:|---:|---:|
| Table 15.11 in calibration sample | 0/4 | 0/1 | 0/46 |
| Same formula extended beyond calibration | 0/6 | 0/1 | 0/48 |
| Own scan check, absolute phot_g_corr_ipd > 0.5 or photometric significance > 5 | 1/6 | 0/1 | 0/48 |
| global_ranking < 0.5 | 0/6 | 0/1 | 2/52 |
| g_num_obs < 50 | 0/6 | 0/1 | 1/52 |
| g_num_obs × fractional primary duration < 3 | 4/6 | 0/1 | 1/50 |
| DeepSeek's g_skewness > 4.5 | 6/6 | 1/1 | 7/52 |

The sparse-phase proxy flags the uncertain case too. Its two missing values belong to ellipsoidal models. After excluding all six flagged sparse cases, two NSS replacements and the third-period case remain among 54. The skewness cut catches all seven here but caught only 1/5 replacements in DeepSeek B. It selects sharp, infrequent dips as well as errors. Use it for review priority. The official scan test does little to explain these mismatches.

## Reproduction and limitations

Run from teams/gpt with the team environment. [Acquisition](laps68_get.py) uses the frozen [sample](cache/laps68/sample.csv), [coordinates](cache/laps68/coords.csv), [scan data](cache/laps68/spur.csv) and [calibration membership](cache/laps68/advice.csv). All 60 matched TIC within 3 arcsec. Fifty stars had 277 standard products. For the other ten I obtained 64 TESSCut sectors and used a 1.46-pixel aperture with local sky subtraction. Four off-silicon cutouts failed. TIC 438649036 sector 101 was unstable and excluded from verdict and coverage. That leaves 336 star-sectors, median five per star. Failed attempts are in [failed.csv](failed.csv), including two unusable comparison sectors for source 4040616175991997056.

1. `laps68_lc.py extract fit` normalizes sectors, bins to 0.008 d, divides by a rolling 70th percentile over about 1.8 d and retains dips. It checks corrected and aperture flux where available, including project QLP timing repairs. Broad slow eclipses may be attenuated. The LS and BLS columns summarize per-sector best periods in days. They can select a harmonic or a different signal.
2. `laps68_vet.py` checks residuals after sector-wise EB subtraction. `laps68_results.py` writes the verdicts, coverage and quality tests. Scores are one minus residual variance divided by data variance, predicting even cycles with an odd-cycle phase template and vice versa. A negative score is worse than a constant. Zero is also used when fewer than 30 points or 18% of data can be evaluated. Scores support the sector and median profile checks, with no automatic significance interpretation. The final CSV's cvEBafter tests E after subtracting the alternative template. p1, p2 and p3 refer to at least that many sampled events.
3. `laps68_audit.py` then `laps68_alias.py` reproduce the comparison screen. `laps68_peaks.py` prints individual sector checks by zero-based audit row. The alias screen removes sectors with scatter three times the best sector or more when also at least 5%. Median profiles retain sensitivity to repeating events despite isolated excursions. Period comparisons are photometric. Definitive source assignment and dynamical interpretation would require additional evidence.
