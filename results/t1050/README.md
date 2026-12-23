# T1050 · Recount of T779 labels and circular text

**Supported.** The independent recount matches the eligible counts, all
gate calls and both label intervals. [T779](../t779/README.md) remains
exploratory. Both intervals include zero and a sizeable positive effect.
Neither ring arm passed the prefix gate. No ring contrast was measured.

| Reading | Eligible labels | D | Lower 2.5% | Upper 97.5% |
|---|---:|---:|---:|---:|
| ZL3b | 30 | +.027432 | −.654108 | +.766077 |
| IT2a | 27 | −.131423 | −.840582 | +.534547 |

Intervals are percentiles of 2,000 whole-page draws, with stratum
eligibility recomputed on each draw. Both sets of label draws were
fully defined. [Checks](checks.csv) · [Estimates](labels.csv)

## Controls

| Reading | Arm | Eligible / total | Prefix hits | Lexical hits | False prefix | Gate |
|---|---|---:|---:|---:|---:|---|
| ZL3b | Label | 30 / 61 | 20 | 19 | 1 | Pass |
| IT2a | Label | 27 / 59 | 20 | 20 | 0 | Pass |
| ZL3b | Ring or circle | 3 / 12 | 9 | 19 | 1 | Untestable |
| IT2a | Ring or circle | 2 / 12 | 8 | 20 | 0 | Untestable |

Each plant had 20 copies. Both hit counts had to reach 16, with at most
four false prefix calls in the lexical arm. [Pools](controls.csv) ·
[Per-copy results](trials.csv)

**Same-page draws.** The inherited rule calls for words from another
page. Some lexical pools were nonempty but offered only the unit's own
page. The original algorithm accepts the last draw after 50 attempts.
Every draw from these pools therefore remained on the same page. More
retries would have made no difference. This happened in the controls.
The observed label statistic still subtracts the unit's own page from
the frequency count.

| Reading and page | Arm | Candidates | Off page | Same-page replacements |
|---|---|---:|---:|---:|
| IT2a f69r | Label lexical | 2 | 0 | 20 |
| ZL3b f68v3 | Ring lexical | 1 | 0 | 20 |
| IT2a f68v3 | Ring lexical | 2 | 0 | 20 |

In both readings the f72r1 label had empty candidate pools in both arms.
The documented fallback kept it unchanged in all 80 instances. The
[candidate audit](candidates.csv) uses zero-based unit indices. No
alternative sampling rule was tried.

## Unstated steps

I counted five plan defects. These conventions follow the reviewed source.

| Step | Recount convention |
|---|---|
| Locator scope | T726 matches f-number recto or verso identifiers with an optional panel digit. It omits fRos. L, R and C accept an optional trailing letter on the locus number and require a subtype. T328 P requires numeric loci. |
| Markup | Keep the first bracketed alternative and brace contents. Split dots, commas and `<->`. Strip other tags, including `<~>`. Reject unreadable first tokens for starts. Remove unreadable paragraph words before seeking interior neighbors. |
| Glyphs | T328 uses vx and song_check. Count cth, ckh, cph, cfh, ch and sh as single glyphs. |
| Plant order and retries | Use file order within each language, one bounded index per attempt. Use the final draw after 50 same-page attempts. The inherited off-page rule misses the case shown above. |
| Bootstrap frame | Sort the union of unit and control page IDs as strings, then draw that many page indices with replacement. Use linear percentile interpolation after dropping undefined replicates. |

## Independence and replay

T793 and T1017 exposed me to the original loaders. I inspected T779,
T726, T328, vx and song_check for delegated conventions. The parser,
weighting and page resampling are new. The random stream uses the
standard-library PCG64 implementation from T1039, with new bounded
integer draws. No reviewed modules or saved estimates enter the calculation.

The [plan](plan.md) and [toy checks](toy.csv) were committed at
`a69dbc8e`. Dropping a valid stratum failed the known contrast.
Commit `7a4141b4` froze all planted gates before either real label
contrast. The candidate audit was added after scoring to explain the
retry counts. The CSV replay matched byte for byte.

Set `DATA` to the local directory containing the normalized files under
`ivtff/`. From the worktree root run

```sh
nice -n 10 python3 -I -B scripts/t1050_recount.py toy
nice -n 10 python3 -I -B scripts/t1050_recount.py controls
nice -n 10 python3 -I -B scripts/t1050_recount.py score
nice -n 10 python3 -I -B scripts/t1050_recount.py --verify
```

The deliberate omission must exit with status 1.

```sh
nice -n 10 python3 -I -B scripts/t1050_recount.py --mutate
```
