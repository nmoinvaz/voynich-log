# T1163 · T631 replay: supported

T631's committed scripts, run unchanged, give `end.md`, `t631.md` and `diagnosis.md` byte-identical
to `results/t631/`. 84 of 85 compared values match. The control still fails in both readings, so F707 stands.

## One slip in F707

`findings.csv:708` gives the ZL hit share as .357. The value is 0.356459, which rounds to .356.
`results/t631/t631.md:13` prints it as 0.3565 and `results/t631/README.md:17` as 35.65%.
Rounding the four-digit print a second time gives .357. Run output and replay agree.
No verdict depends on it: the reference is .541.

`plan.md` calls every F707 number decisive. A literal reading of that would make this one a mismatch.
The verdict here treats it as a slip in the row's text, not a failure to reproduce, as F1077 and F1125 did.
That call is the coordinator's to change.

![Hit share of y openings against the mid-line reference](shares.svg)

## Commands

From the worktree root, one process at `nice -n 10`, Python 3.14.10:

```sh
sh scripts/t1163_run.sh
REPO="$HOME/Source/voynich-research"; DL="$HOME/Source/voynich-log/dl"
python3.14 -I -B scripts/t1163_compare.py "$REPO" "$DL/bible" scripts "$DL"
python3.14 -I -B scripts/t1163_graph.py
```

Each step below is `python3.14 -I -B <script> "$REPO" "$DL/bible" scripts "$DL" <flag>`.

| Step | Script and flag | Exit | Expected | Seconds |
|---|---|---:|---:|---:|
| end | `t631_forms.py --end` | 0 | 0 | 41 |
| drop_plant | `t631_forms.py --mutate=drop-plant` | 1 | 1 | 0 |
| t631 | `t631_forms.py` | 1 | 1 | 0 |
| diagnosis | `t631_diagnose.py` | 0 | 0 | 1 |

Full replay, no subset. No script was patched or wrapped. No replayed file is over 100 kB,
so there is no `texts.sha256`. The solver is not used; no script computes drift.

## Every compared value

File names without a folder are in `results/t631/`, or in `results/t375/` for the corrected tables.

