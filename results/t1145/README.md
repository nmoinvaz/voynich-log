# T1145: does T457 reproduce on a replay of its own scripts?

Issue #748. Plan: `plan.md` (committed before any run). Replayed outputs: `replay/`.

## Verdict: supported

T457's committed scripts, run unchanged, give every decisive number of F720 and `t457.md` exactly:
the rule arm D (median .052, range .014 to .157, 0 of 20 over .4), the other seven arms, the Voynich
(.6276, null p .0001), controls C1, C4, C5 and the C3 median (.198) and pass flag. All 160 generated texts
have the same SHA-256 as T457's, and all nine `score_*.json` and `diagnose.json` are byte-identical.

**One non-decisive value differs.** C3 shuffle 9 scores .2492 here and .2600 in T457 (`controls.json` line
43 against line 43 of `results/t457/controls.json`; `topics_C3.json` line 11). That is 1 of 3,275 leaf
values in the JSON files. Because of it `controls.json`, `topics_C3.json` and `t457.svg` (one dot) are not
byte-identical. The C3 median (.1981), min (.1323), max (.2845) and its pass (< .2) are the same, so no
verdict or bar changes. If the reader counts every value of `controls.json` as decisive, the strict reading
of the rule gives "refuted" for this one value; I read decisive as the numbers that carry a verdict.

**Cause found.** The text for shuffle 9 is the same (seeded `random.Random`, string seed). NMF on it
converges in 34 iterations and is stable against 1e-10 changes to the TF-IDF matrix, but the NMF start is
not: relative changes of 1e-16 to 1e-10 to the nndsvd start flip it between two solutions, with ARI against
T457's topics of 1.0 in some draws and .9804 in others (`logs/c3_diag2.log`). Rounding differences between
T457's macOS BLAS and this host's OpenBLAS are enough. The two solutions differ on a few pages (ARI .9804 between
them) and score .2600 and .2492. The other 19 C3 shuffles, all 40 C4 and C5 texts and all 160 generated texts land on
identical topics and scores.

## What differed in the setup (no script was edited)

| Item | T457 | Replay |
|---|---|---|
| Host | macOS | dh170-fedora, Linux, `taskset -c 0,1 nice -n 10` |
| `dl/t457_topic/repo`, `dl/timm_gen/repo/executable/` | in `dl` | missing from this host's `dl`; cloned at the pinned commits (7e26476a, a6ede220); the five file SHA-256s in `sources.md` match; `timm_gen/source` is identical to this host's copy |
| JDK | Homebrew openjdk | OpenJDK 25 JRE; `scripts/t1145_java/javac` runs its `jdk.compiler` module, `scripts/t1145_java/java` calls `/usr/bin/java`; passed with the script's own `--java` option. C2 (exact match with the shipped text, alone and after another job) passes |
| Python | 3.10, scikit-learn 1.1.3, SciPy 1.10.1 | the same, via `uv run --python 3.10` with numpy 1.26.4. python3.14 cannot load scikit-learn < 1.2, which the scripts need. The graph script ran on python3.14 |
| Solver | not used | not used |

A first launch lost the `scikit-learn<1.2` pin to shell quoting and `t457_controls.py` stopped at once with
`TypeError: NMF.__init__() got an unexpected keyword argument 'alpha'`. Its outputs were moved to `~/.Trash`
and every step was rerun with the pins; only the second run is in `replay/`.

## Commands and exit codes

Prefix for `py310`: `taskset -c 0,1 nice -n 10 uv run -q --no-project --python 3.10 --with 'scikit-learn<1.2' --with 'numpy<2' --with 'scipy==1.10.1' python -I -B`, with the three thread variables at 1.
`DL` has `bible` (symlink), `t457_topic/repo` and `timm_gen/repo`. `R` is `results/t1145/replay`; `W` a scratch work folder.

