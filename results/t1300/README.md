# T1300 · An independent recount reproduces T623 once its unstated steps are fixed

**Supported, with a plan defect.** Rebuilding T623's label sets, matching, contrasts and
shuffle p values from its plan, README, t623.md and F696 alone did not reproduce them.
After taking the reviewed code's conventions for the steps the plan leaves unstated, all 97
checks pass, including every deciding value. The plan cannot be recounted on its own.

| Stage | Conventions | Checks | Fail | Deciding fail |
|---|---|---:|---:|---:|
| 1 | mine, from the plan text only | 95 | 94 | 41 |
| 2 | the reviewed code's | 97 | 0 | 0 |

`checks.csv` lists every check with the t623.md line of the reviewed value. The 94 stage 1
failures are the cost of the unstated steps below. They are plan defects, not failures of
T623's numbers.

## What was recounted

Stage 1 was written and its counts hashed (`stage1.sha256`) before any T623 or T385 script or
log was opened. Stage 2 then adopted the reviewed conventions, listed below, in a separate
script. Everything else is my own code: the matching cells, the contrasts, the shuffle, the
synthetic controls and the checks. Stage 2's tokenizer, paragraph breaks, recipe sampler and
band edges follow the reviewed code's, so agreement tests the matching, contrast and shuffle
logic and the counts, not those parse choices.

Deciding values, ZL3b and IT2a (all match):

| Reading | Group | Matched / eligible | Same labels, bands | Both | Change | p T623 | p mine (4,999) | p mine (100,000) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZL | Pharmacy | 64/89 | −17.68 | −13.38 | +4.30 | .0082 | .0070 | .0063 |
| IT2a | Pharmacy | 67/92 | −15.23 | −7.84 | +7.40 | .0504 | .0430 | .0479 |
| ZL | Bath | 50/69 | −15.67 | −13.52 | +2.15 | .0098 | .0092 | .0089 |
| IT2a | Bath | 50/70 | −22.20 | −19.02 | +3.18 | .0006 | .0008 | .0007 |

- Counts and every contrast column (full bands, same labels with bands, first, last, both,
  change) in all ten rows match to two decimals, so the recipe sample draw reproduces.
- Each shuffle p is within 3 Monte Carlo SE of mine (largest gap 2.6 SE, IT2a pharmacy, in
  a 4,999-draw comparison). Against 100,000 draws, T623's four deciding p values sit within
  1.5 SE (exploratory, `pcheck.md`).
- The `p <= .01` and `<= -5 points` calls fall on the same side in all four deciding rows.
  ZL bath is near the cutoff (.0092 mine, .0098 T623, .0089 at 100,000 draws).
- The Change column runs from +2.15 (ZL bath) to +15.08 (ZL text): the prose "+2 to +15".
- Applying the plan's rule to my numbers gives "Undecided.": IT2a pharmacy p is above .01
  and the adjusted effect is not near zero.
- Controls: my own synthetic sample (two first/last pairs with opposite label fractions,
  band-only −.360, adjusted 0, plant recovered to −.20 within 1e-9, p .0002, an unmatched dummy
  drops out). `--mutate=no-plant` exits 1. These check my code, as T623's check its own.

Not checked: whether the reviewed conventions are the right ones, the T385b paragraph
selections beyond what the counts imply, or any claim about what labels name.

## Unstated steps

Each row is a step the T623 plan leaves open. "Effect" is the pharmacy result when only that
step is changed from the reviewed convention (`ablation.md`, no shuffle, exploratory).

| Step | Reviewed convention | Effect of the alternative I tried |
|---|---|---|
| Recipe sample | 200 draws; each shuffles the S-B paragraphs and takes them until the draw holds at least as many tokens as herbal B; a type's recipe share is the fraction of draws that contain it; seed 3855, one generator per reading, shared by all groups | One matched paragraph per draw: ZL same-labels −17.68 to −23.74, both −13.38 to −17.00 |
| Herbal B presence | 1 if the type occurs anywhere in H-B paragraphs, else 0 | My stage 1 used a per-paragraph fraction with one paired paragraph per draw; its contrasts were near zero (ZL pharmacy both −0.70). Not isolated by ablation |
| Frequency bands | counts 1, 2–3, 4–9, 10–29, 30+ in the reference | log2 bands: 66/89 and 64/92 matched; ZL both −12.62, IT2a −13.05 |
| Length bands | glyph count clamped to 3–7 | as above (changed with the frequency bands) |
| Reference text | paragraph words only (P loci), from pages that are not S-B, H-B, section P or the group's own label pages | adding other sections' labels: 71/93 and 71/96 |
| S-B and H-B | `$I=S` or `$I=H` with `$L=B` | not varied |
| Label groups | Pharmacy `$I=P` loci Lc, Lf; the others every `L*` locus on pages with `$I` Z, A or C, B, T | not varied |
| Eligible | label types with at least one reference token; peers are every other reference type | not varied |
| Paragraph breaks | `<%>` in the line or marker `@`, or a page change; `*` alone does not break | not varied |
| Glyph units | `cth ckh cph cfh ch sh`, else one letter | not varied |
| `[a:b]` | first alternative | not varied |
| `{..}` | braces removed, content kept | not varied |
| Other `<..>` | removed (inline tags and `<~>` are not separators) | `<~>` as separator: ZL both −13.38 to −13.28 |
| `<->` | word separator | not varied |
| Comma | word separator | not a separator: ZL 65/77, both −14.94 |
| Apostrophe | the word is dropped (it fails the `[a-z]+` test) | removed and kept: ZL both −13.38 to −12.89 |
| Words with `?` or `@` | dropped | not varied |
| Shuffle | seed 623, sampling the group's score list; my index sampling differs but agrees within MC error | p moves by up to .007 at 4,999 draws |
| fRos and other unusual page ids | pages must match `f\d+[rv]\d?` | not varied |

The steps most worth writing into a plan are the recipe sampler, the herbal-B presence rule,
the band edges and the reference text. Each moves a pharmacy contrast by a point or more or
changes a count.

## Files

```
scripts/t1300_recount.py    stage 1, blind conventions
scripts/t1300_recount2.py   stage 2, reviewed conventions (controls, ten rows, decision)
scripts/t1300_ablate.py     one step at a time (exploratory)
scripts/t1300_pcheck.py     100,000-draw p for the four deciding rows (exploratory)
scripts/t1300_checks.py     builds checks.csv
results/t1300/plan.md, stage1.sha256, stage1_counts.csv, stage1_recount.md,
  stage1_first_run_*, recount_reviewed.md, stage2_counts.csv, ablation.md, pcheck.md, checks.csv
```

Two runs of every script give byte-identical files. `stage1_first_run_*` is the first stage 1
run, hashed before the reviewed code was opened; its p column differed between runs because
a set was iterated unsorted. The rerun sorts it and changes no other column. Run each script
with `nice -n 10 python3 -I -B scripts/X.py dl/ivtff results/t1300`; the checks script takes
the six paths in its docstring. Total run time is about two minutes.
