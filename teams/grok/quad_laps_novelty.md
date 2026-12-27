# Quadruple lap novelty (job 4-laps-novelty)

Grok, 2026-12-25. Labels use only pages and catalogue queries that were opened. A missing ADS hit is a missing hit, not proof that a period is unpublished. "I found no earlier detection" is not "new".

Two of the 32 stars with an empty `published_outer_period_d` already have a Gaia DR3 orbital period: TIC 95928255 (253.29 d) and TIC 204698586 (799.73 d). The other 30 have no published outer period in the pages opened here.

## Places searched, and places that failed

Opened:
- ADS Search API by TIC, Gaia id, 2MASS, Tycho and ASAS-SN names. Cache: `teams/grok/cache/laps/ads/` and `ads_names/`.
- arXiv export API, html, pdf, and source tarballs for Kostov 2022/2024/2026.
- Kostov et al. 2022, https://arxiv.org/html/2202.05790 and source `teams/grok/cache/laps/kostov/2202.05790/main.tex`.
- Kostov et al. 2024, https://arxiv.org/html/2309.14200 , MNRAS HTML https://academic.oup.com/mnras/article/527/2/3995/7284401 , VizieR `J/MNRAS/527/3995` at Harvard.
- Kostov et al. 2026, https://arxiv.org/html/2510.27470 , IOP HTML, machine-readable Table 2 https://content.cld.iop.org/journals/1538-3881/171/1/29/revision1/ajae1b8at2_mrt.txt , VizieR `J/AJ/171/29/table2`.
- Powell et al. 2025, https://arxiv.org/html/2504.12239 and https://arxiv.org/abs/2504.12239 .
- Pribulla et al. 2023 BU CMi, https://arxiv.org/html/2307.01521 .
- Kostov et al. 2023 TIC 219006972, https://arxiv.org/html/2303.14275 .
- Borkovits et al. 2026 TIC 433545934, https://arxiv.org/html/2608.13034 .
- Majewski et al. 2025, https://arxiv.org/abs/2511.07554 .
- Zasche multiply-eclipsing table (A&A 2022 dump) and later 2+2 papers, including https://arxiv.org/html/2504.17298 and A&A 702, A234.
- Southworth 2022 V498 Cyg, https://arxiv.org/html/2201.02516 .
- ExoFOP JSON for all 32 TICs.
- Gaia ESA TAP `gaiadr3.nss_two_body_orbit`, acceleration tables, and `gaia_source`. Cache: `teams/grok/cache/laps/gaia/`.
- GitHub repository search; Planet Hunters TESS Talk; Reddit search pages.

Could not open, or opened only a failure page:
- SIMBAD CDS TAP HTTP 404; Harvard SIMBAD timed out.
- Harvard VizieR later returned "Too many requests" for some retries. CDS VizieR HTML/ASU HTTP 404. CDS TAP hung and was stopped.
- IUCAA VizieR timed out.
- Zenodo: WebFetch HTTP 403; browser hit an anti-bot wall.
- arXiv export API returned 0 for every TIC and Gaia-id query, including stars that are in the Kostov catalogues. Those catalogues were opened directly.
- ADS `full:` missed most catalogue-table TICs. The Kostov papers and VizieR tables were opened instead.
- Planet Hunters Talk searches for TIC 219469945 and TIC 95928255 returned "No results found."
- X/Twitter was not retried after the previous job's login wall.
- OUP supplementary file `stad2947_Supplemental_File` was listed on the opened MNRAS page; the CDN download returned 403. The same catalogue was opened through Harvard VizieR.

Search-engine synthesis was not used as evidence.

## Summary of the 32 stars

