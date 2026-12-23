# T1229 replay of T775

**Supported.** Every number compared in T775's README, notes, plan table and F867 reproduces. The two
gate files, two score files and `t775.md` are byte-identical to `results/t775/`. Full replay, no
subset.

The one file that differs is `t775.svg`, in the host footnote only (line 81). Committed:
`Apple M5 Pro, 48 GB, macOS 27.2.1`. Replayed: `Apple M5, 32 GB, macOS 27.0.1`.

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| ZL3b planted copies found of 20 | 3 | 3 | yes |
| ZL3b movable of line 2 | 62 of 664 | 62 of 664 | yes |
| ZL3b found, exchange within language | 10 | 10 | yes |
| IT2a planted copies found of 20 | 0 | 0 | yes |
| IT2a movable of line 2 | 66 of 664 | 66 of 664 | yes |
| IT2a found, exchange within language | 10 | 10 | yes |
| line 2 q share | 6.1% | 6.1% | yes |
| later lines q share | 17.6% | 17.6% | yes |
| class-matched line 2 q | 35 of 664 | 35 of 664 | yes |
| class-matched E | 95.5 | 95.5 | yes |
| class-matched O/E | 0.37 | 0.37 | yes |
| class-matched interval | 0.23 to 0.84 | 0.23 to 0.84 | yes |
| class-matched p | 0.046 | 0.046 | yes |
| raw line 2 q | 43 of 707 | 43 of 707 | yes |
| raw E | 124.5 | 124.5 | yes |
| raw O/E | 0.35 | 0.35 | yes |
| raw interval | 0.25 to 0.45 | 0.25 to 0.45 | yes |
| raw p | 0.0001 | 0.0001 | yes |
| without p, f: line 2 q | 16 of 296 | 16 of 296 | yes |
| without p, f: E | 16.5 | 16.5 | yes |
| without p, f: O/E | 0.97 | 0.97 | yes |
| IT2a without p, f: q against E | 16 / 13.4 | 16 / 13.4 | yes |
| p and f: E of the total | 79 of 95.5 | 79 of 95.5 | yes |
| p and f: later lines, q | 34, 7 | 34, 7 | yes |
| f: later lines, share of E | 2, 16 | 2, 16 | yes |
| under t: line 2 share | 6.8% | 6.8% | yes |
| under t: later share | 4.9% | 4.9% | yes |
| under t: later lines | 185 | 185 | yes |
| under p: line 2 share | 5.7% | 5.7% | yes |
| under p: later share | 18.8% | 18.8% | yes |
| under p: later lines | 32 | 32 | yes |
| A intervals run past 10 (all heads, ZL3b and IT2a) | True | True | yes |
| ZL3b B line-2 units left out | 15 | 15 | yes |
| line 2 share, gallows head, later paragraph | 3.6% | 3.6% | yes |
| line 2 share, gallows head, page's first paragraph | 9.9% | 9.9% | yes |
| ZL3b T707 reader O/E, p | 0.39, 0.14 | 0.39, 0.14 | yes |
| IT2a T707 reader O/E, p | 0.33, 0.19 | 0.33, 0.19 | yes |
| old plan class table, differing cells of 72 | 0 | 0 | yes |

38 of 38 match.

The "logged" column is typed from `results/t775/README.md`, `notes.md` and `plan.md`; F867's numbers
are among them.

## Text

No number is rounded differently. One wording is stronger than the data: F867
(`findings.csv:868`) says that under `t` heads "the two are equal". The replayed shares are 6.8%
against 4.9% on ZL3b (O/E 1.40) and 7.3% against 5.7% on IT2a (O/E 1.29).
`results/t775/notes.md:13` gives the ZL3b values, and `results/t775/README.md:8` says "alike".

## Commands

| Command | Exit |
|---|---:|
| `timeout 900 scripts/t1229_run.sh` | 0 |
| inside it: `fixture`, `gate` and `score` for ZL3b and IT2a, `report`, graph | 0 each |
| `scripts/t775_run.sh fixture <scratch> --mutate=NAME`, eight names | 1 each, as expected |
| `python3 -I -B scripts/t1229_check.py` | 0 |

Each mutation fails on its own fixture check (`replay/mutations.txt`). The run log is `replay/run.txt`.

## Changed copies

- `scripts/t1229_run.sh`: the calls of `t775_run.sh`, one reading at a time, with `--no-project`.
- `scripts/t1229_t775_graph.py`: `t775_graph.py` writing to and reading `results/t1229/replay`.

## Not replayed

The separate parser that `notes.md` cites under Checks is not committed. The claim that T774's 4%
counted later paragraphs only was checked against T775's own by-place counts, not by rerunning T774.
