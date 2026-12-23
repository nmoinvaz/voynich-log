# T1571 plan: independent recount of T117

Written and pushed before any count. Frozen once pushed; later changes go in README.md.

## Inputs read for the blind pass

- `results/t117_122.md`, `results/t095_100.md`, the T111 section of `results/t109_112.md`.
- Task rows T117, T111, T098, and (for definitions they point to) T045, T056, T095, T096, T106. Findings F114, F108, F095, F092, F102.
- `dl/cantus/README.md`. Issue #1174.
- Closing comments of #1102 (T1499) and #1125 (T1522), found by the issue search.
- Data: `dl/cantus/csv/chant.csv`, sha256 `9acc94cec70c61d594f89cb886084a572582959584f093a1ffa6b7c9dad7f828`.

Not opened before the counts are pushed: `t117_122.py`, `t095_100_battery.py`, any t111 script, `vx.py`,
their imports, and this runner's own T1498 notes.

Exposure: an earlier session of this runner was shown `t117_122.py` (closing comment of #1125).
This session has not opened it. Earlier sessions also read the t063, t054, t045, t184_192, t193_200,
T413e, T864, T681 and T283 code.

## Blind conventions (chosen here, not stated by the report or rows)

- Chant: a `chant.csv` row with non-empty `full_text_manuscript` and `volpiano`.
- Text words: split on whitespace. `|` is a barline. A word keeps its a-z letters, lowercased; a token
  with no letter is dropped.
- Melody words: the volpiano string split at runs of 3 or more hyphens. Notes are `a-h j-s`, `8`, `9`,
  lowercased. A part with no note is not a word.
- Aligned: as many text words as melody words. Word i of one is word i of the other.
- Barline break: a `|` in the text between two words. Staff break: a `7` in the volpiano between two words.
  No break: neither, and no volpiano `3`, `4` either.
- A pair is two adjacent words of one chant. Lyric pair: (last letter of u, first letter of v).
  Melody pair: (last note of u, first note of v).
- Excess = MI of the pair set minus its exact expectation under random pairing of the same margins
  (hypergeometric sum, no shuffle draws).
- Kept = excess of the break pairs / excess of an equal number of no-break pairs drawn without replacement.
  Reported as the mean and SD over 200 draws, `random.Random` seeds 0 to 199. The pair sets are the same
  for both layers.
- Variants counted beside it, never replacing it: barlines from volpiano `3`/`4`; chants without a `|`
  left out.

## Then

Push the blind counts. Read the reviewed code, adopt its convention for every unstated step, list each in
the unstated-steps table, and judge under it. A rule stated in the row or report is not unstated: if the
code departs from it, judge under the stated one and report both.

If the reviewed loader differs from the committed one, judge under the logged-era loader and report both.

## Deciding rows and tolerances

| Id | Value | Logged | Match |
|---|---|---:|---|
| D1 | aligned chants | 14,407 | exact |
| D2 | barline pairs (both layers) | 11,069 | exact |
| D3 | staff-break pairs (both layers) | 16,790 | exact |
| D4 | lyrics kept across barlines | 132% | draw-based |
| D5 | melody kept across barlines | 69% | draw-based |
| D6 | lyrics kept across staff breaks | 83% | draw-based |
| D7 | melody kept across staff breaks | 82% | draw-based |
| G1 | lyrics barline >= 60%: no difference (refuted); <= 50% and melody >= 60%: layers differ | refuted | judged on D4, D5 |

Draw-based: `|own - logged| <= 4 * sqrt(SE_target^2 + SE_own^2) + 0.5` points. SD is that of one draw
over the 200 seeds. `SE_own` is SD/sqrt(k) for my k = 200. `SE_target` is SD/sqrt(k_target), k_target the
draw count the reviewed code runs. Shuffle draws inside the target add their own SD, measured by replaying
its design over seeds. A share at 0 or 1 or at the floor takes the pooled form in the issue.
The gate is judged by the same rule: it follows if the value lies on the logged side of 60% within tolerance.

Set or dict order: the reviewed code, if replayed, runs under hash seeds 0 to 4 and is judged by the spread.

Verdict: supported if D1-D7 and G1 hold; refuted if one fails, with a concrete case; undecided if a check
cannot run.

## Run

Python 3.10 standard library, one process, below-normal priority. `scripts/t1571_*.py`, outputs in
`results/t1571/`. Two runs byte-identical.
