# T1153: replay of T516 (issue #756)

**Verdict: supported.** T516 reproduces exactly. Its script, run unchanged, gives all six files byte
for byte, and every number finding F673 quotes. T516's own verdict stays undecided.

Full replay, no subset, patch or wrapper around the script. It took 5 s on the Mac mini (Apple M5
Pro, Python 3.14.10). The old run was on an x86 Linux sprite.

![Word-initial share of the mark class, T516 and the replay](word_initial.svg)

## Summary

| Compared | Total | Equal |
|---|---:|---:|
| files byte-identical | 6 | 6 |
| t516.json values | 678 | 678 |
| of which numbers | 370 | 370 |
| t516.md lines | 104 | 104 |
| t516.md numbers | 337 | 337 |
| F673 quoted values | 16 | 16 |

| File | Old copy | Bytes | Identical |
|---|---|---:|---|
| `t516.json` | `results/t516` | 15,112 | yes |
| `t516.md` | `results/t516` | 6,347 | yes |
| `control_italian_fixed.lines.jsonl` | `origin/sprite/t516` | 532,179 | yes |
| `control_italian_free.lines.jsonl` | `origin/sprite/t516` | 538,509 | yes |
| `control_latin_fixed.lines.jsonl` | `origin/sprite/t516` | 593,499 | yes |
| `control_latin_free.lines.jsonl` | `origin/sprite/t516` | 615,830 | yes |

The control texts are over 100 kB, so they are not committed. Their hashes are in
`replay/texts.sha256`. `compare.csv` lists all 678 JSON values, old beside replay. `files.csv` holds
the file hashes.

## Numbers F673 quotes

| F673 value | F673 says | Replay | Equal |
|---|---|---|---|
| A mark class | A: e l m n r | A: e l m n r | yes |
| A mark after mark | .22% | .22% | yes |
| A word-initial | 2.27% (A) | 2.27% (A) | yes |
| B mark class | B: e ee eee m n p r | B: e ee eee m n p r | yes |
| B mark after mark | .34% | .34% | yes |
| B word-initial | 4.22% (B) | 4.22% (B) | yes |
| line an abugida must meet | 2% | 2% | yes |
| control purity with the tokenizer | 100% | 100% | yes |
| control purity without it | 30-78% | 30-78% | yes |
| IT2a A word-initial | A 2.00% | A 2.00% | yes |
| IT2a B word-initial | B 4.17% | B 4.17% | yes |
| plain Latin S2 mark after mark | 5.05% | 5.05% | yes |
| plain Latin S2 word-initial | 10.50% | 10.50% | yes |
| plain Italian S2 mark after mark | .73% | .73% | yes |
| plain Italian S2 word-initial | 10.45% | 10.45% | yes |
| control purity bound | >= 99.4% | >= 99.4% | yes |

| Not quoted as a number | Replay |
|---|---|
| lowest control recall | 99.42% |
| IT2a A word-initial, unrounded | 0.019969 |
| collapsed runs A | MM 0.40%, word-initial 2.28%, class e* l m n r |
| collapsed runs B | MM 0.34%, word-initial 4.22%, class e* m n p r |
| verdict | undecided |
| S2 passes the 2% line | {'A': False, 'B': False} |

F673's "control purity >= 99.4%" holds, but 99.42% is the lowest control **recall**. Purity is 100%
in all four controls. This is loose wording in the finding, not a replay difference.

## Commands

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1153_time.py REPO BIBLES WORK DL OUT` (timing only, prints seconds) | 0 |
| `scripts/t1153_run.sh WORK` | 0 |
| `python3.14 -I -B scripts/t516_abugida_groups.py REPO BIBLES WORK DL results/t1153/replay` (inside the run script) | 0 |
| `python3.14 -I -B scripts/t1153_compare.py` | 0 |
| `python3.14 -B scripts/t1153_graph.py` | 0 |

`REPO` is `~/Source/voynich-research` (816e49d), `DL` is `~/Source/voynich-log/dl`, `BIBLES` is
`DL/bible`. Input hashes are in `plan.md`. Every run used one process, at `nice -n 10`. No solver was
called.
