# T1609: recount of T1454 (issue #1212)

**Verdict: refuted, narrowly.** T1454's call stands and every number reproduces. The failing case is
one sentence of F1534: "19 of 20 later 12,000-token windows hold T671's call". There are 19 later
windows, and all 19 hold. The one that fails is the first cut, which is the 20th window.

Two readings, since [plan.md](plan.md) paraphrased that row:

| Reading | Row 5 | Verdict |
|---|---|---|
| plan.md as written: "19 of 20 windows hold" | 19 of 20, pass | supported |
| F1534 and the issue as written: "19 of 20 later windows" | 19 of 19, fail | refuted |

The second is filed because a finding's wording is part of what a recount judges.

## Deciding rows

No value here is a draw from a test, so each matches exactly or fails.

| Quantity | T1454 | Recount |
|---|---:|---:|
| N | 12,000 | 12,000 |
| Voynich stream length | 34,820 | 34,820 |
| Macer stream length | 13,967 | 13,967 |
| Gazetteer stream length | 14,409 | 14,409 |
| Voynich overlap, first 12,000 | 1.4218 | 1.4218 |
| Macer overlap, first 12,000 | 1.1756 | 1.1756 |
| Gazetteer overlap, first 12,000 | 1.5721 | 1.5721 |
| Call | fails | fails |
| Windows holding, of 20 | 19 | 19 |
| Later windows holding | 19 of 20 | 19 of 19 |

[checks.csv](checks.csv) has 69 rows. 67 pass, including every result in the T1454 README's tables
and bullets.

## The first pass did not reproduce

The counts from the reports alone ([counts.json](counts.json), commit 8ab76629) gave the opposite
call.

| Quantity | First pass | T1454 |
|---|---:|---:|
| Voynich stream length | 34,079 | 34,820 |
| Voynich overlap, first 12,000 | 1.2714 | 1.4218 |
| Macer overlap, first 12,000 | 1.1704 | 1.1756 |
| Gazetteer overlap, first 12,000 | 1.5200 | 1.5721 |
| Windows holding, of 20 | 20 | 19 |

## Unstated steps

Taken from the code after the first pass was pushed. Each row reverts one and keeps the rest. Full
values are in [unstated.csv](unstated.csv).

| Step, as the code does it | Reverted to | Voynich | Macer | Gazetteer | Call | Windows holding |
|---|---|---:|---:|---:|---|---:|
| (all adopted) | | 1.4218 | 1.1756 | 1.5721 | fails | 19 |
| `<->` breaks words | words join | 1.2714 | 1.1756 | 1.5721 | **holds** | 20 |
| Macer folds v to u and j to i | letters as in the source | 1.4218 | 1.1704 | 1.5721 | fails | 19 |
| Macer words from the `vers.tsv` text column | `corpus.json` slices, unfolded | 1.4218 | 1.1704 | 1.5721 | fails | 19 |
| Gazetteer generator of `coords.py`, seed 3 | my stand-in | 1.4218 | 1.1756 | 1.5200 | fails | 19 |
| Window starts floored | rounded | 1.4218 | 1.1756 | 1.5721 | fails | 19 |

- The call depends on `<->` breaking a word. With `,` joining words, which T1454 reports, these are
  the two reader choices found to reverse it.
- The gazetteer generator is `coords.py`'s: 3,000 entries of a Macer word of 5 letters or more, then
  latitude and longitude as Roman numerals on a random walk, 9 tokens a line, 12 lines a page. None
  of the reports read before the first pass describes it.

## Exploratory: the gazetteer's seed

Added after the plan. It decides nothing. plan.md said no value is drawn, but the gazetteer is one
seeded draw.

| Seeds 0 to 199 | Value |
|---|---:|
| Lowest gazetteer overlap, first 12,000 | 1.400 |
| Mean | 1.512 |
| Highest | 1.644 |
| Seeds where the call fails | 200 |

The call does not depend on the seed. Seed 3's 1.5721 sits above the mean.

## Text slips

- `findings.csv:1535`, F1534 finding: "19 of 20 later 12,000-token windows hold". It should read
  "19 of 20 windows", or "all 19 later windows".
- `findings.csv:1535`, F1534 caveats: the cut "disagrees with 19 of 20 other windows". It disagrees
  with all 19 other windows.
- `findings.csv:750`, F749 caveats, added with T1454: "19 of 20 later windows hold it".
- The T1454 README words it correctly.

Outside T1454: `results/t1444/README.md:71` says other `<...>` tags are removed. `scripts/fold.py:34`
first turns `<->` into a word break. The first pass followed the README.

## Independence

- [plan.md](plan.md) was pushed before any count (cc0aa812), the first pass before any code was read
  (8ab76629).
- Before that: the two result reports, the T671 report, the three task rows, F1534, F749 and the
  issue. To find the Latin text, also `SOURCE.md`, the notice names of `corpus.json` and the head
  and size of `vers.tsv`.
- I had not read `coords.py`, `fold.py` or the T1454 and T1444 scripts, and no note of mine records
  it.
- The judged run is my code. It imports nothing from the reviewed scripts.

## Run

Python 3.14, standard library, `-I -B`, one process, `nice -n 10`, about 11 s a run.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1609_counts.py <ZL3b> <latin dir> results/t1609/counts.json` | 0 |
| `scripts/t1609_run.sh <scratch>`: run 1 of `t1609_judge.py` | 0 |
| run 2 | 0 |
| `cmp` of `result.json`, `checks.csv`, `unstated.csv` and the log | 0 |

Nothing depends on set order, so no hash seeds were run. `<ZL3b>` is `dl/ivtff/ZL3b-n.txt`.
`<latin dir>` is `research/2026-11-18-opcheor-paralleles/latin` in the research checkout, which
T1454 also read, since `dl` does not hold Macer. Nothing was fetched.
