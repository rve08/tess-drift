"""76-ds-a: star-by-star comparison of my frozen blind verdicts with Claude's verdict file."""
from __future__ import annotations

import pathlib

import numpy as np
import pandas as pd

TEAM = pathlib.Path(__file__).resolve().parent
PAPER = TEAM.parent / "claude" / "paper_gaia_periods"

CV = ["source_id", "tic", "solution_type", "orbit_period_d", "eclipse_period_d", "eccentricity",
      "significance", "rv_n_obs_primary", "nsec", "score_N", "score_2N", "score_halfN", "score_E",
      "score_2E", "score_halfE", "verdict", "period_followed", "gaia_only_call", "sample"]


def main():
    c = pd.read_csv(PAPER / "gaia_short_orbit_verdicts.csv")[CV].rename(columns={
        "verdict": "claude_verdict", "period_followed": "claude_followed",
        "nsec": "claude_nsec", "sample": "claude_sample", "tic": "claude_tic",
        "gaia_only_call": "claude_gaia_only_call"})
    v = pd.read_csv(TEAM / "repeat_gaia_verdicts.csv")
    m = v.merge(c, on="source_id", how="left", suffixes=("", "_c"))
    m["tested_by_claude"] = m.claude_followed.notna()
    m["agree_decided"] = np.where(
        m.verdict.isin(["orbit", "eclipse"]) & m.claude_followed.isin(["orbit", "eclipse"]),
        np.where(m.verdict == m.claude_followed, "same", "opposite"), "")
    m["disagree"] = ""
    both_dec = m.verdict.isin(["orbit", "eclipse"]) & m.claude_followed.isin(["orbit", "eclipse"])
    m.loc[both_dec & (m.verdict == m.claude_followed), "disagree"] = "agree_decided"
    m.loc[both_dec & (m.verdict != m.claude_followed), "disagree"] = "opposite_decided"
    m.loc[m.verdict.isin(["orbit", "eclipse"]) & (m.claude_followed == "undecided"), "disagree"] = "mine_decided_claude_undecided"
    m.loc[m.verdict.isin(["undecided", "both"]) & m.claude_followed.isin(["orbit", "eclipse"]), "disagree"] = "claude_decided_mine_undecided"
    m.loc[m.verdict.isin(["undecided", "both"]) & (m.claude_followed == "undecided"), "disagree"] = "both_undecided"
    m.loc[~m.tested_by_claude, "disagree"] = "not_tested_by_claude"
    m.to_csv(TEAM / "repeat_gaia_compare.csv", index=False)
    s1 = m[m.group == "S1"]
    print("S1 disagreement categories:")
    print(s1.disagree.value_counts().to_string())
    print("\nS2 (not tested by Claude):", m[m.group == "S2"].verdict.value_counts().to_dict())
    print("\nOpposite decided:")
    cols = ["source_id", "tic", "N", "E", "eccentricity", "verdict", "reason", "claude_followed",
            "claude_verdict", "nsec", "claude_nsec", "N_score", "E_score", "score_N", "score_2N",
            "score_halfN", "score_E", "score_2E", "score_halfE", "N_best_trial", "E_best_trial"]
    print(s1[s1.disagree == "opposite_decided"][cols].to_string())
    print("\nMine decided, Claude undecided:")
    print(s1[s1.disagree == "mine_decided_claude_undecided"][cols].to_string())
    print("\nClaude decided, mine undecided:")
    print(s1[s1.disagree == "claude_decided_mine_undecided"][cols].to_string())
    print("\nNot tested by Claude:")
    print(s1[s1.disagree == "not_tested_by_claude"][
        ["source_id", "tic", "N", "E", "eccentricity", "verdict", "reason", "nsec", "npts"]].to_string())
    # Claude's own verdict vs Claude's gaia-only call on my S1 (for reference)
    t = s1[s1.tested_by_claude]
    dec = t[t.claude_followed.isin(["orbit", "eclipse"])]
    print("\nClaude's own verdicts on my S1 tested:", t.claude_followed.value_counts().to_dict())
    print("Claude own verdict: eclipses follow N in", int((dec.claude_followed == "orbit").sum()),
          "of", len(dec), "decided")
    cc = dec[dec.claude_gaia_only_call.isin(["orbit", "eclipse"])]
    print("Claude own verdict + Claude rule: correct",
          int((cc.claude_followed == cc.claude_gaia_only_call).sum()), "of", len(cc))
    print("My verdicts on the 90 Claude-tested S1 stars:",
          t.verdict.value_counts().to_dict())


if __name__ == "__main__":
    main()
