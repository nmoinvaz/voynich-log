# T1122: independent recount of T977's paragraph vocabulary score

Issue #725. Frozen before any check. Runner: surface-laptop-4, Python 3.10 standard library, one process,
below-normal priority. No solver is run; `git log -1 --format=%h -- solver` is 73d38a1c (not built: the task
writes only `scripts/t1122_*` and `results/t1122/`).

## Sources before the counts are committed

`results/t977/plan.md`, `REPORT.md`, issue #580 and its comments, and issue #725. Not read, imported or run:
`scripts/t977_*`, `scripts/t910_*`, `results/t977/score.json`.

## Not blind

- I recounted T910 earlier (T1011). My handover notes hold parse conventions taken from T910's reviewed code.
- The published margins, observed ZL3b C, excess, upper bound and p are in the issue.

## Data

`dl/ivtff/ZL3b-n.txt` (bf5b6d4a...) and `dl/ivtff/IT2a-n.txt` (7f27a8b0...).

## First reading (conventions not stated by the plan)

- Pages `f<n>r|v[k]` with `$L=B`. Loci of type P only.
- A paragraph starts at `<%>` or at the page's first P locus.
- `<!...>` comments removed; `<->` and `<~>`, `.` and `,` split words; `[a:b]` takes `a`; `{...}` keeps its letters;
  `@NNN;` is one glyph; apostrophes kept; a word holding `?` or `*` is dropped.
- Paragraphs under 10 words are removed, words and all. A page is kept with two or more paragraphs left.

## Statistic and null

- C = sum over paragraphs of same-type pairs / sum over paragraphs of all pairs, pooled over pages.
- One draw: on each page, shuffle the order of its paragraph sizes and cut the fixed word stream. 1,000 draws of the
  whole page set. Seed `Random(f't1122:{reading}:B:real')`.
- The issue calls this a "rotation" null; T977 permutes paragraph sizes. I follow T977.
- Excess = (C - mean) / mean. Upper = (C + 1.645 sd - mean) / mean. p = (1 + draws >= C) / 1,001.
- C >= C is compared as integers: the pair denominator is the same in every draw, so numerators decide.
- Beside the judged seed: the exact null mean and sd (per page, by DP over size arrangements).

## Judging

- Margins exact. Observed C: ZL3b .008946 to 6 decimals; both equal `score.json`, read after the blind commit.
- Draw-based, against `score.json` (else the printed figure), with s = published null sd, m = null mean, n = 1,000:
  mean within 3 s / sqrt(n); excess and upper within 3 (s / sqrt(n)) / m; p within 3 sqrt(p (1 - p) / n);
  sd within 3 s / sqrt(2 (n - 1)).
- supported if all match, refuted if one fails under the reviewed reading, undecided if a check cannot run.

## Order

Push this plan. Run twice, compare bytes, push the blind counts. Then read the reviewed code, adopt its
conventions, rerun and compare.
