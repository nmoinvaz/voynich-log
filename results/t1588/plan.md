# T1588 plan: recount of T830 (frozen before any count)

Issue #1191. Coordinator t7r. Runner: this Mac (`macmini`), Python 3.14, `-I -B`, one process at `nice -n 10`,
standard library only. The issue names surface-laptop-4 and Python 3.10; the coordinator's brief overrides it.

## Read before this plan

- Allowed: `results/t830/` except its `logs/`; the T830, T828, T827 and T294 rows; F917, F296, F915, F916;
  `results/t294.md`; `results/t827/` and `results/t828/` README, plan and CSVs.
- Beyond the issue's list: `results/t207_208.md`; `results/t795/plan.md` and `texts.json`; the T207, T795, T808,
  T813 and T822 rows. One search for the Latin page cut also printed single lines of other tasks' files, among
  them item 12 of `results/t1114/plan.md`, which describes a Latin cut by book.
- The first rows of `dl/ivtff/ZL3b-n.txt`, its page names and tag counts, and page and locus totals for IT2a.
- No t830, t828, t827 or t294 script, none of their imports, and no T830 log. I do not remember T830's code.

## What is counted

Only F917's values. The manuscript flip and spread rates, Delta, and the sign of Delta are never computed for
printing or writing: the unit matches go into the gates, and only call counts and the total match count leave them.

## Parse steps

1. IVTFF: page header `<fX>` gives the quire `$Q`; loci `<fX.n,cP..>` are paragraph lines, `cL.` are labels. Pages in
   header order. `[a:b]` takes the first branch. `<!...>`, `<%>`, `<$>` are removed. Words split on `.` and spaces.
2. Four choices the reports leave open:
   - `{...}`: keep the letters, or delete them;
   - `<->` and `<~>`: a word space, or deleted;
   - `,`: a word space, or deleted;
   - a word holding `?`, `@n;` or another non-letter: cut into its `[a-z]+` runs, or dropped.
3. foot(p) = last 3 words of the last paragraph line, plus all label words. first(p) = first 3 paragraph words of the
   page. Match = any pair of words, both 4 or more letters, equal or one edit (substitution, insertion, deletion).
4. Loader selection, over all 16 combinations of step 2, against published values only: T827 (225 pairs, 5 exact, 25
   one-edit, 0 of 17 joins, 208 within quire; IT2a 224 and 207), T828 (F 25, R 18; IT2a 24, 18; joins F 0, R 1 and
   0, 0) and the foot and first words of the 17 joins in `results/t294.md`. The loader that meets all of them is used.
   If several do, the one closest to T294's text (first words as listed) with `{}` letters kept is used and the others
   are reported. If none does, the nearest one is used, the gap is stated, and the reviewed code is read after the
   counts are committed.
5. Units: within-quire consecutive pairs without a panel digit in either name. flip = `fNr`,`fNv`; spread =
   `fNv`,`fMr`. Every such pair must be one of the two.
6. Timm: the 20 stored texts `results/t795/texts/seed*.txt.gz` (sha256 checked against `texts.json`), words `[a-z]+`,
   200 words a page, partial last page dropped, pairs inside one text, foot = last 3 words, first = first 3.
7. Latin: `dl/bible/Latin.xml`, words lowercased, 40-word paragraphs, 5 a page. The cut is not stated in the allowed
   reports. Candidates: cut by book or one stream; accents stripped or not; all books or a leading part. The one
   that gives 477 pairs within a book, F 12 and R 12 (T828 `controls.csv`) is used.

## Draws

- Null of a call: flip-group matches given the total (hypergeometric), 10,000 draws, two-sided
  p = (1 + #(|null Delta| >= |Delta|)) / 10,001, compared in integers. Called at p <= .05.
- Streams: `random.Random(f'830:{label}')`, one per gate and reading; my labels, so no stream is replayed.
- Plants: round(.12 n_kind) eligible non-matching units of one kind set to F = 1. Eligible: foot has a 4+ letter word
  and the next page a first word. Detected: the call, with Delta on the plant's side. 1,000 copies.
- Scramble: labels shuffled over the units, call on either sign, 1,000 copies.
- Random-label plants (`gates_null.csv`, not in T830's plan): shuffle the labels, then plant on the new kind.
- Swap: on a planted copy, exchanged labels give exactly minus Delta.
- Controls: 1,000 draws, each 167 pool pairs sampled without replacement (166 for the IT2a Timm row), the reading's
  kind sequence laid over in order (Latin: alternating, flip first). Latin plant on flips as above.

## Tolerances

- Exact: unit counts (92, 75, 91, 75), 17 joins, 41 panel pairs, pool sizes (2,692 and 477), the swap, gate and
  control outcomes, and the call.
- Draw-based counts of 1,000 (every gate, scramble, random-label plant and control count): pass if
  |T830 - mine| <= 4 sqrt(SE_target^2 + SE_own^2) + 0.5, in counts, SE = sqrt(n p (1 - p)), n = 1,000. Where either
  count is 0 or 1,000, both SEs come from pbar = (hits_target + hits_own + 1) / 2,002.
- n = 1,000 is T830's plan. If its code ran another count, both readings are reported.

## Deciding rows and verdict

Deciding: every row of the two "Exact" and "Draw-based" lists above that F917 or the three CSVs of `results/t830/`
hold, including the range 393 to 572 as the minimum and maximum of the four random-label plants.
Not deciding: F917's "about 20 matches" and "under about 20 points" (prose; I report the total match count and the
smallest |Delta| that reaches p <= .05 at that total), and F917's reading that the real labels favor flips (testing
it needs the manuscript Delta, which is not computed).

supported: every deciding row passes. refuted: one fails, with the concrete case. undecided: a check cannot run.
Two runs must be byte-identical. `-I` leaves the hash seed random, so this also covers set order.
