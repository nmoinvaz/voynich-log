# T1721: recount of T699 (F781)

**Verdict: supported.** All 13 deciding checks match, the gates follow and the call is favored.

The support is narrower than a full rebuild. The reports do not define the generator, so T595's pair
and the 12 trait functions were inherited from the reviewed code. They were not recounted.

## Deciding values

| Value | Target | Recount | Tolerance | Match |
|---|---:|---:|---|---|
| ZL B D | -.245 | -.245 | .0005 | yes |
| Band | -.294 to -.196 | -.294 to -.196 | .0005 | yes |
| p 1, median D | -.277 | -.277 | .0005 | yes |
| p 1, traits kept of 12 | 12 | 12 | exact | yes |
| p 0, median D | -.092 | -.092 | .0005 | yes |
| p 1, lowest and highest seed D | -.296, -.218 | -.296, -.218 | .0005 | yes |
| p 1, respelled continuing lines | 21.8% | 21.8% | .05 points | yes |
| p 1, median paragraph-final D | -.117 | -.117 | .0005 | yes |
| p 0 texts equal T595's (seeds) | 5 | 5 | exact | yes |
| Texts that read back | 15 | 15 | exact | yes |
| Call | favored | favored | exact | yes |

[checks.csv](checks.csv) compares 213 numbers, including text hashes, per-seed D, overrun counts and
missed traits. None differs. The stated seeds and Python's `random` reproduce the texts exactly, so no
draw-based tolerance was needed. The current committed loader convention (braces keep their letters)
reproduces the values.

## Blind stage

[blind.csv](blind.csv) was pushed before any reviewed script was read. Only the Voynich values could be
counted. ZL B came out at -.2407 against -.245. IT2a B matched at -.3525. The generator rows could not
run.

The cause of the blind miss is a step the reports leave out: a word with a sign outside a-z is
unreadable and drops out of the line's lengths and the vocabulary. Adding that rule to the blind loader
gives -.2458. The other loader conventions close the rest. See [unstated.csv](unstated.csv).

## Independence

- Written for this recount: the transcription loader, D, the margin step, the trait keep rule, the
  respelled share, the band and the gates. All but the blind loader follow the reviewed code's
  conventions, read after the blind push.
- Inherited: T595's desk (with everything it imports), its place function, patched here with my own
  three edits, the trait values and trait bands, and T595's stored B texts for the p 0 gate.

## Slips and weak points in T699

1. **plan.md contradicts its own trait rule.** After "kept if n >= min(n0, 4) and lost if
   n <= n0 - 2" it says neither is possible when n0 < 4, so such a trait is not kept. Both are possible.
   Halves MI has n0 = 1 and word-pair MI n0 = 2. Read literally, p 1 keeps 10 of 12 and no arm is
   favored. The task row, T478's rule and T699's code apply the formula only, which gives 12. The
   verdict here follows the formula.
2. "All 12 kept" includes halves MI held on 1 seed of 5 and word-pair MI on 3 of 5. report.md says this.
3. The reports do not define the pair, so T699 cannot be rebuilt from its own files.
4. The respelled share counts every non-final line of a paragraph, not only the lines D scores.
   The reports say "continuing lines" without saying which.

## Commands

Python 3.14, standard library only, `nice -n 10`, from the worktree. `<research>` is the
voynich-research checkout and `dl` the data folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1721_blind.py` | 0 |
| `scripts/t1721_all.sh <research> dl <scratch> <out> 0`, twice | 0, 0 |
| `scripts/t1721_all.sh <research> dl <scratch> <out> 1` | 0 |
| `scripts/t1721_all.sh <research> dl <scratch> <out> 2` | stopped by me after 3 of 15 texts |
| `PYTHONHASHSEED=2,3,4 python3.14 -B -s scripts/t1721_run.py <research> dl <scratch> 1 980 <out>` | 0, 0, 0 |
| `python3.14 -B -s scripts/t1721_report.py` | 0 |

The two seed 0 runs are byte-identical, and so is the full seed 1 run. The p 1 text at seed 980 under
hash seeds 2, 3 and 4 gives the same record byte for byte, as do the three p 0 texts finished under
seed 2. The full passes under seeds 2 to 4 were cut: the machine's load was near 400 and each text took
minutes.

## Exposure before the blind push

Issue #1327; the Markdown files of results/t699 and results/t695 and the heads of t695's two logs; the
T699 and T695 rows and the header of tasks.csv; file names in results/t699, results/t695 and dl/; the
repository's standing instructions and an index of earlier session notes, which hold nothing on T699 or
T695. No t699 or t695 script or JSON was opened.
