# T1145 plan: replay T457 on its own committed scripts

Written before any replay run. Issue #748. Hypothesis: T457's logged numbers (F720) reproduce when its
committed scripts are rerun unchanged. Old results: `results/t457/` (read only here).

## Rule (from the issue, fixed before running)

- Supported: every decisive number in the replayed scope reproduces exactly, or the files are byte-identical.
- Refuted: a decisive number differs (report file:line of both values and the cause if found).
- Undecided: a script cannot run (say what is missing).

Decisive numbers: `controls.json` (C1 to C5), `score_voynich.json`, `score_<arm>.json` for the eight arms
(D is the rule arm), `generated_<arm>.json` hashes, `topics_C3/C4/C5.json`, `diagnose.json`, the table
and verdict figures in `t457.md`, and F720's quoted numbers. Scope: the whole pipeline, no subset.

## Scripts (T457's own, unchanged)

`scripts/t457_controls.py`, `t457_batches.py`, `t457_score.py`, `t457_diagnose.py`, `t457_graph.py`
(`t457_topics.py` is the library; `data_graphs.py` is imported by the graph script).
Seeds and arguments are the scripts' own (seeds 0 to 19 per arm; null seeds 457 + seed; 10,000 orders for
the Voynich, 2,000 for each generated run).

## Not allowed to run as T457 did, and what replaces it

| Item | T457 | Here | Where |
|---|---|---|---|
| `dl/t457_topic/repo` | present | missing from this host's `dl`; cloned from github.com/rachelsterneck/voynich-topic-modeling at 7e26476a, all five file SHA-256s in `sources.md` match | `/tmp/claude-1000/-home-nathan-Source-voynich-log/3a8840e7-9712-4116-96d8-1874c668512c/scratchpad/dl/t457_topic/repo` |
| `dl/timm_gen/repo/executable/` | present (C2 needs its `generated_text.txt`) | missing here; cloned from github.com/TorstenTimm/SelfCitationTextgenerator at a6ede220; `source/` is identical to this host's copy | `/tmp/claude-1000/-home-nathan-Source-voynich-log/3a8840e7-9712-4116-96d8-1874c668512c/scratchpad/dl/timm_gen/repo` |
| `dl/bible/Latin.xml` | present | present, SHA-256 matches `sources.md` | symlink in `/tmp/claude-1000/-home-nathan-Source-voynich-log/3a8840e7-9712-4116-96d8-1874c668512c/scratchpad/dl/bible` |
| JDK | Homebrew openjdk | this host has a JRE with the `jdk.compiler` module but no `javac` | `scripts/t1145_java/javac` (runs `java -m jdk.compiler/com.sun.tools.javac.Main`) and `scripts/t1145_java/java`, passed with `--java` (the script's own option) |
| Python | 3.10, scikit-learn 1.1.3, SciPy 1.10.1 | same, via `uv run --python 3.10`; python3.14 cannot load scikit-learn < 1.2, which the scripts require. The graph script runs on python3.14 (standard library only) | |

Java is 25 here; the generator's output depends on its seeded `java.util.Random`, and C2 (exact match with the
shipped text) is the check that the toolchain gives the same text. No solver is called (steps 4a does not apply).
Environment: `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=VECLIB_MAXIMUM_THREADS=1`.

Wrapper list: `scripts/t1145_java/java`, `scripts/t1145_java/javac`. No script was edited.

## Timing (measured before the run, host dh170-fedora, nice 10)

| Step | Time |
|---|---|
| one Voynich score (NMF) | 0.15 s |
| score with a 2,000-order quire null | 0.19 s |
| `t457_batches.py` C2 plus compile plus arm C (20 seeds, one run each) | 39 s |

Estimate for the full replay: generating 8 arms is the largest step (arm C is the cheapest; D, DX, Q, L, N, V,
U write 28 or fewer batches per seed), scoring is about 20 s per arm, the Voynich null is 2 x 10,000 orders.
Well under 1 hour of one process, so no subset is declared.

## Commands (cwd the worktree; R=results/t1145/replay, W=/tmp/claude-1000/-home-nathan-Source-voynich-log/3a8840e7-9712-4116-96d8-1874c668512c/scratchpad/work, DL=/tmp/claude-1000/-home-nathan-Source-voynich-log/3a8840e7-9712-4116-96d8-1874c668512c/scratchpad/dl)

Prefix for each Python 3.10 command:
`taskset -c 0,1 nice -n 10 uv run -q --no-project --python 3.10 --with 'scikit-learn<1.2' --with 'numpy<2' --with 'scipy==1.10.1' python -I -B`

1. `t457_controls.py scripts DL R`
2. `t457_batches.py scripts DL R W/gen --java scripts/t1145_java` (parallel with 1; two processes)
3. `t457_score.py scripts DL R W/gen voynich D DX C` and `t457_score.py scripts DL R W/gen Q L N V U` (two processes)
4. `t457_diagnose.py scripts DL R`
5. `python3.14 -I -B t457_graph.py R` (table to stdout, saved as `R/table.md`)

Generated `.lines.jsonl` files over 100 kB are not committed; `results/t1145/replay/texts.sha256` lists them,
each compared against the generated_<arm>.json hashes and any old copy.

## Comparison

`cmp` for every file in `results/t457/` with a replayed twin; JSON numbers compared key by key. `t457.md` and F720
figures are compared against the replayed values by hand into the table in `README.md`.
