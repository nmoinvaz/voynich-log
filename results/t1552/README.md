# T1552: abbreviation signs inside words

Correction check, exploratory. No decoding.

## Verdict

**Supported: the calls stand.** No frozen call changes when private-use signs stay inside words.

The splitter does differ from the T641 plan (`results/t641/plan.md:33-34` against
`scripts/t641_ordinary.py:28`). Several logged numbers would move, listed below.

`checks.csv` has 181 rows. No committed rerun failed to reproduce its logged file.

## Signs

`signs.csv` (per witness) and `chars.csv` (per code point), over all 36 T652 candidates.

| Measure | Value |
| --- | --- |
| Private-use characters | 34,280 |
| Tokens, committed splitter | 654,205 |
| Tokens, signs kept | 653,175 |
| Net tokens gained by the committed splitter | 1,030 (0.16%) |
| Extra tokens from cut words | 1,364 |
| Sign-only words the committed splitter drops | 278 |

15 of the 21 admitted witnesses are affected: B3, D1, D2, D4, F1, H1-H5, H7, H9, H11-H13.
The main code points are U+E5DC (27,735), U+F158 (2,290), U+E554 (2,251) and U+F1AC (1,130).

## Findings

"Committed" reproduces the logged value. "Signs" is the same code with the one-line switch.

| Task | Finding | Deciding value | Committed | Signs | Call, committed / signs |
| --- | --- | --- | --- | --- | --- |
| T641 | F721 | gates failed | L1 L3 L5 L6 L7 | same | control-failed / same |
| T641 | F721 | best low abs(z), L1 L3 L5 L6 L7 | 4.888 4.915 4.472 4.670 4.804 | 4.887 4.910 4.416 4.679 4.804 | same |
| T652 | F736 | admitted; passing both | 21; 0/21 | 21; 0/21 | supported / same |
| T663 | F744 | texts failing shuffle control | 26 | 25 | control-failed / same |
| T663 | F744 | H7, H11, H12 passes of 20 (bar 18) | 14, 12, 18 | 18, 18, 16 | same |
| T665 | F774 | manuscripts scored; with at least 3 | 10; 0 | 10; 0 | supported / same |
| T665 | F774 | powered pairs, F1 H1 H3 H5 H11 H13 | 96 115 37 78 67 116 | 88 114 36 77 69 117 | same |
| T667 | F758 | D4 mean | -.13465 | -.13468 | between / same |
| T687 | F768 | D3 plants of 20 | 14 | 14 | control-failed / same |
| T688 | F771 | lowest manuscript (B2) | -.107215 | -.109938 | ZL A, B flat / same |
| T694 | F785 | positives among passing | 2 of 19 | 2 of 19 | mixed / same |
| T694 | F785 | H2 O/E, planted peak | 1.143, .117 | 1.137, .108 | same |
| T694 | F785 | matched-gate hits, H1, H12 | 15, 13 | 11, 12 | untestable / same |
| T698 | F787 | passing manuscripts | 4 | 4 | holds / same |
| T698 | F787 | powered pairs at 1.33x, F1 H1 H7 H12 H13 | 8 36 30 26 34 | 12 35 29 27 33 | same |
| T919 | F1007 | T667 and T688 calls under the new bounds | between, flat / flat | same | same |
| T929 | F1018 | witnesses over 5% moved lines | 6 | 7 | refuted / same |
| T931 | F1020 | supporting witnesses | 0 | 0 | supported / same |
| T938 | F1029 | gate rows natural, noise5 | 52 of 52 low | 52 of 52 low | supported / same |
| T953 | F1050 | natural range of R | .348 to 1.030 | same | refuted / same |
| T974 | F1072 | `scores.csv` | four cells | identical | undecided / same |

Beside only, no call: T704 (F786, label mixed both ways), T716 and T942 (F1038).
Their values move slightly. T942 keeps 15 of 15 last-word excesses and 9 negative first words.

## Logged numbers that would read differently

| Finding | Where | Logged | Signs kept |
| --- | --- | --- | --- |
| F721 | `findings.csv:722` | best reachable z 4.47-4.92 | 4.42-4.91 |
| F744 | `findings.csv:745` | passed in 1 of 27 texts; H12 the only pass | 2 of 27; H7 and H11, not H12 |
| F785 | `findings.csv:786` | best matched H1 15 of 20 | best is H12 12; H1 11 |
| F1018 | `findings.csv:1019` | over 5% in six of 21 | seven; H12 goes 4.982% to 5.098% |

Other T929 values: later lines 84,556 to 84,550, moves 3,105 to 3,071.
T938 beside, medieval with 15% noise: low 10 and neither 4 become low 11 and neither 3.
T974 beside, glyph curve: the natural maximum moves from -.370 to -.296 (IT2a-A) and from -.315
to -.230 (IT2a-B), likewise in ZL3b. All four labels stay.

## Text slips

| File and line | Slip |
| --- | --- |
| `scripts/t641_ordinary.py:28` against `results/t641/plan.md:33-34` | signs split words; the plan keeps them |
| `results/t1540/README.md:48` (branch `runs/i1143-t1540`), also in the issue text | "F1 gains 788 tokens (1.84%)" does not reproduce |

For the second, under T1540's own rule F1 goes from 42,744 to 42,674 (70), with its own reader too.
Under the switch here F1 has 80 fewer tokens with the committed splitter. H1 gains 434 under
T1540's rule and 398 here.

## Unstated steps

| Step | Detail |
| --- | --- |
| Which signs count | Only category `Co`. Tironian et (U+204A, punctuation) and other non-letters stay breaks |
| What `Co` holds | A private-use point may be a punctuation mark in the source font; it is kept too |
| Standalone signs | A sign on its own becomes a word |
| Equality checks | T929 has 84,556 written into two scripts; changed to 84,550 in the scratch copy |
| Committed tables | T641, T652, T663, T665, T667, T687, T688, T694 and T698 tables that later steps check against were replaced by the signs outputs |
| T665 | Gates rerun for the 13 manuscripts whose text changed |
| T938 data | Needs `bible-corpus/bibles` under the data folder |
| T974 data | `scripts/t974_zipfshape.py:65` reads every `bible/*.xml`, so the natural set is not pinned. Rerun on the 19 hashed files and Pliny |
| T953 | Signs Voynich gates not rerun: they depend only on the natural range, which is identical |

## Not rerun

| Item | Why |
| --- | --- |
| T919 full run | Its ordinary inputs are the T667 and T688 bounds; its rule was re-applied to its logged intervals |
| T697 | Its calls use ZL only; ordinary rows are beside |
| T1134 | Replays T929 |
| T694 `classes.md` | Beside |

## Limits

* Each signs-kept rerun ran once, with `PYTHONHASHSEED=0`. The sign table ran again with other
  seeds and was byte-identical. Committed reruns match the logged files.
* The plan named `scripts/t1552_run.py`. The switch was made by copying `t1552_ordinary.py` over
  `t641_ordinary.py` in a scratch copy, run through `scripts/t1552_run.sh`.
* `scripts/t1552_all.sh` collects the steps; they were run in parts, not through it in one pass.

## Rerun

Python 3.14 with NumPy.

```sh
scripts/t1552_all.sh <scratch> <python> <voynich-research> <data>
python3.14 scripts/t1552_checks.py <scratch>
```