| Step | Command | Exit | Time |
|---|---|---|---|
| controls | `py310 scripts/t457_controls.py scripts DL R` | 0 | 20 s |
| generate | `py310 scripts/t457_batches.py scripts DL R W --java scripts/t1145_java` | 0 | 213 s |
| score | `py310 scripts/t457_score.py scripts DL R W voynich D DX C` | 0 | 33 s |
| score | `py310 scripts/t457_score.py scripts DL R W Q L N V U` | 0 | 38 s |
| diagnose | `py310 scripts/t457_diagnose.py scripts DL R` | 0 | 6 s |
| graph | `python3.14 -I -B scripts/t457_graph.py R > R/table.md` | 0 | 0 s |
| cause of C3 | `py310 scripts/t1145_c3_diag.py`, `scripts/t1145_c3_diag2.py` | 0, 0 | 8 s, 7 s |
| comparison | `python3.14 -I -B scripts/t1145_compare.py results/t457 R > R/compare.md` | 0 | 0 s |

Controls and generation ran together, then the two scoring runs together (two processes at most). Logs and
exit codes are in `replay/logs/`.

## What was compared

Every JSON file in `results/t457` with a replayed twin (22 files, 3,275 leaf values): all equal except
`controls.json` `/C3/values[9]` and `topics_C3.json[9]`. The full tables, with each number's quoted
form, T457 value and replay value, are in `replay/compare.md` (55 named items); the ones that carry F720:

| Number | T457 | Replay |
|---|---|---|
| C1 our pipeline on the Voynich, ARI | .6276 | .6276 |
| C1 pages with the released topic | 225 of 225 | 225 of 225 |
| C2 generator equals the shipped text | pass | pass |
| C3 median, range, pass | .1981, .1323 to .2845, pass | .1981, .1323 to .2845, pass |
| C3 shuffle 9 | .2600 | **.2492** |
| C4 median, range, pass | .1882, .0387 to .6336, fail | same |
| C5 median, range, pass | .5072, .1178 to .6384, fail | same |
| Voynich, line joins fixed | .5284 | .5284 |
| Voynich quire null: mean, q95, max, p | .0574, .1469, .3393, .0001 | same |
| D (rule): median, range, over .4, null p < .05 | .052, .014 to .157, 0, 8 of 20 | same |
| DX | .028, -.009 to .088, 0, 2 of 20 | same |
| C | .003, -.013 to .028, 0, 0 of 20 | same |
| Q | .022, -.002 to .051, 0, 5 of 20 | same |
| L | .037, -.015 to .086, 0, 12 of 20 | same |
| N | .113, .002 to .413, 1, 9 of 20 | same |
| V | .110, .057 to .181, 0, 18 of 20 | same |
| U | .088, -.012 to .285, 0, 7 of 20 | same |
| Shared vocabulary, Voynich: same batch, same hand and section, nothing shared | .244, .1228, .0921 | same |
| Ideal clusters: one topic per hand, hand 1 split in two | .7488, .5137 | same |
| D above DX in share of seed pairs, Mann-Whitney p | .7425, .009 | same |
| Hand 1 herbal pages in main topic: Voynich, C4 | .8438, .4792 | same |
| Other pages in C5's hand 1 topic | .1434 | same |
| 160 generated-text SHA-256 | - | 160 of 160 equal |
| Results table in `t457.md` (13 rows) | - | identical to `replay/table.md` |

`texts.sha256` holds the SHA-256 of the 10 saved `.lines.jsonl` files (D seeds 0 to 2, seed 0 of the
other arms); each equals its entry in `generated_<arm>.json`. T457 did not commit those files, so no
byte comparison against an old copy was possible. They are not committed (over 100 kB).

## Graph

`replay/t457.svg` is T457's graph script on the replayed numbers. It differs from `results/t457/t457.svg`
in one line, the C3 dot for shuffle 9 (x 487.3 against 494.0). A new graph would show 220 points on the
diagonal and one off it, so none was made.

## Scope and limits

- The replay is the whole pipeline; no subset. It reuses T457's data sources, not independent ones.
- Reproduction on one Linux host with the same library versions. A different scikit-learn or BLAS can move
  other near-ties in the same way as shuffle 9; shuffle 9 is the only one of the 221 NMF fits here (Voynich 1, controls 60, arms 160) that did.
- The older map file's .452 and the paper's claims were not replayed (no script of T457 computes them).
