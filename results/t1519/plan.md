# T1519 plan: recount of T174 (words copied from the line above)

Written before any count. Read so far: the issue, results/t170_176.md, T174's and T1519's rows,
finding F176, and the two-line docstring at the top of scripts/t170_176.py (it names the topics only).

## What is counted

For A, B, Timm, plain Latin and the planted Latin control:

- words: all words on lines 2 and later of a page;
- match share: share of those words with a word within one edit at index j-1, j or j+1 of the line
  above (j is the word's index in its line; identical words count; edit = one glyph inserted,
  deleted or substituted);
- shuffled share: the same after shuffling the words within every line, mean over 50 draws;
- ratio: match share / shuffled share;
- p: (1 + draws with share >= observed) / 51.

The Naibbe row is taken as printed.

## Parse steps (first pass, natural readings)

- ZL3b-n.txt. Language from the $L page variable. A page is one folio header.
- Paragraph loci only (type P), in file order.
- Drop <!...> comments; <...> tags (including gaps) act as word breaks; [a:b] keeps a;
  {...} keeps its letters; @nnn; codes and apostrophes are dropped; split at . and ,;
  words containing ? are dropped.
- The logged-time loader (letters inside {...} deleted) is also reported.
- Timm: lines of the file not starting with #, split on spaces, pages of 29 lines (its own header).
- Latin: dl/bible/Latin.xml verse text, lower case, letters only, first 30,000 words, 10 words a
  line, 25 lines a page (25 follows from 30,000 words and the reported 28,800).
- Control: walking down each page, each word on lines 2+ is replaced with probability 0.2 by the word
  at the same index of the line above (last word if shorter, after its own replacements) with one
  letter substituted.

Where the first pass differs from the reported word counts, the reviewed code's convention is taken
after the first pass is committed, and listed in unstated.csv.

## Tolerances

- Words and observed match share (A, B, Timm, Latin): exact to the last printed digit.
- Shuffled share and ratio: 4*sqrt(SE_target^2 + SE_own^2) plus half the last printed digit.
  SE of a shuffled share = sd over draws / sqrt(draws); SE of a ratio = ratio * that SE / shuffled
  share. SE_target is taken from our sd with the target's draw count.
- p: same form, SE = sqrt(p(1-p)/n). Where p is 0, 1 or the floor 1/(draws+1) in either run, both
  SEs use pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
- Planted control: its observed share depends on the random planting, so it is draw-based. SE of
  share, shuffled share and ratio = sd over 20 planting seeds (own run), used for both runs.
- The draw count is 50 as stated, replaced by the count the code ran if it differs.

## Deciding rows and rule

Deciding: words, match share, shuffled share, ratio and p for A, B, Timm, Latin and the control; the
five F176 ratios for those texts; and the calls. Not deciding: the Naibbe row.

Calls, under T174's stated rule (copying if ratio >= 1.2 with p < 0.01):
A and B not copying; plain Latin does not pass; the planted control passes.
With 50 draws p cannot fall below 1/51 = 0.0196, so the control can only meet p < 0.01 if the code
used more draws. If it used 50, the call "the control passes" fails under the stated rule. That is
counted as a failing deciding row; the ratio-only reading is reported beside it.

Supported if every deciding row passes. Refuted if one fails, with the concrete case. Undecided if a
check cannot run.
