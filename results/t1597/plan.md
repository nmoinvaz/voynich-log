# T1597 plan: recount T123 (issue #1200)

Frozen before any count. Rule: the #1200 body. Target: the T123 table in results/t123_126.md and F120.

## Exposure

- Read for this plan: results/t123_126.md, results/t117_122.md, the T117, T123 and T111 rows, F114, F120, the Cantus README, genre.csv and a format peek at chant.csv (6 chants, character counts).
- t7r records that this runner read t117_122.py earlier. The session was cleared and no memory note holds T117 or Cantus conventions. The alignment is still counted as not blind.
- The memory note on T119 gives `mx.retention`: across pairs at breaks, within pairs sampled to equal size (seed 1), MI minus the mean of 5 second-member shuffles (seeds 0-4). The coupling estimator is not blind.
- t123_126.py, t117_122.py, vx.py and their imports stay closed until the blind counts are pushed.

## Blind conventions

- B1 rows: chant.csv rows with non-empty full_text_manuscript and volpiano.
- B2 text: split on whitespace; `|` is a barline; a word is a token's a-z letters after lowercasing; tokens with none are dropped.
- B3 melody: words split at `---`; a group of 3 or 4 is a barline, not a word.
- B4 aligned: the text word count equals the melody word count.
- B5 pairs: adjacent words of one chant; across = a `|` between them; x = last letter of the first, y = first letter of the second.
- B6 excess: MI minus the mean over 5 shuffles of y (seeds 0-4).
- B7 kept: excess(across) / excess(within sampled to the across size, seed 1), per genre.
- B8 genres: genre_h, genre_a, genre_r exactly.
- B9 hymns: n/a is taken as printed for the call; the blind pass also prints the ratio. The threshold comes from the code.
- Anchor, not deciding: all-genre aligned chants and barline pairs against T117's 14,407 and 11,069.

Unstated steps then take the reviewed code's convention. Each is listed in the README table with its effect.

## Deciding values and tolerances

Exact:
- chants: 85, 6,965, 2,275
- barline pairs: 7, 5,547, 1,850
- hymn kept: n/a, by the code's rule, with the same pair count

Draw-based:
- antiphon kept 234% and responsory kept 180%.
- Own value: mean of 200 replicates of the estimator, each with the target's draw counts (one subsample, its number of shuffles) and its own seeds.
- SE_target = the SD over replicates (one target draw set). SE_own = SD / sqrt(200).
- Match if |own - target| <= 4*sqrt(SE_target^2 + SE_own^2) + 0.5 point.
- Also reported, not deciding: the replay with the target's own seeds, and the 2.5 and 97.5 percentiles of the replicates.

Call: undecided follows if the hymn arm is n/a. "Lyrics do not reset at barlines" follows if antiphon and responsory kept are both at least 80% (the row's antiphon bar).
T123 has no control gate.

Hash seeds: if any value depends on set or dict order, run seeds 0-4 and judge by the spread.

Verdict: supported if every deciding value matches and the call follows; refuted if one fails, with a concrete case; undecided if a check cannot run.

## Run

- Python 3.10.0 standard library, one process, below-normal priority. No solver use.
- Two runs byte-identical. checks.csv gives every failing case as file:line.
