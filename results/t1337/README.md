# T1337: recount of T357

**Verdict: supported.** Under the reviewed code's conventions, all 110 deciding
values match (both transliterations, and F353's figures), all 28 pair counts
match exactly, and the call follows. Latin and German rows were out of scope.

| Rows in checks.csv | Count | Fail |
|---|---:|---:|
| Deciding values | 110 | 0 |
| Deciding call rows (ZL3b) | 7 | 0 |
| Half-sample values, not deciding | 112 | 0 |
| IT2a call rows, not deciding | 7 | 0 |

The match holds only under conventions that the plan does not state. The blind
first pass (blind.csv) read the body-word rows differently. Its counts did not
match (ZL3b straight above: 28129 pairs against 19984). In it d = -1 beat d = 0
(1.072 against 1.046; IT2a 1.058 against 1.057), so "peak at d = 0" did not hold.
Openings, post-gap and whole-word calls held in the blind pass too.

## What ran

From the worktree root, python3.14, one process at a time, nice -n 10:

| Command | Runs | Exit | Outputs |
|---|---:|---:|---|
| `python3.14 -I -B scripts/t1337_recount.py OUT/blind.csv` | 2 | 0 | identical (cmp) |
| `python3.14 -I -B scripts/t1337_checks.py` | 2 | 0 | checks.csv, unstated.csv identical (cmp) |

The data are dl/ivtff/ZL3b-n.txt and IT2a-n.txt, the same bytes as the
voynich_20261028/data copies the reports name. No t357 or T356 script was opened
or imported before plan.md and the blind pass were pushed. t1337_checks.py
imports only the recount's own statistics.

## Unstated steps

unstated.csv gives each one with its effect when read the blind way. "parse"
covers: pages without a Currier language are dropped; a word with any character
outside a-z is dropped and positions are counted over the kept words; `<~>` is
removed as a comment, so it joins words; a paragraph starts at `<%>` or an `@`
locus.

The ones that move results most:

- Body-word rows use only lines without a drawing gap, and drop the lower line's
  first word.
- "Straight above" is the upper word covering the lower word's start. With the
  nearest-center reading, two lines above falls from O/E 1.28 (z 3.4) to 1.12
  (z 1.4).
- Whole-word rows permute within (page, fifth of the line). Within the page only,
  the line above would read 1.52, not 1.44.
- Post-gap pairs use only the first gap of each line (452 pairs, not 519).

## Seen after results (exploratory)

The first run of t1337_checks.py took seed 355 for the halves of the
straight-above, same-index and half-line rows, as plan.md had it. 19 half values
failed. The reviewed code uses seed 348 for those three rows (they come from
T348), and with it all pass. No tolerance changed and no deciding value depended
on it.

The T356 rule was applied without its Latin and German references. It stays
"undecided" with the reported values (1.19, 1.27).

## Text slips in T357's files

1. results/t357_ZL3b-n.md:11-18 and :26-31, and the same lines of
   results/t357_IT2a-n.md: the body-word rows do not say that they use only lines
   without a drawing gap and skip the lower line's first word. With split lines
   included, ZL3b has 24231 pairs straight above, not 19984.
2. results/t357_ZL3b-n.md:24-29 and IT2a likewise: the whole-word rows do not
   say that their null holds the fifth of the line.
3. results/t357_ZL3b-n.md:10 and IT2a likewise: "Post-gap openings" uses only
   the first gap of each line, which is not stated.
4. findings.csv:354 (F353): "words repeat the first glyph of the word straight
   above" carries the same unstated limit to gap-free lines and non-first words.

Not a slip, but worth knowing: F353 quotes the post-gap result from ZL3b only
(.88, z -1.6). IT2a reads .86, z -2.0.
