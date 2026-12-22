# T657 plan: is Parisel's end-to-start rate the junction table measured another way?

Written before any scoring. Read first: Parisel's paper (arXiv 2604.19762 v2, sections 3.3, 3.5,
4.1.1), his `end_start_pct_fast`, T458's `scripts/t458_signatures.py` and `results/t458/signatures.md`
(branch agent/t458-gibberish-self-citation), and STRUCTURE items 2, 4 and 10.

## Scribe's process

The scribe has just finished a word and lifts the pen. The rate asks: is the stroke he just made one
that mostly ends words, and is the stroke he puts down next one that mostly begins them? Both
questions are about one word boundary inside a line, so the rate can only see what the junction table
sees: which last unit stands before which first unit.

## Definition (T458 port, checked against Parisel's code)

A sample is a list of lines (Bibles: verses), each a list of words of two or more letters; lines
with fewer than two such words are dropped. Each word is cut into units: Parisel's greedy longest-match
graphemes for EVA (`ch`, `aiin`, `edy`, `ol` ...), single letters for the Bibles.

1. Over all words of the sample, count `S[g]` = words whose first unit is `g`, `E[g]` = words whose
   last unit is `g`.
2. Class of `g`: start if `S[g] > 2 E[g]`, end if `E[g] > 2 S[g]`, else ambiguous.
3. Rate = share of in-line word boundaries (word i, word i+1) where word i's last unit is end-class
   and word i+1's first unit is start-class, in percent.

T458 reports it three ways, all kept here: **one piece** (whole text), **native** (mean over 10
equal pieces of the dialect's length, Parisel's calibration), and **1,000 words** (mean over
consecutive runs of whole lines of at least 1,000 words; the last short run is dropped). The runs do
not overlap, so their count is the number of disjoint 1,000-word samples.

## Step 1 (decides whether step 2 runs)

The junction table of a sample is `J[a][b]` = in-line boundaries with last unit `a` before first
unit `b`, in the same units as the rate. From `J` alone:

- `E_J[g]` = row sum of `g`, `S_J[g]` = column sum of `g`; classes by the same 2:1 rule;
- rate from the table = share of `J`'s total in cells (end-class row, start-class column).

The text rate differs from the table rate only through the class step: the text counts every word,
the table drops each line's last word from `E` and each line's first word from `S`. The two can
part where line edges are special (in the Voynich, `m` at line ends, `y` and `t` at line starts), and
a unit near the 2:1 border flips class. Both outcomes are reachable.

**Rule (from the issue, sizes fixed here):** compute both rates on Voynich A and B and the Latin,
Italian and German Bibles. The rate is a function of the junction table if the two agree within
1 point on every one of these texts at all three sizes (one piece, native, 1,000-word mean). Then
the task ends as **explained-by-control**. If any text at any size differs by more than 1 point,
step 2 runs.

Voynich A and B are scored in two transcriptions, and both must agree: RF1b-e with Parisel's parser
and folio map (T458's text) and ZL3b paragraph lines (`t130_133.zl_lines`, glyphs rejoined to EVA and
cut into Parisel's graphemes). Bibles are T458's: verses, lower case, first 21,000 words; native uses
the first 9,892 (A length) and 19,640 (B length) words as T458 did. I also report the largest
single-sample gap at 1,000 words and how many samples are within 1 point (descriptive).

**Exploratory, not part of the rule:** the rate the table would give if the next first unit were
independent of the last unit (`J` replaced by its row sums times column sums over the total, classes
unchanged). It equals (share of boundaries after an end-class unit) x (share before a start-class
unit). Table rate minus this is the part of the rate that the junction bias (STRUCTURE item 2)
carries; the rest is which units end and begin words (item 10's end lock and its start-side
counterpart). T458 already found that shuffling words inside lines lowers the rate only 2.1 / 0.6
points at 1,000 words (A / B), which points that way; this decomposition puts a number on it.

## Controls, run first

| Control | Pass |
|---|---|
| C1 T458 reproduced | my text rate equals T458's stored `signatures.json` values to 1e-9: Voynich A, B native, 1,000 words, one piece; shuffled-in-lines A, B; each Bible at both dialect lengths, native and 1,000; each Bible one piece. Parisel's published 71.0 / 64.3 at native to .1 |
| C2 planted junction | Latin (T458's 21,000 words) altered so that each word after the first in a verse has its first letter replaced by the previous word's last letter with chance p (.2, .5), seeds 657-659. The text rate must fall to at most (1 - p) x the unaltered rate + 1 point, in one piece and at 1,000 words, every seed; and table and text rates must agree within 1 point on every altered text |

**C2 departs from the issue's wording, on purpose and before running.** The issue expects this plant
to raise the rate. By the definition it can only lower it. A planted boundary has the same unit on
both sides, and no unit is both end-class and start-class, so planted boundaries never count. Copying
a word's last letter into the next word's start also adds to that letter's start count and removes
starts from others, so no unit can join either class, and some leave. The rate therefore falls to at
most (1 - p) of its value, apart from sampling. A rise would fail the control for a reason built into
the definition, not into the text. The registered pass above is the derived fall. If the coordinator
holds to the literal rise, C2 fails by construction and the result is control-failed.

If C1 fails, the definition here is not T458's: stop, control-failed. If C2 fails, report it and do
not score step 1 on the Voynich.

## Step 2 (only if step 1 says no)

As in the issue: rate at disjoint 1,000-word samples on ZL Voynich A and B, Timm's 10 seeds (T458's
port, stored as `results/t458/selfcite_seed*.lines.jsonl`), Naibbe, T595's pair, T580 and T389's
calibration panel texts. Voynich-specific if both A and B lie above every other text's 95th percentile
of samples; shared if some text's median lies within the Voynich's sample range; else partial. Each
text's count of disjoint samples is reported, since samples cut from one text are not independent.

## Abstain

If any text in step 1 yields fewer than 3 disjoint 1,000-word samples, the 1,000-word size abstains
for that text and the decision rests on the other two sizes. Measurement only: no reading is
attempted.

## Run

`cd /Users/nathan/Source/voynich-research && nice -n 10 uv run -q --no-project --with numpy python -I -B
WT/scripts/t657_rate.py . DL/bible WT/scripts DL WT/results/t657 PART` with PART `controls`, then
`step1`. One process at a time.
