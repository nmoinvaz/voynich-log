# T897 · Do readers disagree more often at the right margin?

[Issue 500](https://github.com/nmoinvaz/voynich-log/issues/500). Base 2f79a533.
F766 concerns spaces in a different pair of files. F732, F734 and F738 concern
particular glyphs. F926 and F934 address lines and spans. None supplies this contrast.

Use T847's T709 parent. Check source hashes and all 1,960 keys. Require three or
more slots and entirely readable ZL and IT words. Keep lines with different glyph
streams. Use T442 with both drawing marks as boundaries. Flag unequal word strings
at matching indices. Compare last to internal words. Exclude first words. Stratify by
page, exact atomic glyph count, T745 right class of first glyph and left class of last
glyph. Use ZL features for the decision. Use IT features on the same pairs beside.
Repeat descriptively for first versus internal, for last on T653's subset and for
last without T847's balanced shifts. Check self-copies, planted end changes and a
wrong-end mutation.

### Controls and analysis

Freeze margins only before scoring. A stratum contributes to the test when both groups
occur and flags vary. Else the target flag count is fixed. Show full and informative
coverage separately. Sum flagged targets in informative strata. Given a targets, b controls
and d flags, weight x flagged targets by choose(a,x) times choose(b,d−x). Convolve across
strata with T862. Use the inclusive upper tail at p ≤ .05. Report the Mantel–Haenszel
odds ratio as a companion measure. Exchangeability within each stratum is an assumption.

Require exhaustive agreement on a toy and a failing mutation. Match the margin hashes
from the power pilot. Use a single Random(897) stream, ZL then IT, odds 1 then 2 within
each frame. Sample 200 counts per arm directly from the conditional distribution tilted
by odds raised to the count. Exact null rejection must be ≤ .05 with ≤ 16 simulated calls.
Exact power at 2× must be ≥ .80 with ≥ 160 calls. Both frames must pass. On failure
report control-failed and stop. Commit passing controls before observed scores. Verify
saved tables byte for byte.

Supported if the ZL feature test passes the upper-tail threshold. Otherwise refuted
at the gated size of doubled odds. IT conditioning is a sensitivity on the same slots.
The study measures transcription differences. Physical cramping is one possible cause.