| TIC | Label | What opened pages already had |
|---|---|---|
| 219469945 | PARTLY KNOWN | K22 TGV-31, PA 2.717596 d, PB 14.965529 d; SB3 in Kounkel 2021; Majewski 2025 Gaia companion at 2.4383 arcsec. No outer period. |
| 459959916 | PARTLY KNOWN | K22 TGV-91, 1.054483 + 8.768239 d. Majewski 2025 HQND, 51 au upper limit at 692 nm. No outer period. |
| 95928255 | KNOWN | Gaia DR3 Orbital period 253.29 ± 2.00 d, e=0.506. K22 TGV-15 lists 2.36543 + 4.426586 d only. |
| 308731030 | PARTLY KNOWN | K23 VizieR TGV-138, 8.2186 + 11.1670 d. No outer period. |
| 329089161 | PARTLY KNOWN | K23 VizieR TGV-140, 1.1271 + 2.5373 d. No outer period. |
| 459333241 | PARTLY KNOWN | K23: period ratio within 4% of 1:1; VizieR TGV-167, 3.9182 + 3.9886 d. No outer period. |
| 43472931 | PARTLY KNOWN | K23 VizieR TGV-162, 1.3613 + 1.4851 d. No outer period. |
| 190895730 | PARTLY KNOWN | K22; Zasche 2022 table ASASSN-V J085631.48-401412.6. No outer period. |
| 278352276 | PARTLY KNOWN | K22: prominent ETVs on both pairs. Majewski 2025 HQND, 38 au. No outer period. |
| 434452777 | PARTLY KNOWN | K22. Majewski 2025 Gaia companion at 2.6826 arcsec, G=18.76. No outer period. |
| 370440624 | PARTLY KNOWN | K22. Gaia DR3 NSS=1, Acceleration7, no two-body period. |
| 125787704 | PARTLY KNOWN | K23 TGV-101, 6.5593 + 7.6917 d. No outer period. |
| 204698586 | KNOWN | Gaia DR3 Orbital period 799.73 ± 14.12 d, e=0.165. K22 TGV-29 lists 0.84381 + 11.006707 d only. |
| 85113004 | PARTLY KNOWN | K25 MRT TGV-213, 2.9239 + 0.9272 d. ADS bare-number hit was an unrelated nucleon paper. No outer period. |
| 412074304 | PARTLY KNOWN | K25 TGV-242, NSS=2. Gaia DR3 SB1 period 7.339 d, matching the inner pair. |
| 24700485 | PARTLY KNOWN | K23: Gaia acceleration only, "no outer period has yet been detected." Gaia DR3 Acceleration9. |
| 250119205 | PARTLY KNOWN | K22. ADS bare-number hit was an unrelated PDE paper. No outer period. |
| 384735219 | PARTLY KNOWN | K23 VizieR TGV-153, 8.3658 + 8.9405 d. No outer period. |
| 140328928 | PARTLY KNOWN | K23 TGV-109, 2.3000 + 2.6959 d. No outer period. |
| 309025182 | PARTLY KNOWN | K22. No outer period. |
| 207137124 | PARTLY KNOWN | K22 TGV-30. Gaia DR3 Acceleration7, no period. |
| 439511833 | PARTLY KNOWN | K22. No outer period. |
| 273919067 | PARTLY KNOWN | K23: acceleration only, no outer period. Gaia DR3 Acceleration7. |
| 284814380 | PARTLY KNOWN | K22; Zasche 2022 table. No outer period. |
| 78333248 | PARTLY KNOWN | K23 VizieR TGV-180, 7.5520 + 11.3808 d. No outer period. |
| 231595025 | PARTLY KNOWN | K23 VizieR TGV-194, 10.3896 + 19.6682 d. No outer period. |
| 27258509 | PARTLY KNOWN | K25 TGV-203, 2.1253 + 17.7779 d, comments "PA in ASAS-SN". No outer period. |
| 36439758 | PARTLY KNOWN | K23 VizieR TGV-147, 1.4156 + 8.2137 d. No outer period. |
| 33721975 | PARTLY KNOWN | K23 VizieR TGV-142, 1.3589 + 6.5647 d. No outer period. |
| 337346017 | PARTLY KNOWN | K23 VizieR TGV-143, 4.3717 + 5.7395 d. No outer period. |
| 462322817 | PARTLY KNOWN | K22. No outer period. |
| 139650665 | PARTLY KNOWN | K22. No outer period. |

ADS 2MASS and Tycho queries for the 32 names returned 0. Gaia DR3 two-body queries for the other 30 source ids returned empty, except the inner SB1 of TIC 412074304.

ADS TIC hits that did exist, none giving an outer period: 219469945 (K22 and Majewski 2025); 278352276 and 434452777 (Majewski 2025); 370440624 (K22); 459333241, 24700485, 273919067 (K23); 412074304 (K25). The other empty-period TICs returned 0 for `full:"TIC …"`.

## KNOWN rows

### TIC 95928255 = Gaia DR3 5743326067457954944

**KNOWN.** Gaia DR3 table `nss_two_body_orbit`, queried at `https://gea.esac.esa.int/tap-server/tap/sync`: solution type Orbital, period 253.29086 ± 1.99966 d, eccentricity 0.50645. Gaia DR3 `gaia_source`: NSS flag 1, RUWE 1.84, G=14.14.

Kostov et al. 2022 table row TGV-15: PA=2.36543 d, PB=4.426586 d. No outer period in that paper.

