# T1123: replay of T452

**Verdict: supported.** T452's decisive numbers reproduce exactly. `t452.md`, `score.log`, `controls.md`
and the 7 run logs are byte-identical. The 7 caches and `t452_scores.json` differ only in the `drift`
trait, far below the 2 decimals T452 reports.

One sentence of T452's prose is wrong in both the old and the replayed data (see below). It does not
change T452's verdict.

## Files
| File in `results/t452` | Replay |
|---|---|
| `t452.md`, `score.log`, `controls.md` | identical |
| `run_*.log` (7 files) | identical |
| `cache_*.json` (7 files), `t452_scores.json` | differ, `drift` only |
| `plan.md`, `REPORT.md` | written by hand, not by a script |

Per file in `files.csv`. The three German caches are over 100 kB, so only their hashes are committed:

| Cache | T452 sha256 | Replay sha256 |
|---|---|---|
| `cache_452_German.json` | `0cb698c81bf0cc92` | `db7e452cc7aee18e` |
| `cache_453_German.json` | `5b865800a3adf3de` | `8efa2641cb9f35a2` |
| `cache_454_German.json` | `14ee3fb4705afc3d` | `b3bb6af0161626ee` |

Full hashes of the replay are in `replay/texts.sha256`.

## Every JSON value
"Last digits" means equal within 1e-12 relative.

| File | Exact | Last digits | Moved |
|---|---:|---:|---:|
| `cache_452_Base.json` | 2,774 | 2 | 8 |
| `cache_452_German.json` | 3,437 | 2 | 8 |
| `cache_452_Italian.json` | 2,768 | 2 | 8 |
| `cache_453_German.json` | 3,440 | 2 | 8 |
| `cache_453_Italian.json` | 2,766 | 1 | 8 |
| `cache_454_German.json` | 3,447 | 0 | 8 |
| `cache_454_Italian.json` | 2,766 | 3 | 8 |
| `t452_scores.json` | 1,124 | 13 | 12 |

All 68 moved values are `drift` rho, or its A-B difference and band ratio. No `drift` p value changed.
`differences.csv` lists every value that is not exact, old and new.

## Numbers quoted in REPORT.md and F548
| Quantity | T452 quotes | Replay | Same |
|---|---|---|---|
| Latin words in stream | 60,010 | 60,010 | yes |
| verses in stream | 3672 | 3672 | yes |
| Latin function list, words (REPORT) | 190 | 190 | yes |
| Latin function tokens | 23,245 | 23,245 | yes |
| Italian f=1 content tokens replaced | 99.6% | 99.6% | yes |
| Italian verses with no content word | 14 | 14 | yes |
| Italian realized shares .25/.5/.75 | .248/.496/.745 | .248/.496/.745 | yes |
| German f=1 content tokens replaced | 100.0% | 100.0% | yes |
| German verses with no content word | 0 | 0 | yes |
| German realized shares .25/.5/.75 | .248/.498/.748 | .248/.498/.748 | yes |
| Voynich edge A / B | +.119 / +.225 | +.119 / +.225 | yes |
| Voynich R A / B | .08 / .14 | .08 / .14 | yes |
| Voynich halves A / B | +.189 / +.259 | +.189 / +.259 | yes |
| Voynich wordmi A / B | +.060 / +.082 | +.060 / +.082 | yes |
| Voynich Rlast A / B | .491 / .615 | .491 / .615 | yes |
| Voynich types A / B | 2,966 / 2,307 | 2,966 / 2,307 | yes |
| target traits in rank order | edge R halves wordmi Rlast types | edge R halves wordmi Rlast types | yes |
| Voynich A-B glyph-bigram JSD, bits | .094 | .094 | yes |
| Bible (A) vs Pliny (B) | 0 | 0 | yes |
| Pliny (A) vs Bible (B) | 4 | 4 | yes |
| traits of Pliny (A) vs Bible (B) | halves wordmi Rlast types | halves wordmi Rlast types | yes |
| mix pairs tried | 48 | 48 | yes |
| best mix pair | 4 | 4 | yes |
| seed 452: pairs scoring 4 | 3 | 3 | yes |
| seed 453: pairs scoring 4 | 4 | 4 | yes |
| seed 454: pairs scoring 4 | 3 | 3 | yes |
| seed 452: verdict | refuted | refuted | yes |
| seed 453: verdict | refuted | refuted | yes |
| seed 454: verdict | refuted | refuted | yes |
| seed 452: pairs scoring 4 | German .5 -> German 1; German .75 -> German 1; Italian .75 -> Italian 1 | German .5 -> German 1; German .75 -> German 1; Italian .75 -> Italian 1 | yes |
| seed 453: pair added | German .25 -> German 1 | German .25 -> German 1 | yes |
| traits of every seed-452 4-pair | halves wordmi Rlast types | halves wordmi Rlast types | yes |
| JSD range of the 4-pairs | .025-.054 | .025-.054 | yes |
| Timm, one text in both layouts | 0 | 0 | yes |
| best same-text pair | 2 | 2 | yes |
| mix pairs with JSD within 25% of Voynich / best | 9 / 3 | 9 / 3 | yes |
| specific to mixing | True | True | yes |
| types per 10k, B layout: German 1 / Italian 1 / Latin | 1,926 / 2,129 / 3,068 | 1,926 / 2,129 / 3,068 | yes |
| one text in both layouts: cases with edge or R not smaller in B | 0 | 0 | yes |
| mix pairs reproducing edge or R (F548: none makes B larger) | 0 | 3 | NO |

