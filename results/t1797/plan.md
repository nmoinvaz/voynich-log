# T1797 plan

The rule is issue #1405, with its amendment of 2026-12-24. This file fixes what the rule leaves open.
It was committed before any value it judges. It measures order only. No head is decoded.

## Units and loader

- `scripts/t889_order.py` at 2e21ecc6, imported unchanged: `paragraphs`, `recipes`, `key`, `codes`.
- Recipe paragraphs: P-locus paragraphs on `$I=S` pages. 292 in ZL3b, 298 in IT2a.
- Head: two-unit key of the paragraph's first word. Line-2 opener (placebo): the same key of line 2's first
  word, for paragraphs that have a line 2 (292 and 291).
- Files: the loader reads `voynich_20261028/data/{reading}-n.txt` of voynich-research. Those are
  byte-identical to `dl/ivtff/{reading}-n.txt`:
  - ZL3b `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`
  - IT2a `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`
- Pages: 25 in file order, in both readings: f58r, f58v, f103r to f108v, f111r to f116r. So f58v neighbors
  f103r, and f108v neighbors f111r. Every page has at least one line-2 opener.

## Statistic

- Gap: per page, the share of each head key. The chance that heads of two pages match is the dot product of
  their shares. The gap is its mean over the 24 neighboring page pairs, less its mean over all page pairs.
- Placebo gap: the same for line-2 openers. D is the heads' gap less the placebo's.
- Null: 100,000 shuffles of page order, each applied to heads and openers together.
- p = (shuffles with gap >= observed + 1) / 100,001. p_D the same for D, with a 1e-12 tie tolerance. Both as
  `between()` computes them. `between()` fixes 2,000 shuffles, so `scripts/t1797_order.py` repeats it with
  100,000, calling the imported `neighbor_gap`.

## Seeds

| Use | Seed |
|---|---|
| Naibbe keys | `random.seed("1797")` before each arm builds them |
| Gate arms | the forecast's own: `default_rng(seed)` for keys, `default_rng(20000 + seed)` for shuffles |
| Manuscript page shuffles | `Random("1797:between:{reading}")` seeding numpy |
| Manuscript within-page shuffles | `Random("1797:within:{reading}")` seeding numpy |
| Herbal A page shuffles | `Random("1797:herbalA-{heads}:{reading}")` seeding numpy |

## Controls (gate)

On the ZL3b layout with generated keys, using the forecast's arms through its own `main`. The gate replaces
each manuscript line with an empty value, so no manuscript key can be formed.

| Arm | Seeds | Pass bar |
|---|---|---|
| sorted list (positive) | 100 to 104 | supported 5 of 5 |
| page habit .5 (negative) | 100 to 104 | supported 0 of 5 |
| generator (negative) | 20 to 24 | supported 0 of 5 |

The two negative arms together: supported 0 of 10.

## Decision rule

Per reading:

- supported: p <= .005 and p_D <= .01
- refuted: p > .05 and p_D > .05
- else undecided

Verdict: **supported** if both readings read supported. **refuted** if both read refuted. Otherwise
**undecided**.

## When to abstain

- A gate bar is missed: **control-failed**, and no manuscript key is scored.
- The manuscript's counts differ from T889's (paragraphs 292 and 298, openers 292 and 291, adjacent head
  matches 42 and 41, opener matches 21 and 21): stop and report. No verdict.
- Two runs differ in any output byte: stop and report.

## Beside, not deciding

- Within-page statistic: the forecast's `test()`, with 100,000 shuffles of paragraph order within each page.
- Gaps and D by page distance 1 to 4, against the same page shuffles.
- Head keys shared by each neighboring page pair, as two-unit EVA strings.
- Herbal A (`$I=H $L=A`), same statistic, pages in file order with other pages skipped. Two forms: all
  paragraph heads of a page, and only its first paragraph's (T889's herbal A heads). A page with no line-2
  opener in the form used is left out.

## Order of work

1. Commit and push this plan and the script.
2. `t1797_run.sh gate`, twice (`PYTHONHASHSEED` 0 and 1). Commit and push the gate outputs.
3. `t1797_run.sh run`, twice, only if the gate passes.

## Caveats carried from the issue

- A list less than about 75% sorted mostly reads undecided or refuted. refuted rules out only a nearly
  complete sorted order.
- Pages follow the present binding. A misbound bifolio breaks neighbors.
- T889's whole-section excess sits between the 75% and 100% arms of the forecast.
