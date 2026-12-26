# T1840: the combined cipher scribe on fresh seeds

Issue #1448. Plan: [plan.md](plan.md).

**Supported under the plan's rule, by a thin margin, about the model only.** On seeds 720 to 724 the combined scribe
has 14 of 26 traits in band against T535's 13 in B, and 16 against 14 in A. On the 7 traits no later piece was fitted
to, it has 3 against 2 and 4 against 3. That second margin is one trait, the opening pair o>q, in both languages.
The verdict does not survive a stricter or looser count of seeds (below). Nothing here reads or decodes the
manuscript.

![Seeds in band per trait for T535 and the combined scribe, Currier B and A](t1840.svg)

## Deciding values

| Check | Bar | Value | Result |
|---|---|---|---|
| H1, B: traits in band of 26, combined against T535 | more | 14 against 13 | holds |
| H1, A | more | 16 against 14 | holds |
| H2, B: unfitted traits in band of 7 | more | 3 against 2 | holds |
| H2, A | more | 4 against 3 | holds |
| Texts written | 20 of 20 | 20 | met |
| Combined scribe, lowest share of letters read back | at least 99% | 99.07% | met |
| Controls 1 to 6 ([controls.md](controls.md)) | all pass | all pass | met |

Every trait with the manuscript's value and both scribes' medians and ranges is in [t1840.md](t1840.md).

## What moved

| Currier | Gained over T535 | Lost |
|---|---|---|
| B | o>q, gallows after gallows | near repeats |
| A | o>q, q>sh | none |

On T448's 12 traits alone the combined scribe does not gain: 10 against 11 in B, 11 against 11 in A.

These still miss under both scribes in both languages: opening MI z in paragraphs, q>ch, d>q, split share, whole-word
share, echo peak, same-opening, and the same word twice. Opening MI z moves toward the manuscript (B .3 to 8.1
against 11.6) but stays out. The whole-word share is 70% against 18% in B and 57% against 27% in A.

## How thin it is

The plan counts a trait as in band at 3 of 5 seeds. The issue sets no count, so the other counts are other readings.
Each cell is T535 against combined.

| Seeds needed | B, of 26 | A, of 26 | B, of 7 | A, of 7 | The rule would say |
|---:|---|---|---|---|---|
| 1 | 13, 16 | 16, 18 | 2, 4 | 4, 4 | mixed |
| 2 | 13, 15 | 14, 17 | 2, 3 | 3, 4 | supported |
| **3 (plan)** | **13, 14** | **14, 16** | **2, 3** | **3, 4** | **supported** |
| 4 | 13, 13 | 12, 13 | 2, 2 | 3, 2 | mixed |
| 5 | 12, 12 | 12, 11 | 2, 2 | 3, 1 | refuted |

## What the plan got wrong or left open

- **Which traits are unfitted.** The issue calls every trait beyond the 12 unfitted. The plan marks seven of them as
  fitted, because a later piece was chosen or judged by them. H2 holds under both readings:

  | Reading | B, T535 against combined | A |
  |---|---|---|
  | Plan: 7 traits | 2 against 3 | 3 against 4 |
  | Issue: 14 traits and the reader's share | 3 against 5 | 4 against 6 |

- **o>q is not fully independent.** T1833 chose its group order on q>ch, q>sh, d>q and gallows pairs, not on o>q, so
  the plan marks o>q unfitted. It involves the same q openings. Counted as fitted, H2 ties in both languages (2 and 2,
  3 and 3) and the rule would say mixed.
- **The count of seeds.** See the table above. The plan fixed 3 of 5 before any seed was generated.

## Other readings from the run

- With the reader's share added as a 27th trait, the counts are 14 against 15 in B and 15 against 17 in A.
- Median misses of the 12: B 1 (T535) and 2 (combined), A 2 and 1.
- A group had no spelling for 0 to 3 words per combined text. They were drawn from all four tables. No card was
  forced, no spelling was shared and no edge changed.

## Commands

`<scratch>` is a folder outside the repository.

| Command | Exit |
|---|---:|
| `sh scripts/t1840_run.sh <scratch>/work results/t1840 control` | 1, then 0 |
| `sh scripts/t1840_run.sh <scratch>/work results/t1840 run` | 0 |
| `sh scripts/t1840_run.sh <scratch>/work2 <scratch>/second run 1` (with `controls.json` copied there) | 0 |
| `cmp` of `t1840.json` and `t1840.md`, `diff -r` of `texts`, first run against second | 0, identical |
| `sh scripts/t1840_run.sh <scratch>/work results/t1840 sets` | 0 |
| `python3.14 -B scripts/t1840_graph.py` | 0 |

The first control run stopped on a wrong module name in the new harness, before any control gave a value. The fix was
one line.

The set-order check writes B seed 720 of each scribe at `PYTHONHASHSEED` 0 to 4. All five agree, and agree with the
held-out run ([hashseeds.json](hashseeds.json)).
