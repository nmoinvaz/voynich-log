# T1442 plan: recount of T125 and T126

Written before any count. Conventions below are for the blind pass. A step the sources leave open
is later judged under the reviewed code's convention and listed in `unstated.csv`.

## Read before counting

- Named sources: T125 and T126 sections of `results/t123_126.md`, the T125 and T126 task rows,
  F122, F123, and for the coupling measure the T118 report section (T125's parent).
- Also seen: the T118 row, neighboring task rows and findings from a search for the measure's
  definition (F110-F121 among them), the head of `results/t081.md`, the head of `README.md`,
  and the head of the research repository's `2026-12-14-herbier-en-vers/verse.py` (to find the
  verse data).
- Read in earlier tasks: t201_205.py, t156_161.py, t162_169.py, t184_192.py, t177_183.py,
  t193_200.py, t062_burst.py, t252_joins.py, t342_near_repeats.py, t057_edge_cells.py,
  t045_separators.py, vx.py and T142's and T146's scripts. None is T125's or T126's script.
  The parse here is written fresh.
- Not opened: t123_126.py, t117_122.py, their imports, T125 logs.

## Environment

`python3.14 -I -B`, standard library, one process, `nice -n 10`, on this Mac. The issue names
Python 3.10 on another machine; the coordinator moved the run here.

## Parse steps

- Macer: `research/2026-11-18-opcheor-paralleles/latin/` in voynich-research. Each row of
  `vers.tsv` is a line; its words are `corpus.json[titre][first-1:last]`. Page = notice.
- Dante: `dl/verse/dante.txt` between the Gutenberg START and END marks. A canto starts at a
  `<cantica> • Canto <numeral>` line. Lines are the non-blank lines after it, minus the all-caps
  cantica titles. Words are lowercase runs of letters (an apostrophe splits). Page = canto.
- Latin hymns: `dl/verse/hymni.html`. A hymn starts at an `<A name=...>` anchor; its text is
  between the next `<UL>` and `</UL>`. Lines split at `<BR>`, tags removed, entities decoded,
  words as for Dante. Empty lines dropped. Page = hymn.
- Voynich: `dl/ivtff/ZL3b-n.txt`, loci of type P, `$L=A` and `$L=B`. Comments removed, `<->` and
  `<~>` break words, `[a:b]` takes `a`, `.` and `,` break words, `@NNN;` is one glyph,
  apostrophes dropped, `?` kept. A locus is a line. Page = folio page.
  Two loaders: `{...}` letters kept (current) and deleted (as when T125 was logged).

## T125 counts

- Gap `i` (0-based) of a line with `n >= 2` words has position `(i + 0.5) / (n - 1)`;
  bin = `floor(5 * position)`. No position falls on a bin edge.
- Pair = (last glyph of word `i`, first glyph of word `i+1`). Glyph = one letter, or one EVA
  character.
- Excess = mutual information (bits) of the pairs minus its mean over 200 draws that shuffle the
  words within each page, keeping line lengths.
- Kept in bin = excess of the bin / excess of all within-line pairs ("the line mean").
- Counts per bin, per text (Voynich A, B, Macer, Dante).

## T126 counts

- Share = adjacent line pairs within a page with the same first word / adjacent line pairs.
- 200 draws shuffle the line order within each page. Shuffled = mean share; ratio = real /
  shuffled; p = (1 + draws with share >= real) / 201.

## Tolerances

- Exact (no draws): bin counts, T126 real shares. Must match to the last printed digit.
- Draw-based: within `4 * sqrt(SE_target^2 + SE_own^2)` plus half the last printed digit.
  `SE_target = SE_own * sqrt(200 / target draws)`, with the target's draw count read from its
  code after the blind pass.
  - Kept: `SE_own = sd(M_bin - kept * M_all) / (excess_all * sqrt(200))`, `M` being the MI of one
    draw. Half digit 0.5 points.
  - Shuffled share: `SE_own = sd(share) / sqrt(200)`. Half digit 0.05 points.
  - Ratio: `SE_own = ratio * SE_shuffled / shuffled`. Half digit 0.005.
  - p: `SE = sqrt(p (1 - p) / 200)`; at 0, 1 or the floor 1/201 in either run, both SEs come from
    `pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2)`. Half digit 0.0005.
- F122's range "82-118%": each end takes the tolerance of the bin that supplies it.

## Deciding rows and rule

Every number in the two report tables, F122 and F123 decides, plus the calls:

- T125: Macer control passes only if some bin is <= 60%. Failing it means control-failed.
- T126: hymn control passes only if ratio >= 1.5 with p < .01. Failing it means control-failed.

supported: every deciding value matches and the calls follow. refuted: one fails under the
reviewed code's convention, with a concrete case. undecided: a check cannot run.

## Changes before the counts were committed

A two-draw trial run showed two faults in the parse above. Both are fixed from the data files
alone, and both were made after seeing the trial's counts and real shares.

- Dante: the text after the last verse holds a transcriber's character table (25 lines). Lines now
  stop at its `- - -` rule, giving the poem's 14,233 verses.
- Latin hymns: later hymns use `<OL>`, not `<UL>`, and nested `<UL>` cut earlier hymns short. A
  hymn now runs from its title anchor (not the `3D` author anchors) to the next title or `<HR>`.
  The title and the italic author are dropped. Lines split at `<BR>` and at source newlines.
