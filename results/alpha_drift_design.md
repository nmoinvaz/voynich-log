# Design search: separating an alphabetical recipe list from a drifting head habit (exploratory)

Command: `uv run --no-project --with numpy --with pandas --python 3.14 python -B scripts/alpha_drift_design.py <voynich-research checkout>`, exit 0. Only the layout of T889's ZL3b recipe paragraphs (25 pages, 292 heads) is read; every key is planted. No manuscript key was scored.

T1797 found neighboring recipe pages share heads (gap +.022), and a head habit that drifts from page to page gives that gap as readily as a sorted list (`results/t1797_graded.md`). This searched for a statistic that tells the two apart, so that a test could be filed. Arms are those of `scripts/t1797_graded.py` (Latin words through the Naibbe encoder, sorted or drawn under a habit), plus a drift over 3-unit openings and a scribe who copies the previous head on the page. Seeds 200 to 299 (between-page columns) and 200 to 229 (within-page column, 1,000 draws each).

| statistic | what a sorted list should do |
|---|---|
| returns | each key used in one stretch: count, over keys, the extra runs of pages holding 2 or more heads with that key |
| deeper order between pages | adjacent heads with the same 2-unit key share the 3rd unit more than same-key heads 5 or more paragraphs apart |
| deeper order within a page | the same, against a null that permutes 3rd units among same-page same-key heads, so any page habit is null by construction |

| arm | gap, mean | returns, mean (sd) | deeper order between, mean (sd) | runs within .006 of .0219: returns, deeper | within-page p <= .005 |
|---|---:|---:|---:|---|---:|
| sorted | 0.0428 | 15.7 (3.2) | +0.268 (0.081) | 5: 18.0, +0.328 | 10% |
| 75% sorted | 0.0236 | 15.9 (2.6) | +0.183 (0.091) | 52: 16.2, +0.189 | 3% |
| 50% sorted | 0.0091 | 16.0 (3.0) | +0.113 (0.105) | 15: 15.0, +0.096 | 0% |
| drifting habit .67 .5 | 0.0403 | 14.9 (2.7) | +0.042 (0.089) | 13: 16.0, +0.062 | 0% |
| drifting habit .9 .5 | 0.0337 | 17.0 (3.3) | +0.014 (0.093) | 28: 18.2, +0.016 | 0% |
| drifting habit .8 .3 | 0.0145 | 17.6 (3.2) | +0.024 (0.102) | 36: 17.4, +0.018 | 0% |
| 3-unit drift .67 .5 | 0.0401 | 15.4 (3.0) | +0.296 (0.104) | 12: 17.7, +0.343 | 0% |
| 3-unit drift .8 .4 | 0.0278 | 17.9 (3.5) | +0.213 (0.085) | 51: 18.7, +0.216 | 0% |
| 3-unit drift .9 .3 | 0.0119 | 20.1 (4.1) | +0.106 (0.111) | 27: 19.0, +0.129 | 0% |
| copy .1 | 0.0011 | 19.6 (3.5) | +0.392 (0.078) | 1: 24.0, +0.445 | 40% |
| copy .2 | -0.0006 | 22.5 (3.9) | +0.505 (0.063) | 1: 24.0, +0.469 | 83% |

## Reading

- **Returns** do not separate: a sorted list recurs as often as a drift (15.7 against 14.9 to 17.6). Under this cipher a 2-unit key serves several initial letters, so a sorted list's keys come back too.
- **Deeper order between pages** separates a sorted list (+.27; 75% sorted +.18) from a drift over 2-unit keys (+.01 to +.04), but a drift over 3-unit openings gives the same signal at the same gap (+.216 against +.189 for runs near .0219). It measures page-level narrowness, which any habit at that depth reproduces.
- **Deeper order within a page** has almost no power: a fully sorted list reads p <= .005 in 10% of runs, since a sorted page is already narrow and position on it adds little. A copying scribe reads it 40 to 83%.

Not tried as tests, since their answers are in view:

- The gap's fall with page distance: T1797 reported distance 2 +.017 and distance 3 about 0 (F1877).
- One stretch per key under a cipher that ties each key to one initial: T1797 reported that the commonest keys, `che` and `ol`, are shared by most neighboring page pairs, which such a list would not do.

No statistic of the heads tried here separates a sorted list from a drifting habit, so nothing was filed and T1797's undecided stands. Settling it would need evidence beyond the heads' glyph statistics, such as lining runs of heads up against a real alphabetical recipe book, which is decoding.
