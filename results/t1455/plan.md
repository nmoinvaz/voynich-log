# T1455 · Recto and verso paragraph openings

Base `71b5a59f5d1cccc3e599dd960a9b57fcec4f3011`. Before counting
use only #1058, results/t418a/t418a.md, results/t418f/t418f.md,
tasks.csv:419 and findings.csv:449,451. Push the plan first.
Commit toy checks before scoring. Commit the blind results before
reading either script or dependencies. Test controls before
interpreting any manuscript comparison. Keep failures visible.

## Deciding rows

All measurements in the frozen report tables below decide. Include
the exploratory and descriptive rows and all side by half cells.
Check control counts, mean differences and mean additions, the
reported settings, control outcomes and calls. Check each repeated
p and upper bound in the decision lines. Also check both findings'
numerical restatements below. Later corrections and citations in the
caveat columns are outside the T418 measurements. Control effects
of .011 denote a target. Compare measured additions separately.

## T418a: recto versus verso page heads (A by the rule; B exploratory)
| Control (A, Latin in the ZL lines, 20 pours) | Leaves | Result | Bar |
|---|---:|---|---|
| Negative: no plant | 54 | false alarms 2/20 (p <= .05); mean dbar +0.0010 | at most 3 |
| Positive: recto heads +0.011 (q 0.08, mean added +0.0114) | 54 | detected 12/20 (p <= .05) | at least 10 |

Controls pass.


| Text | Layout | Leaves | Recto head p/f | Verso head p/f | dbar | 95% CI | p (rectos ahead) |
|---|---|---:|---:|---:|---:|---|---:|
| Voynich ZL | A | 54 | 0.062 | 0.063 | -0.0008 | -0.0177 to +0.0155 | 0.5358 |
| Voynich ZL | B (exploratory) | 36 | 0.068 | 0.055 | +0.0122 | -0.0027 to +0.0267 | 0.0566 |
| Voynich IT2a | A | 54 | 0.063 | 0.063 | -0.0003 | -0.0163 to +0.0149 | 0.5158 |
| Voynich IT2a | B (exploratory) | 36 | 0.070 | 0.056 | +0.0142 | -0.0013 to +0.0292 | 0.0374 |

- A: p ZL 0.5358, IT2a 0.5158; CI upper ZL +0.0155, IT2a +0.0149 (bar 0.011): undecided.

| Text | Layout | Half | Recto heads (n) | Verso heads (n) |
|---|---|---|---|---|
| Voynich ZL | A | outer half a-f | 0.062 (27) | 0.069 (27) |
| Voynich ZL | A | inner half u-z | 0.060 (30) | 0.057 (30) |
| Voynich ZL | B | outer half a-f | 0.069 (21) | 0.059 (18) |
| Voynich ZL | B | inner half u-z | 0.062 (20) | 0.055 (23) |
| Voynich IT2a | A | outer half a-f | 0.062 (27) | 0.070 (27) |
| Voynich IT2a | A | inner half u-z | 0.061 (30) | 0.056 (30) |
| Voynich IT2a | B | outer half a-f | 0.070 (21) | 0.059 (18) |
| Voynich IT2a | B | inner half u-z | 0.065 (20) | 0.056 (23) |

## T418f: does B's recto lead reach the later paragraph heads?
| Control (B, Latin in the ZL lines, 20 pours) | Leaves | Result | Bar |
|---|---:|---|---|
| Negative: no plant | 29 | false alarms 1/20 (p <= .05); mean dbar +0.0004 | at most 3 |
| Positive: recto later heads +0.011 (q 0.1, mean added +0.0138) | 29 | detected 19/20 (p <= .05) | at least 10 |

Controls pass.


| Text | Layout | Leaves | Recto later heads p/f | Verso later heads p/f | dbar | 95% CI | p (rectos ahead) |
|---|---|---:|---:|---:|---:|---|---:|
| Voynich ZL | B | 29 | 0.041 | 0.043 | -0.0019 | -0.0128 to +0.0077 | 0.6158 |
| Voynich ZL | A (descriptive) | 30 | 0.049 | 0.044 | +0.0051 | -0.0085 to +0.0174 | 0.2302 |
| Voynich IT2a | B | 30 | 0.042 | 0.043 | -0.0010 | -0.0108 to +0.0075 | 0.5656 |
| Voynich IT2a | A (descriptive) | 30 | 0.049 | 0.043 | +0.0067 | -0.0062 to +0.0190 | 0.1584 |

- B: p ZL 0.6158, IT2a 0.5656; CI upper ZL +0.0077, IT2a +0.0075 (bar 0.011): refuted (the recto lead does not reach later heads).

## Ledger targets

