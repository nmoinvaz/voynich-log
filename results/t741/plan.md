# T741 · Do doubtful spaces lean toward the outer edge or the line's end?

[Issue 344](https://github.com/nmoinvaz/voynich-log/issues/344). Exploratory reading of transcriber marks. Written before
any observed value.

## Leaves

Single leaves of ordinary size only, listed from ZL3b-n's paragraph pages before any mark is counted. A page is
excluded if its name has a panel number (or is `fRos`), or if ZL's header notes that it joins two panels (f101r,
f101v). A leaf that only shares its sheet with a foldout (f69, f57, f66) stays.

Excluded, 33 pages with 487 paragraph lines: f67r1 f67r2 f67v2 f68r1 f68r2 f68v3 f68v2 f70r2 f85r1 f85r2 fRos f86v4
f86v6 f86v5 f86v3 f89r1 f89r2 f89v2 f89v1 f90r1 f90r2 f90v2 f90v1 f95r1 f95r2 f95v2 f95v1 f101r f101v f102r1 f102r2
f102v2 f102v1.

Kept, 174 pages (88 recto, 86 verso) with 3,643 paragraph lines.

Added before the gate ran: T727's reader does not read `fRos`, so the loader meets 32 of the 33 excluded pages (476
lines). The kept pages are unchanged.

## Marks and positions

ZL3b-n primary, GC2a beside (converted, as T727). Gaps are T735's: `t735_lines.gaps` over T727's readers, matched to
ZL's paragraph lines by page and line number. A mark is a doubtful space (a comma).

A mark's position is its index among its line's eligible gaps, 0 for the first and 1 for the last. A line with one
eligible gap has no position and is dropped. The usable gaps of a page are the eligible gaps of the lines kept.

Every line's positions average .5, so every page's exchange expectation is .5. A mark's excess is its position minus
.5.

## Statistics

Per reading, over all kept pages:

- **D**: mean excess of recto marks minus mean excess of verso marks. A recto's outer edge is the line's end and a
  verso's is its start, so wear gives D above 0.
- **Pooled excess**: mean excess of all marks, recto and verso together. A lean to the line's end gives it above 0.

Null: exchange each page's marks uniformly among its usable gaps, 10,000 draws, Random(741), pages in source order.
Report the null mean, SD and two-sided p (share of draws at least as far from the null mean, one added to both
counts). Intervals: 2,000 draws of whole pages with replacement, Random(741), central 95%.

## Gate

For each reading, 20 copies with Random(741) restarted per cell. A copy first exchanges marks within each page, which
removes any real lean. Recto marks then move to the next free gap later in their line, and verso marks to the next
free gap earlier, one move at a time on a mark drawn at random, until each side's mean position has moved by at least
.025. So D has moved by .05, plus less than one move on each side. A copy is detected if its D interval lies above 0.
A reading with fewer than 16 detected is untestable.

Beside, not part of the rule: how many unmoved copies lie above 0, and how many lie within -.05 to .05, which shows
whether "writing" can be reached.

## Verdict

1. **Untestable** if either reading fails the gate.
2. **Wear** if both readings' D intervals lie above 0.
3. **Writing** if both D intervals lie within -.05 to .05 (ends included) and both readings' pooled excess intervals
   lie above 0.
4. **Mixed** otherwise.

## Beside (descriptive)

- **Top and bottom lines**: marks on a page's first paragraph line, and on its last, over the count expected from the
  page's exchange (marks times the line's share of usable gaps). Page interval on observed over expected. Top, bottom
  and both, on pages with three or more kept lines. T735 found paragraph-final lines get fewer marks, so the bottom
  line is confounded with that.
- **Currier A and B** (ZL's `$L`): D, pooled excess and their gates.
- **Last gap alone**: D and pooled excess with "the mark is on the line's last gap" in place of position, less the
  page's expectation (kept lines over usable gaps).
- **Leaves**: D's interval resampling whole leaves (recto and verso together) instead of pages.
- **Side means** and counts of pages, lines, gaps and marks by side.

## Checks

The loader's per-line gap and mark counts equal `t735_lines.read`'s for every line it keeps, and T680's comma totals
hold (2,460 and 2,242). Fixtures cover position, the one-gap drop, page exclusion, D's sign, the exchange, the page
draws, the gate's move and the verdict, each with a planted fault that must fail.
