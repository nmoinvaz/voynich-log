# T1532 plan: independent recount of T152

Written before any count. Read so far: issue #1135, results/t152.md, T152's row in tasks.csv,
F147 in findings.csv, and the quoted docstring of scripts/t152_shift.py (two lines: the title
"move every space s glyphs and score the resulting words" and the usage
"t152_shift.py REPO BIBLES WORK DL"). The docstring states no parse step.

The issue names surface-laptop-4 and Python 3.10. This run is on macOS with Python 3.14.

## What is counted

For s = -2, -1, 0, +1, +2 and five texts (Voynich A, Voynich B, Latin, Latin with spaces moved
+1, Italian with spaces moved -1):

- types: distinct words among the first 10,000 words of the shifted text, in reading order.
- R: (edge MI - mean edge MI of shuffled text) / within-word MI, over the whole text.
- Best s by types and by R (the lowest value), and each control's recovered offset.
- The call.

## Parse steps (my choices for the first pass; all are unstated in T152's report and row)

1. Voynich text: dl/ivtff/ZL3b-n.txt. Paragraph loci only (locus type P).
2. Currier A and B: the page header variable $L.
3. Cleaning: drop <!...> comments, <%> and <$>. Read <-> and <~> as a space. Take the first
   reading of [a:b]. Keep the letters inside {...}. Each @nnn; code is one glyph. Read "." and
   "," as spaces. Keep "?" as a glyph.
4. Glyph units: cth, ckh, cph, cfh, ch and sh are one glyph each; every other character is one.
5. Shift: in each line, move every word boundary by s glyphs. A boundary that lands on or past
   a line end is dropped. Line ends stay fixed. No word is carried across lines.
6. Latin and Italian: dl/bible/Latin.xml and Italian.xml, verse text in file order, lowercased,
   words are runs of letters, one glyph per letter. First 35,000 words. Lines of 9 words.
7. Moved controls: apply the +1 (Latin) or -1 (Italian) shift once, then run s = -2..+2 on it.
8. Edge MI: mutual information between the last glyph of a word and the first glyph of the next
   word on the same line. Shuffle: word order shuffled within each line, 100 draws,
   random.Random seeded from the text name and s.
9. Within-word MI: mutual information between adjacent glyphs inside words, pooled.

No value depends on set or dict order by design. The script is run twice under different hash
seeds and the outputs are compared with cmp.

## Second pass

After the first-pass counts are committed and pushed, I read scripts/t152_shift.py and its
imports. Every step where it differs from the list above goes in unstated.csv with its effect.
The verdict is judged under the reviewed convention. If the logged values reproduce only with a
loader as it ran on 2026-12-18, that loader is used and the committed loader's values are
reported beside them.

## Tolerances

- Types: exact. Recovered offsets and the call: exact.
- R: |T152 - recount| <= 4 * sqrt(SE_target^2 + SE_own^2) + 0.005.
  SE = sd / sqrt(n) / within-word MI, where sd is the sd of shuffled edge MI over my draws,
  n is my draw count for SE_own and the draw count T152's code ran for SE_target.
  If T152's R does not rest on draws, or both use the same seeded draws, the same bound applies.
- If a p or share sits at 0 or 1 or at the floor 1/(draws+1) in either run, SE is taken from the
  pooled value, sqrt(pbar(1-pbar)/n), pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
  No such value is expected here.
- A value that depends on set or dict order is run over hash seeds 0 to 4 and judged by the
  spread.

## Deciding rows

- types at -1, 0, +1 for Voynich A and B (6 values).
- R at -1, 0, +1 for Voynich A and B (6 values).
- The offset recovered by each of the three controls, on types and on R (6 values).
- Latin R at the true offset (.04).
- The call: all controls recover their offsets, and neither -1 nor +1 beats 0 on both scores in
  A or in B.
- F147's "40% more distinct words": types at -1 and +1 are each at least 1.40 times types at 0.
  F147's "turns clean breaks into within-word joins": R at 0 is below 0.2 and R at -1 and +1 is
  above 0.8, in A and in B.

The other cells of the table in results/t152.md (s = -2 and +2, and the control rows) are
compared and reported, and do not decide.

## Decision rule

- supported: every deciding value matches, and the controls and the call follow.
- refuted: a deciding value fails, with the concrete case.
- undecided: a check cannot run.
