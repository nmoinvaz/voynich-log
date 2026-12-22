# T646 · Which structure items hold in the independent transcription? (#255)

**Verdict: in doubt, by the fixed rule.** 38 of 42 testable rows replicate in GC2a (90%), above the 80% bar. One row
contradicts, and the rule gives "in doubt" for any contradiction.

The contradicting row is 7b, that neighboring endings do not agree. An exploratory check puts it on the reader's spaces, not
on the glyphs. The other 41 testable rows are on the same side in GC2a as in ZL.

| Call | Rows |
|---|---:|
| replicates | 38 |
| weaker | 3 (1b, 1f, 9b) |
| contradicts | 1 (7b) |
| not testable, a required control fails on GC's lines | 2 (4a, 11a) |
| covered by T651 or T660, not scored here | 3 (L2-L4) |

[Every row: ZL value, GC2a value, bar, call](table.md) · [Plan](plan.md) · [ZL controls](controls.md) · [Exploratory](exploratory.md)

## The rows that do not replicate

| Row | Claim | ZL | GC2a | Bar | Call |
|---|---|---|---|---|---|
| 7b | no agreement between neighboring endings | .049 undecided / .048 copy-driven | .078 agreement-like / .069 undecided | neither layout agreement-like | contradicts |
| 1b | about one glyph adapts at each end | a2b1 / a1b1 | a1b0 / a1b0 | best cut takes one or more glyphs off both ends | weaker |
| 1f | neighbors set the switches | 10 of 10 | 9 of 10; `a`/`o` in A has z 3.8 | context z >= 4 in all ten | weaker |
| 9b | the plume ties to nearby plumes | z 5.11 | z 4.96 | z >= 5 | weaker |
| 4a | the junction stops at the line break | z -1.2 | z -.2, but the planted Latin gives 2.3 | plant z >= 3 | not testable |
| 11a | breaks ignore the next word | G -.115 | 4 of 5 greedy pours found | 5 of 5 | not testable |

1f and 9b miss by a hair. 4a's plant is marginal everywhere: 3.8 on ZL's lines, and just short of 3 on IT2a's, where it failed
too. 11a drops lines with an unreadable token, which leaves 1,909 pairs against ZL's 2,273, and Timm's pour falls short.

## Exploratory: why 7b and 1b moved

Written after the scores. It changes no call.

**7b.** T369's ratio R in GC2a is .078 (A) and .069 (B), against ZL's .049 and .049 over ten seeds.

| Lines | ZL R, A / B | GC2a R, A / B | Difference, z |
|---|---|---|---|
| same number of words in both (2,252) | .037 / .049 | .048 / .052 | .6 / .6 |
| another number (1,867) | .044 / .042 | .099 / .074 | 2.1 / 6.4 |

Where the two readers divide the line alike, GC2a gives ZL's answer. The extra link comes from lines they divide differently.
GC2a's A value also has a jackknife SE of .016, so it is 1.0 SE above the line for "agreement-like" (.062). The issue asks for
the other side at p < .05. My plan took the script's opposite verdict as enough, and I keep that call. Read by the issue's
words alone, 7b would be "weaker" and the structure would stand.

**1b.** T225 has no error bar. One glyph off the end changes the link by +.023 and +.004 in ZL and -.008 and -.005 in GC2a,
all within one jackknife SE. The first glyph adapts in all three readings. That the last glyph adapts too was never resolved
by this grid, in ZL either.

## Checks

- ZL through the wrapper returns every published value, row for row. The only differing rows are a control plant of T419b
  that depends on Python's hash seed.
- The scorer holds the bars and was committed before any GC2a score. It gives "replicates" for all 44 rows on ZL. Two fixes
  came after: 9b is read unrounded, which turned a pass into a miss, and 11a's failed control is reported instead of
  raising an error.
- Three rows were taken out before any GC2a score, when T651 and T660 took them over.
- `t646_score.py` on the committed `zl/` and `gc/` folders returns `table.md` exactly.

## Limits

- All readers saw the same pages. This rules out the reader as the source of an item, not chance in the pages.
- T442's conversion was learned by aligning GC with ZL and IT2a. Its paragraph marks and page headers are the editor's.
- Rows from one script are not independent. Counted by finding, 32 of 36 replicate. Counted by numbered item
  (the line starts as a twelfth), 9 of 12 have every testable row replicate. With the four quoted rows that met a bar in GC2a
  (line starts, unlike openings, T439e, T651) it is 42 of 46. The verdict is "in doubt" each way.
- GC marks no drawing gaps, so the plant-stem parts of items 4 and 8 stay untested outside ZL and IT2a.

## Commands

From the repository root, with `ARGS` = the archive, the Bibles, `scripts` and `dl`:

```sh
uv run --no-project --with numpy python -I -B scripts/t646_run.py ARGS OUT/zl ZL t219 t225 ...
uv run --no-project --with numpy python -I -B scripts/t646_run.py ARGS OUT/gc GC t219 t225 ...
python3 -I -B scripts/t646_check.py OUT/zl controls.md
python3 -I -B scripts/t646_score.py OUT/zl OUT/gc scores.md scores.json
uv run --no-project --with numpy python -I -B scripts/t646_explore.py ARGS
```

T630 on GC reads the ZL run's `repro.json`, so run ZL first. On a loaded machine ZL took 73 minutes and GC 30.
