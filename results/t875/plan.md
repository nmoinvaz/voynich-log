# T875 plan

Committed before the gate and the score. The rule is the filed one (issue #478), with
Random(f'875:{label}') and the placebo moved into the verdict. No T has been computed on the head
letters as written, or on any next head. The pilot shuffled head letters within page before every run.

## Inputs

ZL3b-n.txt and IT2a-n.txt from dl/ivtff/; gate.json and score.json record the sha256.

- Parse: scripts/t806_tie.py. `<->` and `<~>` are word spaces.
- Paragraph: the P loci from `<%>` to `<$>` on one page. A `<%>` with no `<$>` is dropped and counted.
- Head: the first word of the first line opens on p, t, k or f, plain or benched.
- Body: lines 2 on, words with `?` dropped. Currier B is the page's `$L=B`.
- Eligible: a B paragraph with a head and a body, on a page with 2 or more of them.
  ZL 400 on 68 pages, IT2a 405 on 69; the script stops on any other count.

## Statistic

- 33 features per body: each glyph's share of glyphs, of word-first glyphs and of word-last glyphs,
  keeping those at 1% or more. ch and sh are one glyph each. Every body gallows becomes one sign and
  every benched gallows another.
- Residual: share minus the page mean, weighted by words. The page's first paragraph is a covariate.
  Each feature is in sd units of its residual.
- T = sum over head letters of |sum w r|^2 / sum w, with w the body's word count.
- Null: head letters shuffled within page. p = (1 + shuffles at or above T) / (1 + draws), one-sided.

## Placebo (next head)

Each body is labeled by the head of the paragraph that comes next on its page. A body is dropped if
there is none, or if it does not open on a gallows. Then pages with one body are dropped. T and p as
above, on those bodies.

The pilot labeled by the next eligible paragraph instead, skipping one with no body. That version is
reported beside the placebo with no verdict.

## Calls

9,999 draws, both readings:

| Call | Condition |
|---|---|
| supported | head p <= .01 in both, next-head p > .01 in both |
| explained-by-control | head p <= .01 in both, next-head p <= .01 in either |
| refuted | head p > .05 in both |
| undecided | anything else |
| control-failed | a gate arm fails in either reading; nothing is scored |

Refuted excludes only an exchange in half the body words; the pilot's power at 25% is 73 to 82%.

## Gate, per reading, 999 draws

| Arm | Copies | Head letters | Body change | Passes if p <= .01 in |
|---|---:|---|---|---|
| unplanted | 200 | shuffled within page | none | at most 5 |
| planted | 20 | shuffled within page | half the words of t, k and f bodies exchange one pair: ch/sh, o/a, d/l | at least 19 |

## Side numbers, no verdict

- t share of body k + t (plain or benched) by head letter, over all pages and over pages that have both
  a t head and a k head.
- The 8 features that add most to T, with each head letter's share and mean residual.

## Reruns

`scripts/t875_run.sh fixture|gate|score`, with and without `-I`, byte-identical.
