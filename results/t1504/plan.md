# T1504 plan: recount of T627 (written before any count)

Question: can a label test see an `o` planted before ordinary words. Nothing is read or decoded, and no label word is
tested for found or not found.

## Read before the blind pass

Reports, plans, JSON and logs in results/t627, t613, t604, t599 (run.log and controls.json included), the T627, T613,
T604, T599 and T1504 rows, finding F703, and only the opening docstrings of the five forbidden scripts. The docstrings add
no step. No code.

## Count

1. Label and running-text sets: label tokens, pool tokens, running o-word tokens, share of them with an established
   remainder, label o-word tokens, label o one-off types (counts only for labels).
2. Null one-off o-words per 964-token sample and their established share.
3. Power: `o` planted on 30% of a 964-token sample, 20 trials, both sets, p < .01; then 35% to 100% in steps of 5%.
4. Calibration: 1,000 checks per set, p < .05.

## Parse

- dl/ivtff ZL3b-n.txt. Locus lines `<page.n,xTT...>`; TT starting `P` is running text, `L` is a label.
- Delete `<!...>`, `<%>`, `<$>` and other tags; `<->` and `<~>` split words; `[a:b]` takes `a`; commas join; `.` splits.
- `{...}`: two loaders. `old` deletes braces and the letters inside; `committed` deletes only the braces.
- A word with any character outside a-z is unreadable. Running text drops that word; a label locus with one is dropped whole.
- Glyphs: `cth ckh cph cfh ch sh` are one glyph each; every other letter is one glyph.
- o-word: first glyph `o`, two glyphs or more. Established: remainder of 3 or more glyphs seen 5 or more times.
- Cells: whole-word glyph length binned 2..9; all second-glyph classes pooled. Empty cell: rate over all lengths.
- Token null: all running o-word tokens, whole pool. One-off null: 1,000 samples of 964 tokens without replacement, o-word
  types seen once in the sample, pooled; count in pool minus sample. A null draw is Binomial(k, rate) per cell. 1,000 draws.
  p = (1 + draws >= share) / 1,001; difference = share minus null median.
- Planted trial: sample 964 tokens; choose round(share * 964) tokens without replacement among those whose `o`+word is not in
  the pool; prefix `o`. Too few in any trial: share infeasible. Found uses pool minus the unplanted sample, in both sets.
- Calibration, tokens: one shuffle of running o-word tokens, two halves; 1,000 checks each draw (label o-token count) tokens
  from half A without replacement, null rates from half B. One-offs: 1,000 fresh samples against the one-off null.
- Seeds: null samples Random(627), null draws Random(6270), halves Random(6271), fresh samples Random(6272), trial i
  Random(6273+i).

## Tolerances

- Exact (at printed precision): set sizes (964, 32280, 6862, 513, 323), established share 54.1%, needed counts, trial and
  check totals.
- Counts out of 20 or 1,000: |T - R| <= 4 * n * sqrt(SE_T^2 + SE_R^2) + 0.5, SE = sqrt(p(1-p)/n). If either p is 0 or 1,
  both SE from pbar = (hits_T + hits_R + 1)/(n_T + n_R + 2). Same for any p value, n = 1,000 draws, half a last digit added.
- Means over samples or trials (95.0, 33.2%, 95.668, mean differences, mean n): 4 * sqrt(SE_T^2 + SE_R^2) + half a last
  printed digit; SE = sd/sqrt(number of samples or trials); SE_T from the target's per-trial values where its JSON has
  them, else SE_T = SE_R.
- Infeasible rows: match if the same shares are infeasible. A share at the edge is reported if it differs.
- Smallest share reaching 18 of 20 in both (55%): match if equal; if not, match only if every count at the shares from the
  smaller to the larger of the two values is within tolerance.
- Text claims ("about half", "about as often"): reported, not deciding.

Once the target code is read, the draw counts it ran are used.

## Rows that decide

Set sizes; established share 54.1%; power counts 12 and 20 at 30%; sweep counts 35% to 60%; infeasibility 65% to 100%;
smallest share 55%; calibration counts 41 and 23; each gate outcome (power fails, both calibrations pass); the call
(control-failed, labels not scored). All other numbers are compared and reported.

## Decision

Supported if every deciding row matches and the gate outcomes and call follow. Refuted if one fails, with the case.
Undecided if a check cannot run. Judged under the `old` loader if the logged values need it, and under the target's
convention for each unstated step; the other values are shown beside.