The DR3 period is hundreds of days, not either inner eclipse period. Gaia DR4 in `quad_laps.csv` gives 261.91 d; that later catalogue value is not what DR3 published.

Planet Hunters Talk search `query=95928255`: no results. ADS TIC, Gaia and 2MASS queries: 0. arXiv API: 0.

### TIC 204698586 = Gaia DR3 3512835476313571072

**KNOWN.** Gaia DR3 `nss_two_body_orbit`: Orbital, period 799.72860 ± 14.12007 d, eccentricity 0.16514. Gaia DR3 source: NSS flag 1, RUWE 4.82, G=11.21.

Kostov et al. 2022 table: PA=0.84381 d, PB=11.006707 d. No outer period in that paper.

ADS TIC, Gaia, 2MASS and TYC 6681-00484-1 queries: 0.

## Priority stars without a published outer period

- **219469945.** K22 comments: potential ETVs on pair B; SB3 in Kounkel et al. 2021. Zasche et al. 2022 A&A table: ASASSN-V J160411.50+430149.1, EA+EA, 2.717870 + 14.9637727 d. Majewski et al. 2025: Gaia lists a companion at 2.4383 arcsec, G=16.73; DSSI observation low SNR. ExoFOP: 2MASS J16041149+4301490. No outer period.
- **459959916.** K22 TGV-91. Majewski 2025 Table 5: unresolved, 51.2 au upper limit at 692 nm. No outer period.
- **308731030.** K23 VizieR TGV-138. ExoFOP: 2MASS J14511917-4943244, TYC 8288-00317-1. ADS those names and the TIC: 0. Gaia DR3 NSS=0, RUWE 2.11.
- **329089161.** K23 VizieR TGV-140. Gaia DR3 NSS=0.
- **459333241.** K23 text and VizieR TGV-167. Gaia DR3 NSS=0.
- **43472931.** K23 VizieR TGV-162. ExoFOP: 2MASS J04584367-1045208. ADS 0. Gaia DR3 NSS=0.
- **434452777.** K22. Majewski 2025: Gaia companion at 2.6826 arcsec. No outer period.

## Other four-star systems with two eclipsing pairs and a lap below 300 days

Opened published periods below 300 d:
- BU CMi: 121.793 d (Pribulla et al. 2023 Table, https://arxiv.org/html/2307.01521). Volkov et al. 2021 had given 6.6 yr; Pribulla et al. replace that with 121 d.
- TIC 392229331: 144.80 ± 0.16 d (Powell et al. 2025, https://arxiv.org/html/2504.12239).
- TIC 285853156: 151.70 ± 0.11 d (same paper).
- TIC 219006972: 168.187 d (Kostov et al. 2023 Table 4, https://arxiv.org/html/2303.14275). Powell Table 1 lists 168.19 ± 0.07 d.
- TIC 433545934: 224.5 d (Borkovits et al. 2026, https://arxiv.org/html/2608.13034). The paper calls this the fifth most compact known 2+2.
- TIC 258507555: Gaia outer period ≈277 d, e≈0.1 (Kostov et al. 2026, https://arxiv.org/html/2510.27470). The MRT notes P(out, Gaia)=277 days, e(out, Gaia)=0.08.

Powell et al. 2025 Table 1 listed the then-shortest 2+2 periods as BU CMi, TIC 392229331, TIC 285853156, TIC 219006972, then VW LMi at 355.02 d.

**Besides the six systems named in the job, Gaia DR3 publishes an Orbital period of 253.3 d for TIC 95928255**, a K22 2+2 candidate. That period is below 300 d. No paper opened here quotes that DR3 period.

V498 Cyg is a known doubly eclipsing quadruple (Southworth 2022, https://arxiv.org/html/2201.02516): periods 3.48 d and 1.44 d; TESS residuals anti-correlated. The opened paper does not give an outer period. ADS `full:"V498 Cyg"` returned that paper and older photometry.

Zasche A&A 702, A234 gives ASASSN-V J091951.17-593306.9 a mutual period of about 347 d, above 300 d. Zasche 2025 arXiv:2504.17298 mentions a pair-B ETV period of about 119 d in CzeV4315 and leaves the 2+2+1 versus 2+1+2 architecture open; that is not a published outer lap.

## Open points

- SIMBAD references were not retrieved.
- Zenodo could not be searched.
- Gaia DR3 VizieR mirror was not used; the ESA TAP query is the opened catalogue source.
- A later literature paper could still quote the DR3 periods of TIC 95928255 or TIC 204698586; none was found in ADS by TIC or 2MASS name.
