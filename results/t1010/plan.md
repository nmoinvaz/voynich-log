# T1010 plan: independent recount of T953 (#613)

Manuscript only. Python 3.10 standard library, one process, below-normal priority. No decoding.
Sources read so far: #613, #556 and its comments, `results/t953/plan.md` and `README.md`, the
head of `ZL3b-n.txt`. No T953, T942 or earlier recount script has been opened.

## Checks

| id | quantity | ZL3b-B | IT2a-B | ZL3b-A | IT2a-A |
|---|---|---|---|---|---|
| lines | clean interior lines | 2131 | 2227 | 1175 | 1237 |
| paragraphs | units kept | 104 | 104 | 138 | 138 |
| R | to 3 decimals | .789 | .814 | .764 | .787 |

Plus: two runs byte-identical.

## Stated by T953

* ZL3b-n and IT2a-n, A and B by page language, P lines, a-z words, first bracket alternative.
* A paragraph starts at `@` or `*` or at the first P line of a page.
* Unit: 4 or more lines. Interior lines drop the first and last line and any unclean line.
  A unit with fewer than 2 clean interior lines is skipped.
* Line total: letters plus one space between words.
* CV_u: population sd / mean. S = sum(n_u CV_u) / sum(n_u). R = S / M.
* M: mean of S over 1,000 shuffles of words within a unit's interior lines, line word counts
  kept. Seed `Random(f'953:{label}')`.

## Two passes

1. Text only: the readings below, own seed, 10,000 shuffles. Commit its output.
2. Then read the reviewed code. Where it differs on a step the plan leaves unstated, take its
   convention. This pass decides the verdict.

## Unstated steps: pass 1 readings

| step | reading |
|---|---|
| U1 P lines | every locus whose type starts with P, titles (`Pt`) included |
| U2 word break | `.` and `,` |
| U3 markup | `<->` and `<~>` break words; `<%>`, `<$>`, `<!...>` are removed |
| U4 ligature braces | `{}` removed, letters kept |
| U5 unclean token | any token with a non a-z character left (`?`, `'`, `@nnn;`) |
| U6 empty line | a line with no words is not kept |
| U7 4-line minimum | counts every P line, clean or not |
| U8 language | `$L=` in the page header; pages without it are left out |
| U9 shuffle | pool a unit's interior words in order, shuffle, deal back by line |
| U10 `label` | the cell name, e.g. `ZL3b-B` |

## Verdict

* supported: all line and paragraph counts exact and all four R equal to 3 decimals in pass 2.
* refuted: one fails in pass 2, with a concrete case.
* undecided: a check cannot run.

## Notes fixed before any check

* #613 says the shuffle null is not needed, but R is defined by the null mean M. M is computed;
  p calls, plants and medieval witnesses are not.
* R .7893 lies .0002 from a rounding edge, and .8142 lies .0003 from one. The null's published
  relative sd (.0076) gives a 1,000-shuffle R a standard error near .0002. So 3-decimal agreement
  can depend on the seed. Pass 2 uses T953's seed and decides. Pass 1 gives a 10,000-shuffle
  estimate as information.
