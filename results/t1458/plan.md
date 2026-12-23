# T1458 plan: recount of T418b (issue #1061)

Written before any count.

## Read before counting

Read: issue #1061, results/t418b/t418b.md, T418's task row, finding F449, the coordinator's brief.
Not opened: scripts/t418b_head_by_section.py, its imports, T418 logs, the T413d report and code.

Data inspected for markup only: dl/ivtff/ZL3b-n.txt and IT2a-n.txt (locus types, paragraph marks,
comment tags, header fields). File names under dl/ were listed to pick a Latin text.

## Parse steps (own reading; the report states none of them)

1. Page header `<fN> <! ...>`: section = `$I`, layout = `$L`. Pages with no `$L` are left out.
2. Text lines: locus type P only (P0, P1, Pb, Pc, Pr, Pt). Labels, circles, radii are left out.
3. A paragraph opens at `<%>` and closes at `<$>`. A P line outside an open paragraph on a new page,
   or after `<$>`, opens one too.
4. Line cleaning, in order: drop `<!...>`; `<->` and `<~>` become word breaks; drop other `<...>`;
   `[a:b]` takes `a`; drop braces and keep their letters; drop `@NNN;`; split at `.` and `,`;
   keep letters a-z (lowercased) in each word; drop empty words.
5. Eligible paragraph: 2 or more lines. Eligible page: 2 or more eligible paragraphs.
6. Page head: first line of the first eligible paragraph. Later heads: first lines of the others.
7. p/f share of a line: (count of p and f) / (count of letters).
8. d = head share - mean of later head shares. D(section) = mean of d over its eligible pages.
   "Page head" and "later heads" columns: page means of the two terms.

## Tests

- Excess p: within each page, pick one eligible head at random as the page head; D* over the section;
  p = (1 + #{D* >= D}) / (1 + N).
- 95% CI: pages resampled with replacement, N draws, 2.5 and 97.5 percentiles.
- Tested sections: 10 or more eligible pages in that layout.
- Heterogeneity: Q = sum over tested sections of n_s (D_s - D_all)^2, D_all the page mean over the
  tested sections. This form was checked against the report's own D and n values by hand
  (.0042 A, .0023 B). Null: section labels permuted over those pages; p = (1 + #{Q* >= Q}) / (1 + N).
- N = 10000 for the Voynich, 2000 inside controls.

## Controls (ZL layout only)

- Latin: dl/bible/Latin.xml, verse text in order, lowercased, accents stripped, letters a-z.
- One pour: every line of every eligible paragraph on every eligible page takes as many consecutive
  Latin words as the ZL line has. Pour k+1 starts where pour k stopped. 20 pours.
- Plant: each word of a page-head line is replaced with probability .14 by a Latin word that holds
  p or f, drawn from all such tokens. Uniform: every eligible page. Herbal-only: section H pages.
- Added D: planted D minus unplanted D over all B pages of the tested sections, mean over pours.
- Counts over 20 pours of p <= .05: no plant het A, het B, recipe (B, S) excess; uniform recipe
  excess, het A, het B; herbal-only het B. Bars as the report states them.

## Tolerances (issue #1061)

- Page counts, shares, D, Q: exact to the last printed digit.
- Draw-based (p, CI end, control count, added D): |T418 - own| <= 4 sqrt(SE_t^2 + SE_own^2) + half
  the last printed digit.
  - p: SE = sqrt(p(1-p)/n). SE_t = own SE x sqrt(own N / target N), target N as T418's code ran it,
    once read.
  - p or share at 0, 1 or the floor 1/(N+1) in either run: both SE from the pooled value,
    pbar = (hits_t + hits_own + 1) / (n_t + n_own + 2), SE = sqrt(pbar(1-pbar)/n).
  - CI end: SE from own bootstrap order statistics at rank q N +/- sqrt(N q(1-q)), half their gap.
    SE_t = own SE x sqrt(own N / target N).
  - Control count: share over 20 pours as above, times 20.
  - Added D: SE = sd over pours / sqrt(20), both runs.

## Which rows decide

Deciding: every number F449 states, and the matching 4-decimal rows of the report: per-section pages,
head and later shares, D, excess p and CI for the tested sections in ZL and IT2a; the four Q and p;
the seven control counts.
Reported, not deciding: untested sections (A S, A T, B C, B T).

## Decision

- supported: every deciding value matches, the control outcomes follow, and the call follows.
- refuted: a deciding value fails under the reading being judged, with a concrete case.
- undecided: a check cannot run.
- Control outcomes: each count is compared with its bar. F449 puts the herbal-only plant at its bar
  (10 of 20). An own count on the other side of a bar but within tolerance is reported as "on the
  bar" and does not refute by itself. The call is "undecided" either way (failed control or weak
  power).

## Order of work

1. Commit and push this plan.
2. Run the own reading above; commit its numbers.
3. Read T418's code. List each step the plan left open or took differently in unstated.csv. Judge
   under the code's convention, with its loader as it ran when logged if only that reproduces the
   logged values; report the committed loader's values beside them.
4. Run twice, cmp the outputs.
