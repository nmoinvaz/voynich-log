# T898 · Do label words carry more unreadable marks?

[Issue 501](https://github.com/nmoinvaz/voynich-log/issues/501). Base 36aed352.
F929 compares coverage and word division. F609 mentions ring exclusions. F963
examines parser behavior. None tests explicit marks against running words on a page.

Use T442 with fRos admitted. For each reading use all L tokens versus P tokens
on all pages, including singleton words. Treat commas and both drawing marks as
boundaries. Keep only [a-z?]+. A token containing one or more ? is flagged once.
Hold page and glyph count, including each ? as one unit alongside vx.glyphs.
The initial margin pilot omitted ? from length. The corrected margins were frozen
before submitting the proposal. Check T883's fRos inventory, compounds, multiple ?,
a forced label mark and reversal, and a dropped-mark mutation.

### Controls and analysis

Freeze margins only before scoring. A stratum contributes to the test when both groups
occur and flags vary. Else the target flag count is fixed. Show full and informative
coverage separately. Sum flagged targets in informative strata. Given a targets, b controls
and d flags, weight x flagged targets by choose(a,x) times choose(b,d−x). Convolve across
strata with T862. Use the inclusive upper tail at p ≤ .05. Report the Mantel–Haenszel
odds ratio as a companion measure. Exchangeability within each stratum is an assumption.

Require exhaustive agreement on a toy and a failing mutation. Match the margin hashes
from the power pilot. Use a single Random(898) stream, ZL then IT, odds 1 then 4 within
each frame. Sample 200 counts per arm directly from the conditional distribution tilted
by odds raised to the count. Exact null rejection must be ≤ .05 with ≤ 16 simulated calls.
Exact power at 4× must be ≥ .80 with ≥ 160 calls. Both frames must pass. On failure
report control-failed and stop. Commit passing controls before observed scores. Verify
saved tables byte for byte.

Supported if both readings meet the upper-tail threshold, refuted at fourfold odds
if neither does, undecided otherwise. Report fRos removed and independently check
that this matches T442's native numeric pages. The outcome concerns explicit
transcriber marks. It cannot establish physical damage.
