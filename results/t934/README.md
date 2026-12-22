# T934 · Do paragraph starts favor alternate lines?

**Refuted at the tested strength.** Neither transcription showed an excess
of paragraph starts on the same odd or even line as the page's first start.
Both counts were within two starts of the exact expectation. A smaller
preference remains possible.

| Reading | Pages | Starts tested | Same phase | Expected | Required | Upper p |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b | 48 | 264 | 135 | 134.57 | 148 | .5038 |
| IT2a | 56 | 281 | 146 | 144.04 | 158 | .4267 |

The [test](plan.md) numbers only P lines inside paragraphs recognized by
[T784](../t784/plan.md). The first such line on a page is line one. A
start matches if the preceding paragraphs contain an even number of lines
in total. We held the first and last paragraph lengths fixed and exchanged
the remaining lengths within each page. Starts one, two and the final
start are fixed by this exchange. The count covers start three through
the penultimate start. The expected share can differ from one half.

## Quire 20 and the other quires

Quire 20 supplies most of the eligible starts. These rows are descriptive.
Only the two full readings enter the [decision](call.csv).

| Reading | Pages in group | Group | Starts tested | Same phase | Expected | Upper p |
|---|---:|---|---:|---:|---:|---:|
| ZL3b | 22 | Quire 20 | 206 | 102 | 103.61 | .6200 |
| ZL3b | 26 | Other | 58 | 33 | 30.97 | .3186 |
| IT2a | 22 | Quire 20 | 210 | 107 | 106.14 | .4797 |
| IT2a | 34 | Other | 71 | 39 | 37.90 | .4372 |

The [page inventory](pages.csv) shows why the readings need separate
denominators. All 48 ZL3b pages also qualify in IT2a. The readings differ
in paragraph count on 18 shared pages. Another eight pages qualify only
in IT2a. [T886](../t886/README.md) found that ZL sometimes lacks a final
start marked in IT2a. Fixing the last paragraph within each reading
still leaves differences in which lengths can move and which pages
qualify. These results concern the parsed lines. They cannot determine
whether the physical pages were ruled.

## Checks

The [gate](gate.csv) was committed at 17d82d20 before the observed count.
The [margins](margins.csv) matched both frozen hashes. Each page's exact
distribution agreed with a second calculation that distributes even
lengths among the gaps between and around odd lengths. Both calculations
share the parsed margins. Exhaustive toy permutations included ties and
all-even lengths. The indexing mutation failed as intended. The observed
count was also checked by explicitly numbering lines within each page.

| Reading | Exact null call rate | Exact power | Null calls / 200 | Plant calls / 200 |
|---|---:|---:|---:|---:|
| ZL3b | .04295 | .89578 | 9 | 185 |
| IT2a | .04211 | .90849 | 7 | 181 |

The plant gives each ordering 1.5 times the relative weight for each
additional matching start. This specifies a change in the distribution
of orders. It does not require a 50% increase in the number of matches.
See the [synthetic trials](trials.csv), [scores](score.csv) and
[integer upper-tail counts](tails.csv).

## Replay

From the branch root with the local caches, run the commands below.
The score command rechecks the committed gate before counting starts.
Omit `--verify` to regenerate each stage's outputs.

```sh
REPO="$HOME/Source/voynich-research"
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t934_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t934_score.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

This deliberate inclusion of the last start must fail on the toy.

```sh
nice -n 10 python3 -I -B scripts/t934_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=index
```
