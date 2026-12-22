# T784 plan: do adjacent paragraphs on a page match in size? (exploratory)

Issue #387, branch runs/i387-t784 from origin/main (9e7c2773). Runner dh170. Frozen before the gate and before any observed count. Script: `scripts/t784_pairsize.py` (selftest, gate, score).

## Rule (issue body, with the fixes below)

Exploratory. An unstratified count over all pages was seen before the rule was fixed: 111 of 530 adjacent pairs equal against a null mean of 71, with quire 20 holding 262 of the 530 pairs. The registered count (stratified, quire 20 out) has not been seen.

* Readings: ZL3b-n primary, IT2a-n beside. Hands from `$H`, language from `$L`, illustration type from `$I`, quire from `$Q`.
* Units: paragraphs in P loci, from `<%>` to `<$>`; size is the number of lines. A pair is two adjacent paragraphs on a page with 2 or more.
* Statistic: adjacent pairs with equal line counts (lag 1).
* Base 1: paragraph sizes exchanged among the paragraphs of the same `$H` x `$L` x `$I` stratum, keeping each page's paragraph count.
* Base 2 (page scale held): the same exchange, among pages of the same stratum whose total paragraph lines fall in the same bin.
* 20 bases per cell and base, `random.Random(784)` started fresh for each reading, base and cell: first the 20 unplanted bases, then the 20 planted bases (each base, then its plant draws).
* Bar: 95th percentile (linear) of the 20 unplanted bases. Present if the observed count is above the bar.
* Plant: on each planted base, for each adjacent pair in order, the second paragraph is set equal to the first with chance q = .15. Gate: planted count above the bar in 16 of 20, per cell and base. A failing cell is untestable.
* Cells: pooled, hand 1 A, hand 2 B. Hand 3 B is under 10 pairs once quire 20 is out and is not scored; hands 3 A and 5 are not scored.
* Beside: pairs two apart on a page (paragraph i and i + 2), observed against the 95th percentile of the same bases' lag-2 counts. No plant and no gate for lag 2. IT2a the same way.

## Fixes made while writing the script (the rule left them open)

1. A page is used only if `$H` is 1 to 5, `$L` is A or B, `$Q` is not T (quire 20) and it has 2 or more paragraphs. Pages with `$H=@` or no `$L` are out.
2. Bin: total paragraph lines of the page divided by 3, rounded down, so two pages in a bin differ by at most 2 lines. The exchange moves sizes between pages, so a page's total after the exchange can leave its bin. A page alone in its (stratum, bin) keeps its own sizes in base 2. `counts_*.json` lists how many pages are alone, per cell.
3. Strata for a hand cell are the strata inside that cell. Each cell draws its own bases.
4. Quire 20 is read from `$Q=T`.

## Call (applied in this order, per reading)

1. untestable if the pooled gate fails under either base.
2. absent if pooled is not present under base 1.
3. page scale if pooled is present under base 1 and not under base 2.
4. planned blocks if pooled is present under both bases and both hands pass both gates and are present under both.
5. one hand's if pooled is present under both bases and exactly one hand passes both gates and is present under both.
6. untestable otherwise.

## Order of work

1. Commit this plan, `plan.sha256` and the script. `selftest` passes and five mutants fail it.
2. Run `gate` for ZL3b and IT2a (base 2 first, then base 1). It writes counts and gate files and never counts observed pairs. Commit them.
3. Run `score` (refuses unless the hash matches and every gate file exists).
4. Report with every table and one SVG. State that scaled bars proved lenient in T719 and T720 (Bibles clear them), and that the pairs-two-apart check is the only dose check.
