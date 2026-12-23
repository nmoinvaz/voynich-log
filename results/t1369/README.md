# T1369: recount of T133's odd and even word positions

**Verdict: supported.** All 20 deciding values pass and the call is interleaving-like. This holds
under the reading T133 ran with, which deletes letters inside {...}.

One claim in F131 is wrong for T133's own draw: A words are not above all 200 splits (199/200).
The rule asks for above the 99th percentile, so 99.5% still meets it.

## Recount against T133

Logged-era reading, own random draws (`checks.csv`).

| Row | Real T133 / recount | Split mean T133 / recount | Ratio T133 / recount | Percentile T133 / recount |
|---|---|---|---|---|
| A lines | .00047 / .00047 | .00066 / .00068 | .71 / .69 | 18% / 10.5% |
| A words | .00125 / .00125 | .00066 / .00069 | 1.89 / 1.81 | 100% / 100% |
| B lines | .00022 / .00022 | .00031 / .00031 | .72 / .72 | 17% / 14.5% |
| B words | .00060 / .00060 | .00025 / .00025 | 2.38 / 2.38 | 100% / 100% |

With T133's seed (3), the same parse gives every printed value (`recount_seed3` column). T133's
script, run unedited through `scripts/t796_rerun.py discard`, reproduces `results/t130_133.md`
byte for byte.

The committed reader keeps braced letters and no longer gives the report's numbers:

| Row | Report real | Committed real |
|---|---:|---:|
| A lines | .00047 | .00045 |
| A words | .00125 | .00119 |
| B lines | .00022 | .00019 |
| B words | .00060 | .00064 |

The call is the same under it.

## Text slips

1. `findings.csv:132`: "both above all 200 splits", and "more than any random split". T133's own
   draw puts A words above 199 of 200 (`original_share.log`). My draw gives 200 of 200, so the
   share passes its tolerance. The claim depends on the draw.
2. `results/t130_133.md:20`: "100%" is 99.5% rounded.

Two reproduction traps, not slips. `scripts/t130_133.py:12` reads
`voynich_20261028/data/ZL3b-n.txt`, which is not in the repo. Line 19 changed after T133 was
logged.

## Unstated steps

The report and task row state none of these. The judged numbers take the code's side. Effects are
measured by switching one step back to the plan's choice (`unstated.csv`).

| id | Step | Plan | Code | A words real | B words real |
|---|---|---|---|---|---|
| U1 | letters inside {...} | keep | delete | .00119 | .00064 |
| U2 | words holding ?, @nnn; or other marks | strip the marks | drop the word | .00124 | .00062 |
| U3 | glyph unit | EVA letter | cth, ckh, cph, cfh, ch, sh as one | .00075 | .00058 |
| U4 | pages with a language | all | f-numbered only (no fRos) | same | same |
| U5 | paragraph start | <%> | <%> or an @ locus | same | same |
| U6 | odd and even lines numbered | over all page lines | after dropping starts | same | same |
| U7 | shortest line in word test | 3 words | 4 words | .00124 | .00061 |
| U8 | random split | keeps group sizes | coin flip per unit | same | same |
| | judged value | | | .00125 | .00060 |

U3 matters most: with single EVA letters, A words fall to .00075 and the A share to 92.5%. U6
moves the A lines real value from .00047 to .00061. U4, U5, U6 and U8 cannot move the word test's
real values.

The plan and code agree on: P loci only, first alternative, comma and <-> split words, JS in bits,
share counted strictly below, glyphs pooled per language.

## Blind pass

Counts under the plan's choices were pushed (1318cd74) before T133's code was opened
(`blind_checks.csv`, `blind_counts.json`, `blind_run.log`). Real B words matched (.00060). The
other three real values did not. The call was interleaving-like.

## Independence

- The T1351 runner on this machine read `zl_lines`, `vx.py` and `t156_161.py`. **`zl_lines` is
  T133's loader** (`scripts/t130_133.py:9`). T1358 read `t170_176.py` and `t162_169.py`, which use
  it.
- I did not open any of them during this task before the blind push. The blind parse differs from T133's
  in eight steps, so I see no sign of carryover. That does not rule it out.

## Run

macOS (Mac mini), python3.14 -I -B, standard library, one process, nice -n 10. The issue names
surface-laptop-4 and Python 3.10; the coordinator assigned this machine and version.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1369_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt > results/t1369/run.log` | 0 |
| `python3.14 -I -B scripts/t1369_original_share.py REPO ~/Source/voynich-log/dl > results/t1369/original_share.log` | 0 |
| `python3.14 -B scripts/t796_rerun.py REPO ~/Source/voynich-log/dl/bible ~/Source/voynich-log/dl discard t130_133 \| diff - results/t130_133.md` | 0 |

REPO is a scratch folder holding a copy of `ZL3b-n.txt` at `voynich_20261028/data/`. The first two
commands ran twice, and `cmp` finds every output identical.
