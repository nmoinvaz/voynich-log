# T1785 plan: powered rerun of T1783

Issue #1391. Written before any IT2a or control value. Measure only, no decoding.

## Question

Is page topic a larger part of the link between neighboring words in Voynich pages than in texts where a page treats one plant or one dish?

## As T1783

Everything in [../t1783/plan.md](../t1783/plan.md) at ceaec744 holds except the three changes below. `scripts/t1785.py` imports T1783's scripts unchanged; the run script stops if they differ from ceaec744.

* **Statistic.** Topic share = 1 - beyond / link, from `measure()` of `scripts/t1776_explore_page.py`. `link` is mutual information of neighbors in a line minus its mean over whole-text shuffles of the right words; `beyond` subtracts the mean over shuffles within each page.
* **Texts.** IT2a A and B (deciding), Macer, Dioscorides and Apicius (controls), ZL3b beside. First 11,000 words or all. Sources, SHA-256, units, lines and word splitters as T1783.
* **Pages.** Whole units grouped to IT2a's mean words per page, A and B apart. Natural pages beside.

## Changes

| setting | T1783 | T1785 |
|---|---|---|
| shuffles per share | 5 | 20 |
| seeds | 1783 to 1787 | 1785 to 1789 |
| positive control's bar, share rise | .10 | .04 |

The shuffle count is changed by rewriting `range(5)` and the two `/ 5` in the script's text in memory, each checked to occur once, and the count of shuffle calls is checked.

## Gate and power forecast, before any IT2a or control share

1. **Pairs.** Each control has at least 3,000 neighbor pairs.
2. **Positive control.** The page-bound plant raises the Latin Bible's topic share by at least .04 in all 5 seeds, at both page sizes. For seed s the plant is `random.Random(s + 1000)`.
3. **Negative control.** Latin Bible lines dealt to pages at random (`random.Random(s + 2000)`): |share| at most .05 in all 5 seeds, both page sizes.

Any failure: **control-failed**, and the manuscript is not scored.

The gate is not blind. T1783 saw the plant raise the share by .054 to .098, and seeds 1785 to 1787 plant the same words here. It is very likely to pass.

## Decision rule

A text's share is the mean of its five seeds' shares. Unrounded values are compared, each section against the controls paged to its size.

* **Supported:** IT2a's share in A and in B is each above every control's by more than .03.
* **Refuted:** IT2a's share in A or in B is at or below the highest control's.
* **Undecided:** otherwise. Also if any deciding share is undefined (`link` of 0 or less in any seed).

## Not deciding

ZL3b, the T1776 full merge, natural pages, and single seeds.

## Commands

    scripts/t1785_run.sh gate
    scripts/t1785_run.sh score

Each runs its step twice with `python3.14 -I -B` at `nice -n 10` and compares the outputs byte for byte.