| Source | Item | Old | Replay | Match |
|---|---|---:|---:|---|
| end.md:5 | ZL3b, Matched ends | 2581 | 2581 | yes |
| end.md:5 | ZL3b, m excess | +0.142 | +0.142 | yes |
| end.md:5 | ZL3b, m z | 36.2 | 36.2 | yes |
| end.md:6 | IT2a, Matched ends | 2588 | 2588 | yes |
| end.md:6 | IT2a, m excess | +0.152 | +0.152 | yes |
| end.md:6 | IT2a, m z | 33.9 | 33.9 | yes |
| t631.md:5 | ZL3b changed | 103 | 103 | yes |
| t631.md:5 | ZL3b ch openings | 299 | 299 | yes |
| t631.md:9 | ZL3b in, Matched y | 858 | 858 | yes |
| t631.md:9 | ZL3b in, Unmatched y | 0 | 0 | yes |
| t631.md:10 | ZL3b line, Matched y | 418 | 418 | yes |
| t631.md:10 | ZL3b line, Unmatched y | 3 | 3 | yes |
| t631.md:12 | ZL3b opening share | 0.3565 | 0.3565 | yes |
| t631.md:12 | ZL3b reference | 0.5405 | 0.5405 | yes |
| t631.md:12 | ZL3b adjusted p | 1 | 1 | yes |
| t631.md:16 | IT2a changed | 111 | 111 | yes |
| t631.md:16 | IT2a ch openings | 324 | 324 | yes |
| t631.md:20 | IT2a in, Matched y | 916 | 916 | yes |
| t631.md:20 | IT2a in, Unmatched y | 0 | 0 | yes |
| t631.md:21 | IT2a line, Matched y | 437 | 437 | yes |
| t631.md:21 | IT2a line, Unmatched y | 3 | 3 | yes |
| t631.md:23 | IT2a opening share | 0.3638 | 0.3638 | yes |
| t631.md:23 | IT2a reference | 0.4909 | 0.4909 | yes |
| t631.md:23 | IT2a adjusted p | 1 | 1 | yes |
| diagnosis.md:7 | ZL3b Shuffled y, Tokens | 315 | 315 | yes |
| diagnosis.md:7 | ZL3b Shuffled y, No in-line remainder match at all | 105 | 105 | yes |
| diagnosis.md:7 | ZL3b Shuffled y, In-line ch match | 53 | 53 | yes |
| diagnosis.md:8 | ZL3b Changed ch, Tokens | 103 | 103 | yes |
| diagnosis.md:8 | ZL3b Changed ch, No in-line remainder match at all | 3 | 3 | yes |
| diagnosis.md:8 | ZL3b Changed ch, In-line ch match | 96 | 96 | yes |
| diagnosis.md:9 | IT2a Shuffled y, Tokens | 326 | 326 | yes |
| diagnosis.md:9 | IT2a Shuffled y, No in-line remainder match at all | 108 | 108 | yes |
| diagnosis.md:9 | IT2a Shuffled y, In-line ch match | 61 | 61 | yes |
| diagnosis.md:10 | IT2a Changed ch, Tokens | 111 | 111 | yes |
| diagnosis.md:10 | IT2a Changed ch, No in-line remainder match at all | 2 | 2 | yes |
| diagnosis.md:10 | IT2a Changed ch, In-line ch match | 98 | 98 | yes |
| README.md:18 | ZL3b 0% plant, changed | 0 | 0 | yes |
| README.md:18 | ZL3b 0% plant, ch openings | 299 | 299 | yes |
| README.md:18 | ZL3b 0% plant, opening share | 16.83 | 16.83 | yes |
| README.md:18 | ZL3b 0% plant, reference | 50.38 | 50.38 | yes |
| README.md:18 | ZL3b 0% plant, adjusted p | 1 | 1 | yes |
| README.md:19 | ZL3b 30% plant, changed | 103 | 103 | yes |
| README.md:19 | ZL3b 30% plant, ch openings | 299 | 299 | yes |
| README.md:19 | ZL3b 30% plant, opening share | 35.65 | 35.65 | yes |
| README.md:19 | ZL3b 30% plant, reference | 54.05 | 54.05 | yes |
| README.md:19 | ZL3b 30% plant, adjusted p | 1 | 1 | yes |
| README.md:20 | IT2a 0% plant, changed | 0 | 0 | yes |
| README.md:20 | IT2a 0% plant, ch openings | 324 | 324 | yes |
| README.md:20 | IT2a 0% plant, opening share | 18.71 | 18.71 | yes |
| README.md:20 | IT2a 0% plant, reference | 44.18 | 44.18 | yes |
| README.md:20 | IT2a 0% plant, adjusted p | 1 | 1 | yes |
| README.md:21 | IT2a 30% plant, changed | 111 | 111 | yes |
| README.md:21 | IT2a 30% plant, ch openings | 324 | 324 | yes |
| README.md:21 | IT2a 30% plant, opening share | 36.38 | 36.38 | yes |
| README.md:21 | IT2a 30% plant, reference | 49.09 | 49.09 | yes |
| README.md:21 | IT2a 30% plant, adjusted p | 1 | 1 | yes |
| findings.csv:708 | ZL3b hit share | .357 | 0.356459 | **no** |
| findings.csv:708 | ZL3b reference | .541 | 0.540547 | yes |
| findings.csv:708 | ZL3b plants | 103/299 ZL | 103/299 ZL | yes |
| findings.csv:708 | IT2a hit share | .364 | 0.363844 | yes |
| findings.csv:708 | IT2a reference | .491 | 0.490897 | yes |
| findings.csv:708 | IT2a plants | 111/324 IT2a | 111/324 IT2a | yes |
| findings.csv:708 | adjusted p in both | adjusted p 1 in both | 1, 1 | yes |
| findings.csv:708 | T375 m z | z 36.2, 33.9 | 36.2, 33.9 | yes |
| findings.csv:708 | 30% plant rate | 30% of later-line ch openings | rate .30 in t631_forms.py | yes |
| findings.csv:708 | gap with no plant | with no plant the gap is also negative | -0.3355, -0.2547 | yes |
| findings.csv:708 | y openings with no match | about a third of the y openings | 105/315, 108/326 | yes |
| findings.csv:708 | outputs identical | all three outputs identical | 3/3 | yes |
| findings.csv:708 | manuscript starts | no manuscript line start was scored | no manuscript section in t631.md | yes |
| README.md prose | ZL3b: share if every changed token hit stays below reference | below | 0.3732 < 0.5405 | yes |
| README.md prose | ZL3b: most changed tokens match ch | most | 96/103 | yes |
| README.md prose | ZL3b: shuffle keeps each remainder's opening and in-line counts | kept | True | yes |
| t375_ZL3b-n.corrected.md | ZL3b Matched ends | 2581 | 2581 | yes |
| t375_ZL3b-n.corrected.md | ZL3b m excess | +0.142 | +0.142 | yes |
| t375_ZL3b-n.corrected.md | ZL3b m z | 36.2 | 36.2 | yes |
| README.md prose | IT2a: share if every changed token hit stays below reference | below | 0.3936 < 0.4909 | yes |
| README.md prose | IT2a: most changed tokens match ch | most | 98/111 | yes |
| README.md prose | IT2a: shuffle keeps each remainder's opening and in-line counts | kept | True | yes |
| t375_IT2a-n.corrected.md | IT2a Matched ends | 2588 | 2588 | yes |
| t375_IT2a-n.corrected.md | IT2a m excess | +0.152 | +0.152 | yes |
| t375_IT2a-n.corrected.md | IT2a m z | 33.9 | 33.9 | yes |
| README.md prose | end exit code | 0 | 0 | yes |
| README.md prose | drop_plant exit code | nonzero | 1 | yes |
| README.md prose | t631 exit code | nonzero | 1 | yes |
| README.md prose | diagnosis exit code | 0 | 0 | yes |