Mix pairs that reproduce edge or R: German .75 -> Latin R (seed 452); German .75 -> Latin R (seed 453); German .75 -> Latin R (seed 454)

## Why drift moves
`js()` at `scripts/t156_161.py:102` sums over `set(a) | set(b)`. Set order follows Python's hash seed,
so the last bit of each page-pair distance varies between processes. Spearman ranks then split ties
differently. `-I` ignores `PYTHONHASHSEED`, so every run draws a new seed.

`scripts/t1123_hashseed.py` tests this on the four Base texts:

Same hash seed twice gives the same values: True

| Text/layout | T452 rho | Replay rho | Min of 20 seeds | Max of 20 seeds | Distinct | Distinct with sorted keys (5 seeds) | p values seen |
|---|---:|---:|---:|---:|---:|---:|---|
| Voynich/A | 0.267479 | 0.267437 | 0.267401 | 0.267568 | 20 | 1 | 0.0050 |
| Voynich/B | 0.254466 | 0.254558 | 0.254469 | 0.254653 | 20 | 1 | 0.0050 |
| Bible/A | 0.182622 | 0.182634 | 0.182609 | 0.182654 | 20 | 1 | 0.0050 |
| Bible/B | 0.152978 | 0.152973 | 0.152935 | 0.153006 | 20 | 1 | 0.0050 |
| Pliny/A | 0.474858 | 0.473301 | 0.473657 | 0.474936 | 20 | 1 | 0.0050 |
| Pliny/B | 0.233746 | 0.233679 | 0.233268 | 0.233812 | 20 | 1 | 0.0050 |
| Timm/A | 0.088219 | 0.088200 | 0.088148 | 0.088238 | 20 | 1 | 0.0249 |
| Timm/B | 0.174076 | 0.173969 | 0.173952 | 0.174104 | 20 | 1 | 0.0050 |

![drift rho under 20 hash seeds](drift-seeds.svg)

Some T452 and replay values fall just outside the 20-seed range, as expected from a sample of 20.
`drift` ranks 10th of 12 traits, and only the top 6 are scored, so no score depends on it.

The bug is left in place. The fix would be this, and it would change logged `drift` values in their last
digits:

```diff
-    for k in set(a) | set(b):
+    for k in sorted(set(a) | set(b)):
```

## A claim in T452 that its own table contradicts
F548 (`findings.csv:549`) says "no source text, mix or layout makes B's larger" for edge MI and R.
`results/t452/REPORT.md:43` says both point the wrong way for every text, so mixing can score at most 4.

That holds for one text poured into both layouts. It does not hold across mix pairs. German .75 in A with
Latin in B reproduces R at all three seeds (`results/t452/t452.md:57` has it for seed 452).

| Seed | Pairs of 48 with edge MI larger in B | Largest | Pairs with R larger in B | Largest |
|---|---:|---:|---:|---:|
| 452 | 10 | +.014 | 10 | +.021 |
| 453 | 10 | +.017 | 11 | +.026 |
| 454 | 8 | +.014 | 7 | +.022 |

No pair reaches the .02 floor for edge MI. One pair per seed reaches it for R. The best pair still scores
4 at every seed, so T452's "refuted" stands. Its stated reason for the ceiling of 4 does not.

## Commands and exit codes
`bash scripts/t1123_run.sh` runs these with `nice -n 10 python3.14 -I -B -u`, 2 at a time (`run.log`):

| Job | Exit | Seconds |
|---|---:|---:|
| `controls` | 0 | 0 |
| `texts:Base 452` | 0 | 8 |
| `texts:Italian 452` | 0 | 9 |
| `texts:German 452` | 0 | 10 |
| `texts:Italian 453` | 0 | 9 |
| `texts:German 453` | 0 | 9 |
| `texts:Italian 454` | 0 | 9 |
| `texts:German 454` | 0 | 8 |
| `score` | 0 | 1 |
| `python3.14 -I -B scripts/t1123_compare.py` | 0 | |
| `python3.14 -I -B scripts/t1123_hashseed.py` | 0 | 40 |
| `python3.14 -I -B scripts/t1123_graph.py` | 0 | |

The table of pairs with edge MI or R larger in B was counted from T452's own caches:

```python
import json, itertools
from pathlib import Path
o = Path("results/t452")
base = json.loads((o / "cache_452_Base.json").read_text())
for s in (452, 453, 454):
    D = {"Latin": base["Bible"]}
    for v in ("Italian", "German"): D.update(json.loads((o / f"cache_{s}_{v}.json").read_text()))
    pairs = []
    for v in ("Italian", "German"):
        pairs += list(itertools.permutations(["Latin"] + [f"{v}_{f}" for f in ("0.25", "0.5", "0.75", "1")], 2))
    for f in ("0.25", "0.5", "0.75", "1"): pairs += [(f"Italian_{f}", f"German_{f}"), (f"German_{f}", f"Italian_{f}")]
    for k in ("edge", "R"):
        d = [D[y]["B"][k] - D[x]["A"][k] for x, y in pairs]
        print(s, k, sum(t > 0 for t in d), sum(t >= .02 for t in d), max(d))
```

## Setup
- Scripts: T452's `t452_mix.py` and `t452_score.py`, unchanged. No patched copy.
- Added: `scripts/t1123_run.sh`, `t1123_time.py`, `t1123_compare.py`, `t1123_hashseed.py`, `t1123_graph.py`.
- Data: `~/Source/voynich-research` and `~/Source/voynich-log/dl`.
- Solver: not called by T452, not built.
- Python 3.14.10 on macOS. T452 ran on a Linux sprite.
