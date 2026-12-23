# T1541 · Recount of T931

**Supported.** An independent recount matches every number in F1020 and in T931's tables.
None of the 21 manuscripts has both a letter at 2.4 times its within-line expectation and
another at 0.4 times, under either vocabulary. All 21 pass the gate. The largest observed to
expected ratio is 1.669 (P1 `l`).

## Checks

[checks.csv](checks.csv) holds 1,193 comparisons. All pass.

| Group | Checks |
|---|---:|
| T931 `letters.csv` | 421 |
| T931 `witnesses.csv`, `changes.csv`, `gate.csv`, `call.csv` | 103 |
| Figures stated in F1020, the T931 README and issue 534 | 50 |
| T652 screen, openings and adjacency | 573 |
| T929 transitions, changes and summary | 46 |

26 of these do not decide the verdict: 21 adjacency rows and 5 margin screen figures.

Counts, letters, calls, exact expectations, O/E and z match to the last printed digit. The
shuffle and plant counts are 0 of 20 and 20 of 20 for every manuscript in both studies.

F1020's caveat holds under the definition in issue 534: the margin screen allows a crossing
in all ten Herne manuscripts.

## Order of work

The [plan](plan.md) was committed at 8695eabc. The counts were committed at 038c5505, before
any T931, T929, T652 or T641 script was opened.

The first pass from the reports alone did not match the pooled tables. Eight readings were
changed, each forced by a pooled value of T652, T641 or T929 ([readings.csv](readings.csv)).
No own-vocabulary value was used to choose a reading. The comparison with T931 came after
the counts were pushed.

T931's gate file is unchanged since 349e72f0, which precedes its score commits. That commit
is on the T931 branches only. Main carries T931 as 3e0aedc9, so main's history alone does
not show the order.

No script T931 imports for parsing or scoring changed after T931 merged.

## Unstated steps

The reviewed code's convention is used for the judgment. [unstated.csv](unstated.csv) lists
each step. None of the code's conventions below moves a line in either stream.

| Step | Recount before reading the code | T931's code | Lines moved |
|---|---|---|---:|
| Token order | NFD, drop marks, casefold | casefold, NFD, drop marks | 0 |
| Line-end marks | includes U+00AD | omits U+00AD | 0 |
| Berlin linked words | first and last `w` outside `expan`, `note`, `del` | first and last `w` with a token; hyphen mark anywhere | 0 |
| Berlin pilcrow test | `w` text and `pc` punctuation | all line text | 0 |
| Herne cell lines | remove `_x000D_`, split at newline | `splitlines` | 0 |
| ALTO labels | any Main-like label | `MainZone`; `DefaultLine`, `Main` or none | 0 |
| Vienna marginalia | `custom` or `type` | any region attribute | 0 |
| Explicit marks on pilcrow lines | skipped | applied to every line | 0 |
| Shuffle call | `shuffle` on a copy | `sample` | 0 gate rows |

The eight readings forced by pooled values agree with the code:

| Step | Convention |
|---|---|
| Tokens | split at every non-letter |
| Pilcrows | U+00B6 and U+204B |
| Terminal punctuation | any character in Unicode category P |
| Pilcrow lines | skip the previous-line marks and filters |
| Berlin link | also the previous line's last word with `next` |
| Berlin word text | keep XML whitespace inside a word |
| Berlin token source | letters from `w` only |
| Adjacency | every nonempty line |

## Commands

From the branch root. The data is in `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1541_toy.py` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1541_recount.py` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1541_checks.py` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1541_unstated.py` | 0 |

The four were run twice. The outputs are byte-identical.

The toy rejects a changed count. Removing the line-end marks from the recount moves 9,516
pooled and 9,395 own lines, so the switches behind the unstated-step table take effect.

## Scope

Not rerun: T931's `--verify` and mutation commands, and T632's Voynich rows.

The recount's parsing was fitted to the pooled tables of T652, T641 and T929. It is
independent of their code, not of their printed values.

T931 imports, through other scripts, modules this runner had read in earlier tasks:
`t325_oddity_screen`, `t130_133`, `anomaly_map`, `mx`, `vx`, `scorecard`, `song_check`,
`t442_load`, `t442_ivtff`, `t637_openings`, `t653_agreement` and `t659_final`. The recount
uses none of them. No memory of T931, T929, T652 or T641 code was used.

No text slip was found in T931's files. No manuscript text was decoded.
