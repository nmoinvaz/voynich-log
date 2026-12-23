# T1265 · Recount of T619 (written before any count)

Sources read before counting: results/t619/{README,plan,t619}.md, finding F689 and issue #868.
Data: ~/Source/voynich-log/dl/ivtff/{ZL3b-n,IT2a-n}.txt. Python standard library, one process.

## Parse

1. A line is one IVTFF locus. Keep paragraph loci only (locus type starting with P).
2. Page is the folio name. Section is the page variable $L (Currier A or B; missing is its own class).
3. Markup: [a:b] takes the first reading; braces are dropped and their content kept; <%>, <$> and
   <!...> comments are dropped; <-> and <~> are breaks that are not ordinary spaces.
4. '.' is an ordinary space. ',' and drawing breaks separate words but carry no successor link.
5. A word is retained only if it is all lowercase a-z. Others (?, @NNN;, apostrophes) are skipped.
6. The successor is the next retained word on the line, reached across ordinary spaces only.
7. A slot is each occurrence of ch or sh in a retained word that has a successor. The mark is sh or
   ch. The frame is the word with that slot masked; other slots keep their spelling.
8. The next word is marked when it starts with q.
9. Line q share is the exact fraction of retained words on the line that start with q.
10. Inference rows use words with exactly one slot. The reference row (Frame) uses all slots.

## Statistic

Groups: frame; frame+section; frame+section+q share; frame+page+q share. A group with a sh and b ch
slots, both above zero, has weight ab/(a+b). Gap = weighted mean of (next-q share after sh) minus
(after ch). Mixed slots and groups count every group with both marks, including zero-variance ones.
Null SD = sqrt(sum of ab q (n-q) / (n^2 (n-1))) / sum of ab/n. z = gap / SD.

## Controls

Per transcription, on single-slot records: shuffle marks within frame+section; then two plants on
that shuffle. Pair: each ch before a q word becomes sh with probability .35. Register: each ch on a
line with q share >= 1/5 becomes sh with probability .65. Pass: pair, adjusted z >= 3; register,
unadjusted z >= 3 and adjusted |z| < 3; shuffled, adjusted |z| < 3. Adjusted is frame+section+q,
unadjusted frame+section. N = 400 draws, random.Random(1265), one generator per transcription.

## Tolerances

- Slot counts, group counts, gaps: equal at the printed precision (3 decimals; 1 in F689).
- SD and z as deterministic formula values: equal at the printed precision.
- z as a matched-null value: D = 20000 draws of the marks permuted within group (seed 1265),
  z_mc = (gap - mean of draws) / SD of draws. Pass if |T619 z - z_mc| <= 3 sqrt((1 + z_mc^2/2)/D).
- Control counts out of 20: p = (k+1)/(N+2) from k passes in my N draws. Pass if
  |T619 count - 20p| <= 3 sqrt(20 p (1-p) (1 + 20/N)).
- Text values ("about eight", ".115", ".112", "within 0.001"): rounding of the recomputed value.

## Decision

supported: all counts and gaps match and every draw-based value is within tolerance.
refuted: a value fails under the judged reading, with the concrete case.
undecided: a check cannot run.

Steps T619's plan leaves open are read from T619's and T383's code only after these counts are
committed and pushed. They go to unstated.csv, and the numbers are judged under the code's convention.
Both runs must be byte-identical.
