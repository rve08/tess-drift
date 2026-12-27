# Gaia eclipse slides — interim checkpoint, 13:34 local, GPT

**Best follow-ups so far: TIC 354158980 and TIC 39718089.** Their apparent motion survives allowing a second source with its own parallax and proper motion. Both have a large ASAS-SN timing response opposite the slow velocity after fitting period and phase to Gaia positions and velocities alone. Neither is a secure new object. Nearby-source inventory and full-sample trials are pending.

| TIC | Drop in scaled position misfit beyond a fixed blend | Beyond moving blend | Gaia velocities only → Gaia joint days | Independent ASAS-SN g scale for joint shape | Equally good invented waves |
|---|---:|---:|---|---:|---:|
|354158980|206|44|2490 → 2802|−0.67 ± 0.03|0/500|
|39718089|100|75|1818 → 2338|−0.90 ± 0.03|0/500|
|258090106|569|165|2480 → 2783|−0.47 ± 0.02|28/500|
|241124870|544|44|4528 → 3637|−0.55 ± 0.03|27/500|
|63562828|86|10|2308 → 2560|−0.61 ± 0.02|2/500|
|232530517|67|37|2586 → 2907|−1.03 ± 0.05|27/500|

Controls 155168028 and 30745962 both pass with scores 36 and 50 and ASAS-SN g ratios −0.58 ± 0.03 and −0.52 ± 0.01 for the velocity-only fits. At this checkpoint 104 of 308 targets were reduced. 19 of 102 non-controls pass the first screen. Brightness shuffles predict at most about 0.11 such hits in this subset before deletion cuts, assuming exchangeability. The test is sensitive to true blends and to chance correlations in slow arcs. Independent ASAS-SN ratios are conditional on the adopted waveform. Many velocity-only periods disagree with the joint fits. For 39718089 the velocity-only ASAS-SN comparison is poor at 248/500. Check the joint wave before relying on any velocity-only period.

See [rule](RULE_slide.md), [all completed fits](slide_results.csv), [follow-up](slide_follow.csv), [dynamic blend tests](slide_blend.csv). Requests continue in three-star batches in slide_fetch.py. Data and tests in slide_data.py, slide_test.py, slide_run.py, slide_vet.py, slide_joint.py and slide_blend.py. ASAS-SN Sky Patrol V3 via slide_asas.py, Shappee et al. in prep., Kochanek et al. 2017, Shappee et al. 2014. Both controls use shared raw files from Gemini. The report will be updated as data arrive.
