# T1230 · T783 reproduces

[Issue 833](https://github.com/nmoinvaz/voynich-log/issues/833) · [Plan](plan.md) · [T783](../t783/README.md) · F878

**Verdict: supported.** The full replay of `scripts/t783_comments.py` wrote
all 10 output files byte for byte as committed. All 45 numbers checked in
T783's README, plan and findings row F878 match. No decisive number differs.

## Commands

From the worktree root, with `dl/ivtff` and `dl/t748_zl` linked as in the plan:

```sh
RUN="nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B"
$RUN scripts/t1230_run.py "$PWD/dl" > results/t1230/replay/stdout.txt
```

| Command | Exit | Result |
|---|---:|---|
| `$RUN scripts/t1230_run.py "$PWD/dl"` | 0 | 10 files written, 0.13 s |
| `$RUN scripts/t1230_run.py "$PWD/dl" ambiguous` | 1 | `ValueError: ambiguous points`, as intended |
| `$RUN scripts/t1230_run.py "$PWD/dl" literal` | 1 | `ValueError: literal support`, as intended |
| `$RUN scripts/t1230_run.py "$PWD/dl" threshold` | 1 | `ValueError: strict threshold`, as intended |
| `$RUN scripts/t1230_run.py "$PWD/dl" alignment` | 1 | `ValueError: 3b alignment`, as intended |
| `python3.14 -I -B scripts/t1230_compare.py` | 0 | the tables below |

None of the four fault runs changed a file in `replay/`.

## Wrappers and data

- `scripts/t1230_run.py` imports the unchanged script and moves its output
  folder to `results/t1230/replay`. `results/t783` was not written.
- `scripts/t1230_compare.py` rederives the numbers from the replayed files.
- The original `dl/t748_zl` cache is gone from this machine. The five earlier
  ZL editions came from T1047's copy, `dl/t1047_zl`. All 13 source files match
  the SHA-256 values T783 recorded.
- `replay/star_notes.csv` is over 100 kB and is not committed. Its hash is in
  [replay/texts.sha256](replay/texts.sha256), and it is byte-identical to
  `results/t783/star_notes.csv`.

## Wording in F878

- "Five star units are missing before 2b and match from there" is loose.
  f107r.34 already matches in 1c, so only four are missing in 1c and 1r. The
  row's own counts, 5, 4, 4, are right, and so is T783's README.
- F878 writes "Asarum europaeum". The note itself reads "Asarium Europeum".

## Not recomputed

- That T782's arum group carries most of its excess. T783 quotes it from T782.
- That the comparisons were frozen before any was seen. The two commits F878
  names, `1876ab29` and `cfdc377e`, exist in that order.

## Departure from the plan

The plan said the compare script would be written before the replay's numbers
were read. It was written after: the printed table and some output rows had
been read by then. The expected values are T783's committed ones, and the byte
comparisons, which do not depend on the script, had already passed.

## Compared numbers

README and plan.md are T783's. F878 is `findings.csv:879`.

| Stated at | Number | T783 | Replay | Same |
|---|---|---|---|---|
| README:5 | editions above the 5% rule, over points, dots and scored pairs | 0 | 0 | yes |
| README:5-6 | matched star units that change class | 0 | 0 | yes |
| README:6-7 | scored pairs not 'same' in any edition | 0 | 0 | yes |
| README:12-17 | points units lost in 1b, 1c, 1r, 2b, 3a, 3b | 5, 4, 4, 0, 0, 0 | 5, 4, 4, 0, 0, 0 | yes |
| README:12-17 | dot units lost in 1b, 1c, 1r, 2b, 3a, 3b | 5, 4, 4, 0, 0, 0 | 5, 4, 4, 0, 0, 0 | yes |
| README:12-17 | scored units lost in 1b, 1c, 1r, 2b, 3a, 3b | 0, 0, 0, 0, 0, 0 | 0, 0, 0, 0, 0, 0 | yes |
| README:10 | points denominator | 214 | 214 | yes |
| README:10 | dot denominator | 191 | 191 | yes |
| README:10 | scored denominator | 14 | 14 | yes |
| README:21 | editions where points and dots miss different keys | 0 | 0 | yes |
| README:22-23 | first edition matching at f107r.34 | 1c | 1c | yes |
| README:22-23 | first edition matching at f105r.11 | 2b | 2b | yes |
| README:22-23 | first edition matching at f112r.42 | 2b | 2b | yes |
| README:22-23 | first edition matching at f112v.45 | 2b | 2b | yes |
| README:22-23 | first edition matching at f114v.8 | 2b | 2b | yes |
| README:33 | scored pairs | 14 | 14 | yes |
| README:33 | scored groups | 9 | 9 | yes |
| README:33 | candidate pairs | 18 | 18 | yes |
| README:34 | candidate groups | 10 | 10 | yes |
| README:40 | editions whose f27r note has 'Asarium Europeum' | 6 | 6 | yes |
| README:41 | editions whose f28r note has 'Arum or Arisarum' | 6 | 6 | yes |
| README:42 | editions whose f42r note has 'Tropical Arum sagittarium' | 6 | 6 | yes |
| README:44-47 | scored arum pairs | 2 | 2 | yes |
| README:44-47 | editions without literal support, f27r-f42r | 1b 1c 1r 2b 3a 3b | 1b 1c 1r 2b 3a 3b | yes |
| README:44-47 | editions without literal support, f27r-f28r | 1b 1c 1r 2b 3a 3b | 1b 1c 1r 2b 3a 3b | yes |
| README:44-47 | editions without literal support, f28r-f42r | none | none | yes |
| README:55-56 | end-mark reconstruction: records, missing, extra | (233, 0, 0) | (233, 0, 0) | yes |
| README:63 | other IVTFF files | 7 | 7 | yes |
| README:63-64 | of those, star, plant or keyword records | 0 | 0 | yes |
| README:61-62 | source files listed with a checked SHA-256 | 13 | 13 | yes |
| plan.md:12 | nearby pairs added to the candidates | 4 | 4 | yes |
| plan.md:54-55 | first gate: comment to next P locus, records | 242 | 242 | yes |
| plan.md:55 | T781 records | 233 | 233 | yes |
| plan.md:55-56 | comments before a continuation (first minus second gate) | 19 | 19 | yes |
| plan.md:56 | second gate records | 223 | 223 | yes |
| plan.md:57-58 | f103r.42 comment falls before a continuation in 3b | True | True | yes |
| plan.md:57-58 | f103r.43 carries a star record | True | True | yes |
| F878 | points units lost per edition, of 214 | 5, 4, 4, 0, 0, 0 of 214 | 5, 4, 4, 0, 0, 0 of 214 | yes |
| F878 | dot units lost per edition, of 191 | 5, 4, 4, 0, 0, 0 of 191 | 5, 4, 4, 0, 0, 0 of 191 | yes |
| F878 | star starts reproduced in 3b | 233 | 233 | yes |
| F878 | star units missing somewhere before 2b | 5 | 5 | yes |
| F878 | of those, matching in 2b, 3a and 3b | 5 | 5 | yes |
| F878 | scored-pair endpoint notes that differ from 3b in any edition | 0 | 0 | yes |
| F878 | scored pairs keeping assignments back to 1b | 14 | 14 | yes |
| F878 | scored arum pairs without literal support in every edition | f27r-f42r | f27r-f42r | yes |

| File | Bytes | Byte-identical |
|---|---:|---|
| sources.csv | 2217 | yes |
| alignment.csv | 23526 | yes |
| gate.csv | 94 | yes |
| stars.csv | 24083 | yes |
| star_notes.csv | 149678 | yes |
| pairs.csv | 1302 | yes |
| plant_notes.csv | 6681 | yes |
| flags.csv | 565 | yes |
| coverage.csv | 315 | yes |
| tables.md | 1474 | yes |

45 numbers, 0 differ; 10 files, 0 differ; 11 hashes listed, 0 stale.
