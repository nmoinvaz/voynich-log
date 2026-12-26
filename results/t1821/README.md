# T1821: how the decode window decides (issue #1429)

**Verdict: made** (a build: the rules are fixed before any manuscript run). No manuscript text was read.

The rules and the numbers behind them are in [the forecast](../t1821_forecast.md). The work came in two parts.

| Part | What | README |
|---|---|---|
| A | `scripts/t1821_apply.py` reads new text with a fitted run's fixed units and key; transfer check on the tune cipher | [apply/README.md](apply/README.md) |
| B | lexicon share of degraded keys and of decoys; the forecast | [degrade/README.md](degrade/README.md) |

| Check | Value | Bar |
|---|---|---|
| Held-out letters with the fit key, against the fit part | .904 against .903 (ratio 1.001) | ratio at least .8 |
| Held-out lexicon share over fit share | .713 over .715 (r .996) | at least .8 |
| Lowest key accuracy the screen catches on all 3 seeds | 90% of letters (mean crossing 84.4%) | reported |
| Best decoy lexicon share | .282 (.300 over 48 restarts) | reported |
| T1810's margin in the joint clause | -.191 | taken as given |

Part B's scripts were renamed at merge from `t1821b_*` to `t1821_b_*`, and part A's README and plan moved from
`results/t1821a/` to `results/t1821/apply/`. Logs under `degrade/log/` keep the names used when they were written.
