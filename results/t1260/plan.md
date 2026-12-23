# T1260: recount of T528, hand habits in herbal B

Written before any count. Read so far: issue #863, `results/t528/plan.md`, F610. No T520 or T528
script, JSON or log has been opened. No T520 or T528 code is remembered from an earlier task.
A survey of `dl/ivtff/ZL3b-n.txt` markup was made first (page, line type and symbol tallies).

Runner: macmini-m5-pro, `python3.14 -I -B`, `nice -n 10`, one process. The issue names
surface-laptop-4 and Python 3.10; the coordinator assigned this machine.

## What is counted

- ZL3b-n.txt (sha256 bf5b6d4a...ccafc).
- Pages, lines, hands and quires of herbal B.
- Four habits per page: `o`, `a`, `erun`, `final`. Per hand group: raw rate, mean page value, gap.
- Squared Welch t, its permutation p and z, hand 2 against hands 3+5.
- Planted controls at f = 0, .10 for all four habits; f = .15, .20 for `erun` and `final`.

## Parse steps (my choice where T528's plan says nothing; marked *)

1. Page: header `<fN> <! ... >` with `$I=H` and `$L=B`. Hand is `$H`, quire is `$Q`.
2. Line*: locus whose type letter is `P` (`@P`, `+P`, `=P`, `*P`). Labels are left out.
3. Cleaning*: `<->` and `<~>` become word breaks. Other `<...>` tags are dropped. `[x:y]` takes x.
   `{...}` keeps its letters. `@NNN;` becomes the one glyph `?`. `.` and `,` break words.
4. Glyph*: one EVA letter, or `?`. The mark `'` is dropped.
5. `o`, `a` page value*: over every glyph of the page, mean of [glyph is o] - E, where E is the
   share of `o` after the same previous glyph (`^` at word start) on the other 31 pages.
6. `erun`*: a run is a maximal string of `e` in a word. Mean of length - E, where E is the mean
   run length after the same previous glyph on the other pages.
7. `final`*: a line's last glyph. Classes are glyphs ending >= 3% of herbal B lines, with no
   "other" class. Value per class is page share - share on the other pages' lines.
8. A context unseen on the other pages takes the other pages' overall value*.
9. Welch t with sample variance (n - 1). Statistic t^2; `final` sums t^2 over classes.
10. p = (1 + #null >= observed) / (N + 1), N = 100,000 page relabelings (20 against 12).
11. z* = (observed - null mean) / null sd.
12. Control: 12 planted pages drawn at random, 20 against 12 relabelings, N = 20,000, p < .01.
    I use my own seeds and 200 draws per cell (T528 used 20).
13. Plants*: each `o` to `a` with probability f; each `e` run one longer with probability f; each
    line's last glyph to `m` with probability f unless it is `m`. Page values are recomputed on the
    whole planted corpus. `final` classes stay those of the unplanted corpus.
14. Planted gap*: mean over draws of (planted - unplanted) gap, planted minus other pages.

## Tolerances (fixed now)

p^ = (k + .5) / (201), k = detections in my 200 draws of a cell.

| Value | T528's number | Match if |
|---|---|---|
| page, line, hand, quire counts | as in its plan | exactly equal |
| every rate and gap | F610: +.00094 | equal at T528's printed digits |
| p (a) | .739 | within 3 sqrt(p(1-p)/100000) + .0005 |
| p (other habits, if printed) | from its log | same, with its rounding |
| z (a) | -0.64 | within 3 SE (20 batches of my null) + .005 |
| planted gap | .012 | within 3 sd sqrt(1/20 + 1/200) + .0005, sd over my draws |
| "about 0.8% of o" | 0.8 | within 3 SE from the planted gap + .05 |
| detection counts out of 20 | 20, 5, 9, 1, 0 | within 3 sqrt(20 p^(1-p^) (1 + 20/200)) of 20 p^ |
| "e-run needs about 15%" | | 20 p^ at .10 is below 18, and at .15 reaches 18, each within the count tolerance |
| "line-final over 20%" | | 20 p^ at .20 is below 18 within the count tolerance |

## Decision rule (from issue #863)

- supported: every exact value matches and every draw-based value is within tolerance.
- refuted: one fails under the reviewed code's convention, shown with a concrete case.
- undecided: a check cannot run.

My counts under the choices above are committed first. Then I read T528's code (and the T520 code
it imports), list every step it took that differs in `unstated.csv`, rerun under its convention and
judge that run.
