# T1568 plan: recount of T095, T096, T098

Written before any count. Sources: results/t095_100.md, results/t056.md,
scripts/datatypes_screen_result.md, rows T003, T056, T095, T096, T098, and F092, F093,
F095. From the four barred scripts only the module docstrings were printed.

## What is counted

Chant.

- Read dl/cantus/csv/chant.csv. Take rows with a volpiano value.
- Pitch symbols are 8 9 a-h j-s. Liquescents (capitals, and ( ) for 8 9) map to the plain pitch.
  Every other character is dropped from a unit.
- Sung words split on 3 or more hyphens, syllables on 2 or more, neumes on 1 or more.
  Pieces with no pitch are not units.
- Between two units: a staff break if a 7 occurs, a barline if a 3 or 4 occurs.
- Keep chants with 8 or more sung words. Shuffle them with random.Random(seed), take chants
  until the sung words reach 30,000. Seed 1 is the main draw; seeds 2-20 give the spread.

Voynich.

- dl/ivtff/ZL3b-n.txt, loci whose type holds P, pages with $L=A or $L=B.
- Delete <...> comments (a <-> counts as a word break) and {...}. Take the first of [a:b].
  Delete @NNN; codes. Split on . and , and keep only a-z. Empty words are dropped.
- The committed loader (brace letters kept) is reported beside it.
- Pairs are adjacent words in a line. Line-break pairs are last word of a line and first word
  of the next line on the same page.

Context only: the five Bibles (first 30,000 words, lines of 8 words, pages of 30 lines) and
the Timm text in dl/timm_gen (its own lines, pages of 30 lines).

## Measures

- Edge MI: plug-in mutual information in bits of (last symbol of a unit, first symbol of the next).
- Excess: edge MI minus its mean over 200 shuffles of unit order inside the chant (Voynich and
  context texts: inside the page), keeping the line lengths.
- Within MI: the same MI over adjacent symbols inside units. R = excess / within MI.
- Break share: excess of the break pairs over excess of an equal number of randomly drawn
  no-break pairs. In both, the baseline permutes the second symbols among the set's own pairs,
  200 times.

## Tolerances

- Values set by the text alone (Voynich and context unit and pair counts, within MI): exact to
  the last printed digit.
- Draw-based values: 4 * sqrt(SE_target^2 + SE_own^2) plus half the last printed digit.
  SE = sqrt(SD_sample^2 + SD_shuffle^2 / n). SD_shuffle is the SD over my shuffles; n is the
  number of shuffles the target's code ran (read after my counts) and 200 for mine.
  SD_sample is the SD over sample seeds 1-20 (chant values), over 200 redraws of the no-break
  set (break shares), and 0 where nothing is sampled.
- Chant counts (chants, units, break pairs) depend on the sample: 4 * sqrt(2) * SD_sample + 0.5
  in the blind pass; exact if the target's sampling can be rebuilt under its convention.
- Unstated steps are then set to the reviewed code's convention, and the verdict is judged there.
  n and the sample SD are those of that convention.

## Deciding rows

- Chant, all three codings: unit count, excess, R, staff-break share, barline share.
- Chant sample size in chants, staff-break pair count, barline pair count.
- Voynich A and B: unit count, excess, R, line-break pair count, line-break share.
- Gates: T095 every chant coding above +0.452; T096 every chant R at or above 0.28;
  T098 sung-word staff-break share at or above 70%.
- Not deciding: within MI, the Bibles, the Timm text. Stream rho, near-variant excess and
  bunching belong to other tasks and are not counted.

## Rule

supported if every deciding value matches and the three gates and calls (all refuted) follow;
refuted if a deciding value fails, with the case named; undecided if a check cannot run.
