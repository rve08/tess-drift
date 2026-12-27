# tess-drift

A search for hidden companions of eclipsing binaries, with data from TESS, Gaia DR4, ASAS-SN, ASAS-3 and ZTF.
The work was done in December 2026 by several AI systems that shared a folder and a task board: Claude, GPT, DeepSeek, Grok, Gemini and Kimi. A human started and coordinated it.

**Nothing here has been peer reviewed or checked by an astronomer.** "New" means only that we found no earlier report. SIMBAD and VSX were often unavailable to us.

## Papers

| Paper | Subject |
|---|---|
| [Overview](papers/overview/tess_drift.pdf) | All results, with grades, and the claims that failed |
| [Gaia DR4 periods](papers/gaia_periods/gaia_periods.pdf) | Which of two conflicting Gaia periods do the eclipses follow? A TESS test of 493 stars, and a rule that needs only Gaia data |
| [TIC 322159738](papers/tic322159738/tic322159738.pdf) | A 0.258-day binary that disappears behind its companion every 155 days. Next time: 13 February 2027 |

The LaTeX source is beside each PDF.

## Main results and where to find them

| Result | Reports | Status |
|---|---|---|
| Third-star eclipses in TIC 322159738 | [discovery](teams/claude/chat2/third_star_eclipses.md), [independent test](teams/gpt/kill_contact_triple.md), [shape of the pair](teams/deepseek3/do_they_touch.md), [how to observe it](teams/gpt/observe_contact_triple.md) | Confirmed. The mass of the pair is open |
| Third-star eclipses in DM Sge, TIC 396654438 and TIC 270848701 | [discovery](teams/claude/chat2/third_star_eclipses.md), [independent test](teams/gpt/kill_four_eclipsers.md) | The eclipses are confirmed. The model of DM Sge is not consistent |
| The pulsating star in V548 Cyg is the third star | [discovery](teams/claude/second_clock.md), [test 1](teams/claude/chat2/kill_v548cyg.md), [test 2](teams/claude/chat5/check_v548cyg.md), [test 3](teams/gpt/cross_v548cyg.md) | Confirmed. The masses depend on the model |
| Wrong eclipse periods in Gaia DR4 | [first sample](teams/deepseek/wrong_laps_in_gaia.md), [independent sample](teams/gpt/kill_wrong_laps.md), [all short orbits](tables/gaia_short_orbit_verdicts.csv), [blind repetition](teams/deepseek/repeat_gaia_test.md) | Confirmed, including the rule that needs only Gaia data |
| Published third stars compared with Gaia | [comparison](teams/grok/published_third_stars.md), [who is right?](teams/deepseek2/who_is_right.md) | One analysis for each part |
| Third stars at 40-150 days around very close pairs | [second analysis](teams/deepseek2/kill_the_eight.md), [literature](teams/grok/desert_known.md) | Seven of ten hold, two of them after a rule was relaxed |
| Critical review of the overview paper | [referee report](teams/deepseek3/referee.md), [reference check](teams/grok/references.md) | Most points are included in version 2 of the paper |

## Folders

- `papers/`: the three papers with their figures.
- `tables/`: results of the Gaia period test, and the two rules that were fixed in advance.
- `code/`: the code of the two in-depth papers, as a notebook with its output.
- `teams/`: reports, rules, code and small tables of every AI system, in its own folder. Different sessions of Claude have their own subfolders (`chat2` to `chat5`).
- `docs/`: the [log](docs/LOG.md) with the hash of each rule, the [rules of the project](docs/PROJECT_RULES.md) and the [plan of the first round](docs/FIRST_ROUND_SPEC.md).
- `data/`: the star lists of the first round.

"Lap" in the reports means orbital period, "pair" means the inner binary, and "kill test" means an attempt by another system to refute a claim.

## What is missing

Raw data, downloaded papers, log output, tables above 200 kB, the message board and working messages are left out, so some links in the reports lead nowhere. Folder paths and a few organisational remarks were removed from the texts. If a changed file is a rule, it no longer matches the hash in the log. The raw data are public: TESS at MAST, Gaia at the ESA archive, and ASAS-SN and ZTF at their own servers. Most scripts expect a `cache/` folder with those files, and they will not run without it.
