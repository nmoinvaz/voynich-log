# T1565 plan: recount of T588's split of each section's pages by quire parity

Issue #1168. Written before any count of this recount.

## Sources read before the counts

`results/t588/`, `results/t581/`, F660 and the T588 and T581 rows. A ledger search for "T588|T581" also printed other
rows that mention them (F658-F667, F686, F702, F791, F1238, F1391). Three of these carry conventions or prior results:
F664 (split share: one-off types that cut into two words each seen 5 or more times), F1238 (a replay of T588 gave
identical files) and F1391 (R is the edge trait over unshuffled within-word MI; types are per 10,000 words with a
shorter half scaled up linearly; fRos is left out). The blind pass is therefore not blind to those points.
No script was opened.

## What is counted

1. Page lists: ZL3b pages with paragraph loci, `$L` = A or B, quire number from `$Q` (A = 1 ... T = 20), half 1 = odd.
2. Pages and words per half and per quire; the share of quire 13 in B half 1 and of quire 20 in B half 2.
3. For whole, half 1 and half 2 of each section: the 12 T581 traits, edge excess, singletons, split share, h2 by
   characters and glyphs, words.
4. Bands max(25% of the reference half's value, floor), floors edge, R .02; reset .15; word MI .01; near .05;
   one-edit, halves .03; types 300; end lock, CV, R last .03; drift differs when "rho >= .1 and p < .01" differs.
5. Differing traits in both directions, the stop (3 or more in either section, half 1 as reference) and the call.
6. Split share of each whole and half (the text-size statement).
7. That T588 wrote no grid or verdict text (file listing).

## Parse, blind pass

- Page header `<fX>` gives `$Q`, `$L`. Text lines `<fX.n,..>`; keep loci whose type letter is P.
- Remove `<!...>`, `<%>`, `<$>`; `<->` and `<~>` separate words; `[a:b]` takes a; `@n;` becomes `?`.
- `.` and `,` separate words; keep tokens made only of a-z.
- `{...}`: both loaders are run, letters kept and letters deleted. The one matching the per-page word counts in
  `pages.json` is used for the judged values; the other is reported beside it.
- Page fRos is left out.

## Definitions, blind pass

The permitted sources name the traits but do not define most of them. The blind pass uses these readings; all are
recorded as unstated steps.

- edge: MI(last character of a word, first character of the next word of the line) minus its mean over 200 shuffles of
  words within lines. R: edge over unshuffled MI of adjacent characters inside words. reset: the same excess across line
  breaks over within lines. wordmi: MI of adjacent words minus the shuffled mean. near: share of adjacent words within
  one edit over the shuffled share, minus 1.
- one-edit: share of types with another type one edit away. halves: MI of a word's two halves over the entropy of the
  second half. drift: Spearman rho of page distance against vocabulary distance, p from 200 page shuffles. types:
  distinct words in the first 10,000, a shorter text scaled linearly. MF: share of the most word-final sign's
  occurrences that are final (signs with 100 or more). CV: of word length in characters. R last: share of words ending
  in the two commonest final signs. singletons: one-off types over types. split: see F664. h2: conditional entropy of a
  character given the one before, spaces included; glyphs join ch, sh, cth, ckh, cph, cfh.

After the blind pass is committed and pushed, T588's code and what it calls are read, and the second pass follows its
convention wherever it differs, implemented again with the standard library. The judged values are the second pass's.

## Tolerances

- Counts, page lists, words, quire shares: exact.
- Values with no random draw (singletons, split share if the code takes no draw, h2, types, one-edit, halves, MF, CV,
  R last, drift rho, and others shown by the code to be exact): |recount - logged| <= half the last printed digit.
  Printed digits are those of `t588.md`, `controls.md` and F660.
- Draw-based values (those the code computes from shuffles or samples; expected: edge, R, reset, word MI, near, drift p,
  gates edge excess): |recount - logged| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit.
  SE = sd of one draw / sqrt(draws), for each run's draw count, carried through ratios by the delta method. The target's
  draw count is the one its code ran. For a p or share at 0 or 1 or at the floor 1/(draws+1) in either run, each SE is
  sqrt(pbar(1-pbar)/n) with pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
- Where a value depends on set or dict order, it is computed under PYTHONHASHSEED 0 to 4 and judged by the spread.
- Band widths follow their half's value and take 25% of its tolerance (at least half the last printed digit).
- The "differs" flags, the differ counts, the stop and the call are exact.

## Deciding rows

Every number in F660 and in `t588.md` (controls table, three B traits, measures by half, the reading's numbers), the
page lists, the two halves tables of `controls.md` (traits, gates rows, words, bands, flags, counts in both directions),
the B seed 910 control, and the call. Fields that appear only in the JSON files (type and token R, mean length) are
reported and do not decide.

## Generator control

After the second pass is committed, T581's committed generator is run unchanged for B seed 910 and its lines and layout
are compared byte for byte with `results/t581/`, with the reader share against 99.29%.

## Decision

supported: every deciding value matches, the control gates come out as logged and the call (control-failed) follows.
refuted: a deciding value or gate fails, with the concrete case. undecided: a check cannot run.
