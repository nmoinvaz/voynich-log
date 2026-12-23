## T1564 plan: independent recount of T325 (#1167)

Written before any count. Two stages: a blind pass from the permitted reports, then a pass under
the reviewed code's conventions, read only after the blind counts are pushed.

### Sources read before this plan

results/t325.md, results/t323.md, the T325 and T323 task rows, F323. The headers of
dl/ivtff/ZL3b-n.txt and dl/pliny (SOURCE.md and tag names).

A search of findings.csv for `T325` also printed F325, F353, F366, F891, F1425 and F1447. F1425
(recount of T327) says T325's screen lets a line draw its own first word
(t325_oddity_screen.py:90), and that joining at `<~>` and leaving out fRos were unstated in T327.
F891 names a `T325.build` with line producers. None of this is used in the blind choices below.

### What is counted

For Voynich, Latin, planted, neg1, neg2, neg3 and linestyle, each in Currier A and B:

- the eight pairings and 41 pairing/feature rows of the report's relation table;
- per row: MI z (not for word or len-free `word -> word` rows), same count, same O/E and z;
- every odd cell: observed, expected, O/E, z;
- odd cells per text and language, the rhyme (words i, i+1, L L) and right margin (line ends,
  L L) same z, the two control gates and the call.

### Blind-pass parse steps

1. File dl/ivtff/ZL3b-n.txt. Loci of any P type. Language from `$L`, section from `$I`.
2. A paragraph starts at `<%>` and ends at `<$>`.
3. `<!...>` removed; `<->` and `<~>` split words; other `<...>` removed. `[a:b]` reads a. Braces
   removed, letters kept. `.` and `,` split words. Lower case. A word with anything but a-z
   (`?`, `@123;`) is dropped; its neighbors become adjacent. Empty lines are dropped.
4. Glyphs: cth, ckh, cph, cfh, ch, sh, else one letter. F first glyph, L last, len glyph count.
5. Latin: Pliny books 20-27, note, bibl and head elements removed, a-z words, lower case, poured
   into the Voynich line lengths from the first word, separately for A and B.

### Blind-pass pairings and nulls

- Horizontal: (word i, word i+k), k = 1, 2, 3. The second word is permuted within (paragraph,
  its place: first, middle or last; line class: first line of the paragraph or not).
- Lines j, j+1 of one paragraph: starts; ends; end and next start; word k and word k. Lines j,
  j+2: starts. The second word is permuted within (section, line index of the second line in its
  paragraph, last-line flag), plus the rank k for the same-rank pairing.
- No self pairs: a pair never draws the first word itself (horizontal) or a word of its own first
  line (vertical), where the stratum allows.
- 200 permutations. MI in bits, z against the null MI values. Expected is the null mean. A cell
  is odd if expected >= 5, |z| >= 4 and the observed count is outside every null value.

### Blind-pass controls

- planted: in each line, left to right, with probability .25 word i+1 is replaced by a random
  token of the language ending in word i's last glyph. Then for consecutive lines of a paragraph,
  where the two last words end alike, with probability .60 the lower one is replaced by a token
  ending otherwise.
- neg1, neg2, neg3: words shuffled within each paragraph, line lengths kept, three seeds.
- linestyle: words shuffled within each paragraph separately among first, middle and last places.

### Stage 2

Read scripts/t325_oddity_screen.py and its imports. Where it took a step the report and row leave
open or state loosely, take its convention, list it in unstated.csv with its effect, and judge the
numbers under it. If its loader as run on 2026-12-19 differs from the committed one, judge under
the old one and report both.

### Tolerances

n is the permutation count the code ran (200 assumed until read). SEs are computed for the target
from its printed value and for the recount from its own.

| value | rule |
|---|---|
| observed counts | exact |
| z, MI z | 4 sqrt(SE_t^2 + SE_o^2) + .05, SE = sqrt((1 + z^2/2) / n) |
| expected | same form, SE = sd / sqrt(n), sd from the recount's null; + half the last digit |
| O/E | same form, SE = (O/E) sd / (expected sqrt(n)); + .005 |
| odd-cell counts per text | 4 sqrt(2) SD, SD over five recount seeds of text and null draws |
| "up to 5.8" (linestyle max MI z) | as a z |

A cell listed by T325 but not odd in the recount, or odd in the recount but not listed, passes if
the recount's |z| is within the z tolerance of 4 (or of the null's edge). It fails otherwise.
No value here is a p or a share at 0 or 1.

A gate is judged the same way: it matches if the recount's gate outcome is the same, or if the
deciding value is within tolerance of the gate's bar.

### Decision

Deciding rows: every value in F323 and every value in results/t325.md (controls, relation table,
odd cells, summary counts), the two gates and the call. supported if all match and the gate
outcomes and control-failed call follow. refuted if one fails, with the case. undecided if a
check cannot run. Blind-pass values are reported beside them and do not decide.

### Runs

python3.14 -I -B, one process, nice -n 10. One text is timed first. If a full run would pass 1
hour, report the time before running it. The judged run is repeated and compared with cmp.

### Amendment, 2026-12-23

Made after the blind counts were pushed, after T325's code was read and after a replay with T325's
seeds had printed its odd-cell counts. Made before the run with own draws under its conventions.

- The z formula above holds the text fixed. Planted, neg1-3 and linestyle texts are drawn too, so
  for their values SE is the larger of the formula and the SD over seeds 0-4, for both runs.
- The judged run is the reviewed code's conventions with the recount's own draws, seed 0. Seeds
  0-4 give the SDs. The replay with T325's seeds is reported beside it and does not decide.
- O/E: both SEs use the recount's sd/expected, which the report does not print.
