# T1609 plan: recount of T1454 (issue #1212)

Written and pushed before any count of this run.

## Sources read before this plan

- `results/t1454/README.md`, `scripts/coords_result.md`, `results/t1444/README.md`.
- The T1454, T1444 and T671 rows of `tasks.csv`; F1534 and F749 in `findings.csv`.
- Issue #1212.
- Data only, to find the Latin text `dl` does not hold: `SOURCE.md`, the notice names of
  `corpus.json`, the first 12 lines and the line, word and byte counts of `vers.tsv`
  (research checkout, `research/2026-11-18-opcheor-paralleles/latin/`).

`scripts/coords.py`, the `t1454*` and `t1444*` scripts and the other files of `results/t1454/` and
`results/t1444/` are closed. No memory note records reading any of them.

The target values are known from the reports, so this is a check, not a blind prediction.

## Inputs

- Voynich: `dl/ivtff/ZL3b-n.txt` in the ledger checkout.
- Macer: `corpus.json` and `vers.tsv` above. T1454 also read the research checkout. Nothing is
  fetched.
- Gazetteer: no source read so far says how it is built.

## Parse steps

Voynich, from T1444's unstated-steps table:

1. Page headers `<fN>`; keep pages matching `f<n>r/v` with an optional panel digit.
2. Keep loci whose type starts with `P` (paragraph).
3. Delete `{...}` with its letters. Take the first reading of `[a:b]`. Delete every `<...>` tag, so
   `<~>` and `<->` join words.
4. `.`, `,` and spaces break words. Drop a word holding any character outside a-z.
5. A line is a locus with at least one word left. A page is the page header.

Macer: one line per `vers.tsv` row, holding the words of its notice in `corpus.json` from
`premier_mot_notice` to `dernier_mot_notice`, unchanged. A page is a notice.

Gazetteer: a stand-in, not expected to reproduce T1454. `random.Random(0)`, 2,882 records of one
line each: a unique name, longitude degrees, longitude minutes, latitude degrees, latitude minutes.
Degrees follow a random walk (step -1, 0 or +1); minutes are one of 0, 5, ..., 55. 30 lines to a
page.

## Measure

- Word set of each line. Jaccard of two sets (shared over union).
- Mean over all same-page line pairs 1 apart, over the mean over all same-page pairs 6 or more
  apart. Both means are pooled over pages.
- N = the smallest of the three token counts, at most 12,000.
- Cut: the first N tokens in reading order. The line at the limit is truncated.
- Distance: absolute difference of the Voynich ratio and a control's. Holds if Macer is nearer,
  fails if the gazetteer is nearer, undecided if the distances differ by .01 or less.
- Windows: 20 starts `i*(L-N)//19`, i = 0..19, per text, both ends truncated. The call on window i
  of all three texts. Also the call over all 8,000 combinations.

## Tolerances

No value here is drawn: there is no shuffle, plant or control count, and no p. Every target must
match to its last printed digit. Nothing depends on set order (set sizes are integers and pairs
are summed in list order), so no hash-seed spread is run.

## Deciding rows

1. N = 12,000.
2. Stream lengths 34,820, 13,967, 14,409.
3. First-12,000 ratios 1.4218, 1.1756, 1.5721.
4. Call: fails (nearer the gazetteer).
5. 19 of 20 windows hold.

All other numbers in the T1454 README are compared and reported, not deciding.

## Decision rule

- supported: every deciding value matches and the call follows.
- refuted: a deciding value fails, with a concrete case.
- undecided: a check cannot run.

Where a report leaves a step open, the counts are first committed under this plan. Then the
reviewed code is read, its convention is adopted, the step is listed in `unstated.csv` with its
effect, and the numbers are judged under it. The pre-code values stay in the output.

## Run

Python 3.14, standard library, `-I -B`, one process, `nice -n 10`. The judged run is made twice
and compared with `cmp`.
