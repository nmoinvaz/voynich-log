# T1596 · Re-audit of T748

**Undecided.** T744's sample cannot be rebuilt from the documents the audit allowed, so the
independent check did not run as specified. There is no concrete failing case against T748.
Replayed after the census with T637's glyph table, every number in F844 matches.

[Plan](plan.md) · [Checks](checks.csv) · [Unstated steps](unstated.csv) ·
[Census](census.csv) · [Counts](counts.csv) · [Replay](replay/counts.csv)

## The independent census

The sample built from the reports meets T744's line, shared-mark and comma counts. It misses
the separator total (2,056 against 2,064) and the four expected values ([gate](gate.csv)).
363 of its 379 sites are also T748's, and 16 differ on each side ([list](sample_diff.csv)).

| F844 number | T748 | Own sample | Replay |
|---|---:|---:|---:|
| 1998 shared comparable | 244 | 243 | 244 |
| 1998 shared commas | 9 | 6 | 9 |
| of which Stolfi's | 8 | 5 | 8 |
| of which Landini's | 1 | 1 | 1 |
| 1998 ZL commas | 10 | 7 | 10 |
| 1998 ZL commas comparable | 353 | 351 | 353 |
| ZL 1b and 1c, shared | 258 | 258 | 258 |
| ZL 1b and 1c, all | 374 | 374 | 374 |
| ZL 1r, 2b and 3a, shared | 261 | 261 | 261 |
| ZL 1r, 2b and 3a, all | 379 | 379 | 379 |

The ZL edition counts hold on the own sample. The 1998 counts depend on which lines are
sampled: across the five near samples with 226 or 227 lines they run from 5 to 9 shared
([near samples](near.csv)).

No site is ambiguous on either sample. Searching only the same folio, or ignoring case,
changes no count ([variants](variants.csv)).

## The replay

[t1596_replay.py](../../scripts/t1596_replay.py) rebuilds the lines with T744's rules and
runs the committed census code on them. It was written after unblinding and is not
independent. All published T744 selection values then match ([gate](replay/gate.csv)).
All 52 checks pass, including every cell of T748's `marks.csv`, every row of its `loci.csv`
and `tables.md`, and its early positives.

## The decision rule

"Separate" fails: 9 of 261 is 3.45%, below 50%. "Copied" turns on one reading. T748 counts
only a documented earlier absence in a ZL-line file, finds no such file, and fixes that
count at 0 (`scripts/t748_marks.py:208`). If a mark merely missing from every older cached
file counted, 252 of 261 (96.6%) would pass the 90% bar. Counting compared sites alone,
235 of 261 (90.04%) would still pass. T748's plan and README state its reading. The T1596
plan adopted it, so that choice was not blind.

## Unstated steps

| Step | Effect |
|---|---|
| v101 to EVA glyph table (T637's). The T744 report names it but records no table | The whole gap between the two samples |
| "Fully readable" means every word matches `[a-z]+` | None |
| Glyphs compared as `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` or one letter | None |
| Rosettes lines left out of the sample | None |
| 1998 drawing breaks and `%` fillers block a match (in T748's plan) | None |
| Unique match within one record over the whole file (in T748's plan) | None |
| "Appear first" needs a documented absence | Decides copied against undetermined |

## Text slips

None found in T748's README or results. Two caveats in F844 (`findings.csv:845`) read more
broadly than its numbers. Neither changes a number or the verdict.

1. "ZL's marks appear in public only after Claston's release". This holds for ZL's own
   files. A 1998 reading already has a comma at 9 of the 261 shared places.
2. "The 1998 files mark almost no doubtful spaces". This holds overall: 939 of 101,955
   separators in `text16e6`. It does not hold for Stolfi's reading there, at 907 of 8,986.
   That reading is compared at only 24 of the 261 shared sites, and has a comma at 8.

## Commands

[t1596_run.sh](../../scripts/t1596_run.sh) runs them all, from the worktree root:
`sh scripts/t1596_run.sh <dl> <scratch>`. Python 3.14, standard library, `-I -B`, one
process at `nice -n 10`. Two runs gave byte-identical files and logs.

| Command | Exit |
|---|---:|
| `t1596_hash.py . <dl>` | 0 |
| `t1596_sample.py . <dl>` | 1, the gate is not met |
| `t1596_census.py . <dl> results/t1596` | 0 |
| `t1596_near.py . <dl> results/t1596` | 0 |
| `t1596_replay.py . <dl> results/t1596/replay` | 0 |
| `t1596_checks.py . <dl>` | 0 |
| `t1596_effects.py . <dl>` | 0 |
| `t1596_html.py <dl>` | 0 |
| `t1596_readers.py <dl>` | 0 |
| `t1596_extra.py . <dl>` | 0 |
| `t748_verify.py <dl>`, then `cmp` with `early.md` | 0 |

The glyph table behind the own sample comes from `t1596_map.py <dl> > v101_map.csv`.
The search for a sample meeting the gate was exploratory and is not committed. Its result
is `sample_rule.json`.

## Limits and deviations

- The nine cached editions match their SHA-256 values. T748 records those only in
  `sources.md`, not in its README, so a script tested for membership without showing text.
  The cached HTML pages, `ZL3b-n.txt` and `GC2a-n.txt` have no recorded hash.
- The issue names another machine and Python 3.10. This run used Python 3.14 on macOS.
- Before the census, no T748 or T744 script or other T748 result file was opened. T748
  does import modules read in earlier tasks: `mx`, `scorecard`, `vx`, `t042_syllables`,
  `t117_122`, `t130_133`, `t156_161`, `t162_169`, `t184_192`, `t193_200`, `t252_joins`,
  `t325_oddity_screen`, `t328_gap_junction`, `t348_vertical_avoid`, `t357_null_audit`,
  `t374_end_knows`, `t375_final_forms`, `t380_reset_without_forms`, `t389_panel`,
  `t414_load`, `t414_p1b`, `t646_explore`, `t646_run`, `t667_length` and `t693_hands`.
- The cached notes page calls the LZ transliteration unpublished, which supports F844.
  The page T748 cites for it, `transcr.html`, is not cached.