| Row | Field | ZL | IT2a |
|---|---|---:|---:|
| F448 prose | A recto, verso | .062, .063 | |
| F448 prose | A difference | −.0008 | −.0003 |
| F448 prose | A interval | −.018 to +.016 | |
| F448 prose | A p | .54 | .52 |
| F448 prose | A leaves | 54 | 54 |
| F448 prose | B difference | +.012 | +.014 |
| F448 prose | B p | .057 | .037 |
| F448 evidence | A recto, verso | .062, .063 | .063, .063 |
| F448 evidence | upper vs .011 | .0155 | .0149 |
| F448 evidence | B difference | +.012 | +.014 |
| F450 prose | B recto, verso | .041, .043 | .042, .043 |
| F450 prose | B difference | −.0019 | −.0010 |
| F450 prose | B upper vs .011 | .008 | |
| F450 prose | B p | .62 | .57 |
| F450 evidence | B recto, verso | .041, .043 | .042, .043 |
| F450 evidence | B p | .62 | .57 |

| Row | False alarms | Detected | Control | Call |
|---|---:|---:|---|---|
| F448 | 2/20 | 12/20 | pass | undecided |
| F450 | 1/20 | 19/20 | pass | refuted |

## Blind reconstruction

* Read DATA/ivtff/ZL3b-n.txt and IT2a in file order, using ZL
  header language and $F codes for both readings. Retain numeric
  folio panels and nonempty P lines. Take first bracket alternatives,
  keep braced letters, remove comments, split on dots, uncertain
  commas and drawing gaps, reject words outside lowercase letters.
  Treat cth, ckh, cph, cfh, ch and sh as individual glyphs before
  single letters. Start paragraphs at page changes, @ or <%>.
* For T418a take the first line of the first paragraph if that
  paragraph has at least two lines. For T418f skip the first
  paragraph and take the first line of each remaining paragraph
  with two or more lines. Initially count glyphs containing p or f
  divided by glyph count. Average later head shares equally per side.
  Pair by folio number within A or B, pooling eligible panels by
  side provisionally. Quire halves initially use all eligible pages
  by side and $F letter, independent of pairing.
* Take the mean of recto minus verso across complete leaves. Use
  10000 independent fair sign flips of the leaf differences per
  test with inclusive upper tail and plus one on hits and draws.
  Use 5000 bootstrap samples of whole leaves with replacement and
  nearest-rank .025 and .975 mean quantiles. Start with seed 1455.
* The reports leave the Latin source, pouring and planting details
  open. Use available local Latin prose, initially the Latin Bible,
  in circular order from random starts. Fill ZL lines by word count.
  Use Latin letters p and f. On selected recto heads independently
  give each word probability q of replacing its first letter by p.
  Use the same 20 pours for the two control arms per test and
  record unplanted mean differences, paired additions and detection
  counts. If a specific source is unavailable, name the substitution
  and do not judge under it. Restore the reviewed rules, source,
  seeds, head construction, pairing, tail, interval and actual draw
  counts after the blind commit. Compare retained and deleted brace
  contents. Judge under the logged reading if required.
* A control passes with at most three false alarms and at least ten
  detections at p <= .05. On failure report control-failed first.
  Provisionally support a recto lead if both one-sided p values
  are <= .05. Refute if both upper ends are below .011. Otherwise
  undecided. Use the original decision order and thresholds on
  review. A page heads decide T418a, B later heads decide T418f.
  The issue summary reverses the A upper-bound inequality. The
  reports and F448 give bounds above the bar.

## Precision and decisions

* Counts, calls, control outcomes and settings exact except for
  simulated detection counts. Deterministic shares, mean differences
  and printed control means must match at their last printed digit.
  Half units .0005 at three places and .00005 at four.
* For p, interval ends and control detection counts allow the half
  unit plus 4 hypot(SE_target, SE_own). Half units are .005, .0005
  and .00005 at two, three and four places. For counts use .5
  detection and express SE in counts by multiplying the proportion
  SE by the number of pours. Use actual reviewed draw counts.
  Unless reported take SE_target = SE_own sqrt(n_own/n_target) on
  the share or statistic scale. Use sqrt(p(1−p)/n) for p or shares.
  For a boundary of 0, 1 or 1/(n+1) in either run use
  q = (hits_target + hits_own + 1)/(n_target + n_own + 2)
  and sqrt(q(1−q)/n) per run, inferring nearest hits from the
  estimator if necessary. Estimate interval-end Monte Carlo SE
  by splitting the resampled means into 20 equal batches and
  taking the sample SD of corresponding quantiles over sqrt(20).
* Support the recount only if all deciding values match, both
  controls pass and both calls follow. Refute on a deciding
  mismatch with a concrete case. Undecided if a required check
  cannot run. Require passing toys, failing mutations and
  byte-identical reruns.
