# T1114 plan: independent recount of T828 (issue 717)

Runner surface-laptop-4, Windows, Python 3.10.0 standard library only, one process at below-normal priority.
Worktree `voynich-log-wt/t1114`, branch `runs/i717-t1114`, base a117e414. Data `voynich-log/dl/ivtff`
(`ZL3b-n.txt`, `IT2a-n.txt`) and `dl/bible/Latin.xml`; Timm texts `results/t795/texts/seed*.txt.gz` (stored data).
Solver: `git log -1 --format=%h -- solver` = 73d38a1c; not built or used, since the task is stdlib Python only.
Seed `random.Random("1114:<label>")`, own stream; nothing from T828's or T827's scripts is imported, run or read.

## Sources read before this plan

- Read: `results/t828/README.md`, `results/t828/plan.md`, issue 431 (body and comments).
- Read, because T828's plan defers to it for every definition: `results/t827/plan.md` and issue 430.
- Seen by accident before this plan: `head` of `results/t828/controls.csv` and `gates.csv`. That showed the Latin pair
  count 477 with F 12 and R 12, Timm 2,692 with F 652 and R 357, within-page offset pairs 3,423 and 3,425 with
  F and R, and the `plant-info` .0125 count 475. The README holds none of these splits, so they are not blind targets.
- Not read: any script, `scores.csv`, `verdicts.csv`, logs, `results/t294.md`, `results/t207_208.md`, T808 tables.

## Targets (published; every one is checked against my own count)

| Item | ZL3b V0 | IT2a |
|---|---:|---:|
| Page turns scored (within quire) | 208 | 207 |
| Text pages / all transitions / quire joins | 226 / 225 / 17 | 225 / 224 / 17 |
| Forward-only over all transitions: exact, within one edit | 5, 25 | not stated |
| F (carry-over matches) | 25 | 24 |
| R (swapped matches) | 18 | 18 |
| D | +7 | +6 |
| Discordant turns | 35 | 36 |
| D needed for p .05 | 11 | 12 |
| p, one-sided, sign-flip 10,000 draws | .153 | .204 |
| 5% plant called at .05, of 1,000 | 996 | 964 |

Beside, no effect on the verdict: ZL3b V1 (F 25, R 19, D +6, 36 discordant, p .206), scramble calls at .05 (20 and 21
of 1,000, bar 70), reversal exact, Latin (477 turns, D 0, p .58), Timm T795 texts (2,692 turns, D +295, p < .0001),
within-page offset (ZL +6 p .43, IT2a +4 p .46), quire joins (ZL F 0 R 1, IT2a 0 and 0), language split (ZL A +7, B D 0 of 12
discordant; IT2a B -3). T808 Table 14 and 15 orders are not in the sources I may read: not run, listed as such.
The 817 groups of V1 is a pair count for the `[a:b]` rule; I check it.

## Verdict rule (the issue's)

- supported: 25 and 18 and IT2a's 24 and 18 exact, D matches, and p and plant detections within tolerance below.
- refuted: any one of these fails under the stated reading and the conventions below, with a concrete case.
- undecided: a check cannot run.
- Tolerance for a draw-based value: published value plus or minus 3 Monte Carlo standard errors, with SE taken at the
  published value: p sqrt(p(1-p)/10000), plant count sqrt(c(1-c)/1000). That is ZL p .153 +-.0108 (.142 to .164),
  IT2a p .204 +-.0121 (.192 to .216), ZL plant 990 to 1000, IT2a plant 947 to 981 (integers).
  I also print the exact binomial tail, and the same bands at 3 sqrt(2) SE (a second independent draw), beside.
  The decision uses the first band only.

## Conventions taken before looking (blind pass); each is a toggle in the script and a row in the unstated table

