# T1593 plan: recount of T450 (written before any count)

## Inputs read before writing this
- results/t450/ (all files), results/t448/t448.md, the first 600 bytes of results/t448/t448.json,
  results/t209_scorecard.md.
- tasks.csv rows T177, T183, T209, T448, T450. findings.csv rows F546, F544, F545 (the last two
  came with the same search and are not used).
- Data: dl/t450_src (three hashes match SHA256SUMS), the ZL3b-n header, folder listings of dl.
- No t450 or t448 script, scorecard.py, vx.py or their imports, and no T450 log beyond the files in
  results/t450/.
- A memory index line in the session says an earlier replay of T450 (T1137) ran and found a drift
  difference that moves with the hash seed. F546 says the same (F1230). The T1137 notes and files
  are not opened.

## What is counted
1. Table (control 1): 84 columns are the 3-letter combinations of BCDEFGHIK in lexicographic order.
   Column bcd is taken from the 20 cells listed in sources.md, checked against the camera headings
   on the lullianarts page. Other columns substitute their letters. A second build takes 3 of the 6
   elements B C D b c d (capitals before t, small letters after). Count positions, distinct cells,
   columns holding BCTB, and the distinct cells each generator emits.
2. Streams, 150,000 words each: TableSeq (cells in column order, cycling), TableCol (random column,
   its 20 cells), TableRand (random cell of the 1,680), FigRot (84 headings cycling), FigRand (random
   heading). My reading: a new random.Random(450) for each random variant.
3. Voynich (my reading): ZL3b-n, paragraph loci, Currier language from the page header; words split at
   '.' and ','; comments removed; first choice of [a:b]; words with '?' dropped; ch sh cth ckh cph cfh
   are one sign. A generated stream is poured line by line, each line taking as many words as the
   Voynich line has.
4. Traits counted blind (my reading; the reports do not define them):
   - types: distinct words in the first 10,000 tokens
   - one-edit: share of those types with another type at edit distance 1
   - CV: population sd over mean of signs per word
   - end lock MF: mean over tokens of the share of all occurrences of the token's last sign that
     are word-final
   - edge MI excess: plug-in MI in bits of (last sign, next word's first sign) within lines, minus the
     mean over 200 shuffles of the second member
   - last-sign share: share of tokens ending in the most common final sign
   Line reset, word-pair MI, near-repeat, halves, drift and the bands are left to step 5.
5. After the blind counts are committed and pushed: read T450's code and its imports, list every step
   the reports left open in unstated.csv, rebuild all 12 traits, the Timm, Bible and Pliny rows, the
   controls and the decision in my own script under those conventions, and judge that.

## Tolerances
- Table facts, cell counts, column counts, token and line counts, miss counts, gate outcomes, the
  call: exact.
- Deterministic trait values, and draw-based values reproduced with the reviewed seed and draw order:
  match the logged value to its last printed digit (difference at most half that digit). Against
  res_A.json, res_B.json and t448.json: at most 1e-9, drift excepted.
- A draw-based value that cannot be reproduced draw for draw: within 4*sqrt(SE_target^2 + SE_own^2)
  plus half the last printed digit. SE is the sd over the draws divided by sqrt(draws) for a shuffle
  mean, and the sd over generator seeds for a value from one random stream; draw counts are those the
  reviewed code ran. For a p or share at 0 or 1 or at 1/(draws+1) in either run, SE is
  sqrt(pbar(1-pbar)/n) with pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
- A gate decided by one draw is judged by the same rule.
- Values that depend on set or dict order (drift): reported over hash seeds 0 to 4, judged by the
  spread. A logged value passes if it lies inside [min, max] widened by max-min, or within half its
  last printed digit of that range. These runs use `-B -s -P` with PYTHONHASHSEED set, because -I
  ignores the variable; all other runs use `-I -B`.

## Which rows decide
Deciding: every number in F546 (findings, effect, controls and caveat fields, except the F1230
sentence), the miss-count table of REPORT.md, the two control outcomes (table reproduction passes;
harness reproduction fails at 1e-9 on drift and nothing else) and the call (control-failed as written;
refuted when the drift tolerance is relaxed to 1e-3).
Supporting, reported but not deciding: the other cells of t450.md, res_A.json and res_B.json, prose
numbers elsewhere in T450's files (slips are listed), and the F1230 sentence in F546.

## Verdict rule
supported: every deciding row matches and the gate outcomes and the call follow. refuted: a deciding
row fails, given as a concrete case. undecided: a deciding check cannot run.
