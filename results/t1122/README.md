# T1122: independent recount of T977

## Verdict

**refuted on one bar of my frozen plan. I recommend reading it as supported.** The margins and both observed C
values are exact. The ZL3b upper bound is 3.17% under my seed against 3.03% published, and my plan allowed
±0.12 points.

That bar is my error. The issue asks for 3 Monte Carlo standard errors, and I gave the upper bound the excess's
error. The upper bound also carries the sd's draw noise. Its own 3 standard errors are ±0.19 points, and it
passes under them. I found this after seeing the failure, so the coordinator decides.

T977's call does not move: the upper bound stays far under the plant excess of 5.8%.

## Numbers, reviewed conventions, seed `t1122`

| Reading | Value | Published | Recount | Exact null | Frozen bar |
|---|---|---:|---:|---:|---|
| ZL3b | observed C | .008946 | .008946 | | pass |
| ZL3b | null mean | .0088686 | .0088607 | .0088604 | pass |
| ZL3b | null sd | .0001164 | .0001188 | .0001151 | pass |
| ZL3b | excess | 0.87% | 0.96% | 0.97% | pass |
| ZL3b | upper | 3.03% | 3.17% | 3.10% | **fail** |
| ZL3b | p | .246 | .231 | | pass |
| IT2a | observed C | .009056 | .009056 | | pass |
| IT2a | null mean | .0089035 | .0089031 | .0089051 | pass |
| IT2a | null sd | .0001172 | .0001172 | .0001194 | pass |
| IT2a | excess | 1.71% | 1.72% | 1.69% | pass |
| IT2a | upper | 3.88% | 3.88% | 3.90% | pass |
| IT2a | p | .118 | .106 | | pass |

Margins: ZL3b 73, 466, 22,295 and IT2a 74, 467, 22,051, all exact.

The exact null mean and sd are over every order of the paragraph sizes on each page (`posthoc.csv`).

- The published ZL3b excess, 0.87%, is a low draw: 2.3 standard errors under the exact 0.97%.
- Over 20 seeds, ZL3b is inside every frozen bar on 14 and IT2a on 19 (`seeds.csv`).
- With T977's own seed string, my code returns its mean, sd, excess, upper and p in both readings to 1e-12.

## Blind pass (commit 3ad11d15)

IT2a margins and C were exact. ZL3b read 72, 464, 22,271 and C .008930.

| Missed convention | Effect on ZL3b | Cases |
|---|---|---|
| `fRos` is a page | +1 page, +2 paragraphs, +24 words, C .008945 to .008946 | `ZL3b-n.txt:5423`, `ZL3b-n.txt:5427` |
| apostrophes are dropped | C .008931 to .008946 | margins unchanged |

## Unstated steps

The plan does not state these. Each was taken from `t910_par.py` and `t806_tie.py`. Each effect is one change
against the adopted reading (`unstated.csv`). The adopted ZL3b values are 466 paragraphs, 22,295 words,
C .008946.

| Step | Adopted | Alternative | ZL3b paragraphs, words, C | IT2a moves |
|---|---|---|---|---|
| Pages | every `f...` page, `fRos` too | `f<n>r/v` only | 464, 22271, .008945 | no |
| Paragraph start | `<%>` or first P locus | after `<$>` or first | 467, 22295, .008963 | no |
| Paragraph start | `<%>` or first P locus | `<%>` or first | same | no |
| Comma | splits words | joins | 465, 20703, .007990 | no |
| `<->`, `<~>` | split words | join | 466, 22093, .008860 | yes |
| Apostrophe | dropped | kept | 466, 22295, .008931 | no |
| `{...}` | letters kept | word unreadable | 466, 22134, .009046 | no |
| `@NNN;` | one glyph | unreadable | 466, 22253, .008983 | no |
| `[a:b]` | first reading | second | 466, 22278, .008932 | no |
| Unreadable word | holds `?` | holds `?` or `*` | same | no |
| Unreadable word | dropped | kept | 466, 22352, .008900 | yes |
| Paragraph under 10 words | removed with its words | kept in the stream | 469, 22317, .008947 | yes |

Also taken from the code: one shuffle of sizes per page per draw, and the sample sd (n - 1).

The issue calls the null a "paragraph-preserving rotation". T977's plan and code permute the paragraph sizes. I
followed T977.

## Controls

- Rotating the words instead (T910's null) gives excess 3.75% and 4.70%, and fails the excess bar in both readings.
- The exact-moment DP equals brute force over all orders on a five-paragraph page.

## How independent

- The blind script was written from T977's plan, report and issue, and pushed before its code was opened.
- It was not blind to the parse. I recounted T910 earlier (T1011) and held notes of T910's conventions.
- The published values were in the issue.
- No T977 or T910 script is imported or run.
- Added after reading the code: the reviewed conventions, the T977-seed replay, the upper bound's own standard
  error, and the word-rotation control.

## Files

- `plan.md`: frozen rule
- `checks.csv`: every frozen check, blind and reviewed, with failing cases
- `posthoc.csv`: exact null values and standard errors
- `seeds.csv`, `unstated.csv`: seed sweep and convention toggles
- `blind/`, `reviewed/`: counts and per-paragraph pair counts

Run, Python 3.10, standard library only:

```
python3 -I -B scripts/t1122_recount.py <ivtff> results/t1122/reviewed      # about 1 min
python3 -I -B scripts/t1122_compare.py <ivtff> <repo> results/t1122        # about 3 min
```
