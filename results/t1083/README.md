# T1083: replay of T553

**supported.** T553's committed scripts, rerun unchanged on their own seeds, reproduce every number in F630 and in
`results/t553/`. All 60 texts and layouts are byte-identical. All of T553 was replayed, not a subset.

## Commands

From the worktree root. WORK is an empty scratch folder. SLOTDL is set out in `plan.md`, amendment 1.

| Command | Exit | Time |
|---|---:|---:|
| `sh scripts/t1083_run.sh WORK` (first attempt, missing input, `attempt1.log`) | 1 | 4 s |
| `sh scripts/t1083_run.sh WORK SLOTDL` | 0 | 85 s |
| its step `t553_h2_revisions.py` (`replay/run.log`) | 0 | 73 s |
| its step `t553_report.py` (`report.log`) | 0 | 1 s |
| its step `t553_explore.py` (`explore.log`) | 0 | 11 s |
| `nice -n 10 python3.14 -I -B scripts/t1083_compare.py` (`compare.log`) | 0 | |

`steps.log` holds each step's full command.

## Departures

- `dl/t463_v4j` is not on this Mac. T518's classifier control reads Zattera's concordance from it. The public
  repository was fetched at the commit in `results/t463/sources.md` into a scratch SLOTDL, and the hashes match.
- `python3.14 -P -s -B`, not `-I`: two scripts assert that `PYTHONHASHSEED=0` is read.
- No script was patched and no worker limit was added. `results/t553/` was not written.
- `t1083_compare.py` first flagged 20 tokens in `t553.md` and `t553.svg`. It was then extended, after the
  output was seen, to check the hand-written numbers and to set aside the host footnote. The two differences:
  - `results/t553/t553.md:139-148` is a hand-written exploratory section. No script writes it. Its numbers are
    recomputed from the replay below.
  - `t553.svg:156` differs only in the host: logged Apple M5, 32 GB, macOS 27.0.1; replayed Apple M5 Pro, 48 GB,
    macOS 27.2.1.

## Compared

`numbers.csv` lists all 3,996 compared numbers and values, one row each, with logged and replayed. `texts.sha256`
holds the hashes of the replayed texts. The r 0 and `replace` texts were compared against commit 17f2065.

| Texts and layouts | Byte-identical |
|---|---:|
| verdict | 20 of 20 |
| r0 | 20 of 20 |
| replace | 20 of 20 |

| File | Result | Numbers equal |
|---|---|---:|
| `controls.md` | byte-identical | 348 of 348 |
| `t553.md` | script output identical; lacks the hand-written section | 811 of 811 |
| `explore.md` | byte-identical | 59 of 59 |
| `t553.svg` | only the host footnote differs | 928 of 928 |
| `run.log` | same lines, other order | 789 of 789 |
| `t553.json` | all values equal, entries in another order | 969 of 969 |
| `explore.json` | byte-identical | 60 of 60 |

| F630 number | Logged | Replayed | Match |
|---|---|---|---|
| B median h2, T535 draw | 2.246 | 2.246 | yes |
| B median h2, pair rule | 2.208 | 2.208 | yes |
| h2 bar | 2.146 | 2.146 | yes |
| Voynich B h2 | 1.996 | 1.996 | yes |
| verdict | refuted | refuted | yes |
| drift matched, B/A | 5/5 | 5/5 | yes |
| median misses, B/A | 1/2 | 1/2 | yes |
| h2 chars, B/A | 2.208/2.191 | 2.208/2.191 | yes |
| T535 h2 chars, B/A | 2.246/2.211 | 2.246/2.211 | yes |
| drift rho, B/A | +.220/+.221 | +.220/+.221 | yes |
| split share %, B/A | 26.8/16.3 | 26.8/16.3 | yes |
| types per 10k, B/A | 3,058/3,187 | 3,058/3,187 | yes |
| edge MI excess, B/A | +.240/+.126 | +.240/+.126 | yes |
| edits per quire, B/A | 17.0/16.9 | 17.0/16.9 | yes |
| r 0 B h2 | 2.157 | 2.157 | yes |
| pair rule minus T535 draw, B/A | -0.026/-0.012 | -0.026/-0.012 | yes |
| unit weights give T535 B 610 (lines, layout) | True/True | True/True | yes |
| r 0 texts without drift | 10/10 | 10/10 | yes |
| lowest reader accuracy | 99.32% | 99.32% | yes |
| B seed 730 misses | types | types | yes |

| Hand-written number | File | Logged | Computed | Match |
|---|---|---|---|---|
| r 0 / T535 draw / pair rule, B h2 | `t553.md` | 2.157/2.246/2.208 | 2.157/2.246/2.208 | yes |
| paired change, B/A | `t553.md` | -0.026/-0.012 | -0.026/-0.012 | yes |
| seeds lower, B/A | `t553.md` | 4/4 | 4/4 | yes |
| pair rule removes under half the revisions' cost | `t553.md` | True | True | yes |
| unrevised tables above the 2.146 bar | `t553.md` | True | True | yes |
| base h2 against Voynich B | `t553.md` | 2.157/1.996 | 2.157/1.996 | yes |
| replace arm B h2 | `t553.md` | 2.211 | 2.211 | yes |
| A median misses, replace/full | `t553.md` | 3/2 | 3/2 | yes |
| T535 B h2 with revisions | `plan.md` | 2.187-2.283 | 2.187-2.283 | yes |
| T535 B h2 with r 0 (from results/t535, not rerun) | `plan.md` | 2.145-2.155 | 2.145-2.155 | yes |
| T535 fallback draws in B (from results/t535, not rerun) | `plan.md` | 86-95 | 86-95 | yes |
| T535 edits in B (from results/t535, not rerun) | `plan.md` | 122-139 | 122-139 | yes |

3,996 numbers and values compared, 0 differ