1. Readings: `ZL3b-n.txt` V0 (first branch of `[a:b]`) decides; IT2a replicates; V1 = second branch of every group.
2. Pages: header lines `<f...>` in file order, any folio name; a page has text when it has at least one paragraph word.
   Quire = `$Q`, hand `$H`, language `$L`, section `$I`. A within-quire turn joins consecutive text pages with equal `$Q`.
3. Lines: locus `<name.k,<marker><type>...>`; the type letter follows the marker. Paragraph lines are type P. Labels are
   type L (L0, Lc, Ls...). Other types (C, R, B...) are ignored.
4. Cleanup per line text: drop `<!...>` comments and `<%>`, `<$>`, `<->`; `[a:b]` -> a; `@NNN;` removed;
   `{x}` keeps its letters; `'` and `?` act as separators; words are runs of `[a-z]+` (so `.`, `,` and `=` split).
5. first(p) = first 3 words over the page's paragraph lines in order. foot(p) = last 3 words of the last paragraph line
   with at least one word (fewer than 3 words: all of them, never borrowed from the line above) plus every label word.
6. match(A, B) = some a in A and b in B, both 4 or more letters, Levenshtein distance (insert, delete, substitute) at most 1.
7. F = match(foot(p), first(p+1)); R = match(first(p), foot(p+1)); D = sum F - sum R.
8. Null: m discordant turns; 10,000 draws of `2*getrandbits(m).bit_count() - m`; p = (1 + #(null >= D)) / 10,001.
   Exact tail P(2 Bin(m, 1/2) - m >= D) printed beside. D needed = smallest D with exact tail <= .05.
9. Plant: per copy, round(.05 x turns) turns drawn without replacement from the eligible ones (foot has a 4+ letter word
   and the next page has a first word); a random 4+ letter foot word overwrites a random one of the first (up to 3)
   words of the next page; first and foot lists are kept apart; all F and R are rescored on the modified pages.
   Called = D > 0 and sampled p <= .05 (exact-tail calls printed beside). 1,000 copies per reading.
10. Scramble: per turn, q is drawn uniformly from the text pages (all quires) with the `$I` and `$H` of page p+1,
    excluding p and p+1; F = match(foot(p), first(q)), R = match(first(p), foot(q)). A turn with no q scores 0 and 0.
11. Reversal: the page list is reversed and rescored; D must flip sign exactly.
12. Latin: `Latin.xml` verses by book in file order; lowercase, strip accents (NFKD, drop marks), words `[a-z]+`; 40-word
    paragraphs, 5 per page, a trailing partial page dropped; foot = last 3 words of the page, first = first 3;
    turns inside one book. Pass = not called (D <= 0 or p > .05). Which books are used is open: I count turns for all
    books first and report any change needed to reach 477 as a fitted convention.
13. Timm: each of the 20 stored texts cut the same way, turns pooled. Pass = D > 0 and p <= .05.
14. Within-page offset (T827 plan, item 4): paragraph lines in one paragraph (`<%>` starts one, `<$>` ends it; a page's
    first P line also starts one), each with 3 or more words; last 3 of line l against first 3 of l+2, and first 3 of l
    against last 3 of l+2; F counts the first pairing, R the second.

## Order of checks

0. Data-free: exact tails of the published (m, D) pairs against the published p values.
1. Pair counts: text pages, turns, joins, forward-only exact and within-one-edit, 817 groups.
2. F, R, D, discordant, D needed.
3. p (sampled, exact).
4. Gates: plant, scramble, reversal. Then controls: Latin, Timm.
5. Beside: V1, joins, language split, offset.

If a count misses, I list the turns that fail as `file:line` (the page header line in the data file), try one toggle at a
time to find the convention that closes the gap, and report it as fitted, not as independent confirmation. This plan is
not edited after it is pushed.

## Outputs

`results/t1114/`: `plan.md`, `checks.csv`, `unstated.csv`, `README.md`, raw run folders `run1/` and a second run kept in the
scratchpad for a byte comparison. Scripts `scripts/t1114_recount.py` and `scripts/t1114_compare.py` if a compare is needed.
