# T1562: independent recount of T387 (plan, frozen before any count)

Read so far: issue #1165, `results/t387/{t387.md,run.log,SOURCE.md}`, `results/t109_112.md`,
the T109, T387, T1135, T1371 and T1562 task rows, F106, F394, F1226, F1453, and the T1135 README
lines that grep printed (they repeat T387's numbers). No T387 or T109 script is opened.
Exposure from earlier tasks: `coords.py`, `fold.py`, and the T405, T119, T056 and T560 code.

Solver: origin/main solver commit 73d38a1c, built; this task does not use it. Python 3.10.0.

## Rule as read

Within paragraphs, R(k) = share of word pairs k apart with the same last L units (L 2, 3; Voynich
line-final m read as r). r(k) = R(k) over its mean across within-paragraph word shuffles.
Bump = r(k) - (r(k-2) + r(k+2))/2, B = largest over k 4..12, z = (B - mean B_shuf) / sd B_shuf.
L is usable if Regimen z >= 5 and Bible Latin and Pliny z < 3. No usable L gives control-failed.

## First-pass conventions (unstated; fitted ones are labeled after the code is read)

- Voynich: P loci, paragraphs `<%>` to `<$>`; `[a:b]` first reading; comments and tags removed;
  words split at `.`, `,` and drawing gaps; apostrophes dropped; only all a-z words kept; letters
  inside `{}` tried both ways (deleted, kept). Unit = EVA character; short word = whole word.
- Latin: lowercase, accents stripped, æ and œ expanded, words are a-z runs.
  Regimen: each `<p>` of `dl/regimen` `_P1`..`_P2W`. Bible: `dl/bible/Latin.xml` in file order.
  Pliny: books 20-27 of the Perseus XML without note, bibl, head. Macer: `voynich-research`
  `research/2026-11-18-opcheor-paralleles/latin/corpus.json` (2,269 verses, matching T387's line
  count; T387's report names no Macer source).
- Pour: ZL paragraph lengths in order, next words of the Latin text, until the text runs out.
- Own estimator: E(k) exact (sum over paragraphs of (n-k) times the same-ending pair probability),
  so r(k) and B carry no draw error. z: 2,000 shuffles, seed `t1562:<text>`, in 10 batches of 200;
  z = mean of the batch z (sample sd), each batch using its own r.

## Tolerances

T387's draw count is taken as 200 (report), revised to what the code ran once read.

| Row | Deciding | Match if |
|---|---|---|
| Words per text (6) | yes | exact |
| r(k), k 1..14 (12 rows) | yes | abs diff <= 4 SE_t + .005; SE_t = sd of one 200-draw r(k) |
| Bump lag (12) | yes | exact |
| Bump B (12) | yes | abs diff <= 4 SE_t + .0005; SE_t = sd of one 200-draw B |
| Bump z (12) | yes | abs diff <= 4 sqrt(SE_t^2 + SE_own^2) + .05; SE_t = sd of the batch z, SE_own = SE_t/sqrt(10) |
| Gates (Regimen, Bible, Pliny at L 2, 3) | yes | same pass or fail; a flip inside the z tolerance is reported as such |
| Call | yes | control-failed |
| Line-end rhyme table (8 rows) | no | lines exact; ratio and z within 4 SE plus half a digit |
| F394 prose ("flat 1.00-1.12", "lags 9-11") | no | reported |

Verdict: supported if every deciding row matches, the gates and the call follow; refuted if one
fails, with a concrete case; undecided if a check cannot run. If the values reproduce only under
the loader as logged (braced letters deleted), that reading is judged and the other reported.
