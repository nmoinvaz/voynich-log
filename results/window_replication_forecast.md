# Power forecast for replicating a language match on fresh windows (exploratory)

Command: `python3.14 -B -s scripts/window_replication_forecast.py`, exit 0. Latin only, T1787's statistics, seeds and bands. Targets: Latin's first 11,000 tokens (the window T1787 and T1796 use) at main share .7 with 4 spellings, seeds 2787 to 2791. Each fresh window of 11,000 tokens is written at the same setting and scored against them. No Voynich or other-language value was computed.

| window | types | one-off share | link | targets matched | as written matches |
|---:|---:|---:|---:|---:|---:|
| 2 | 4641 | .7131 | .0682 | 0 of 5 | 0 |
| 3 | 4232 | .7084 | .1577 | 2 of 5 | 0 |
| 4 | 4393 | .6881 | .1150 | 5 of 5 | 0 |
| 5 | 3987 | .6685 | .2192 | 0 of 5 | 0 |
| 6 | 4000 | .6687 | .3171 | 0 of 5 | 0 |

Window 1 at that setting gives 4106, .6740 and .1270. One language at one setting moves between windows by far more than the bands (types 10%, one-off .03, link 25%): link alone spans .07 to .32. A match on these three statistics therefore describes an 11,000-token passage, not a language, and a replication on fresh windows of the same text has no power. Not filed.
