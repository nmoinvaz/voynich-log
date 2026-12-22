# T877: does an independent recount reproduce T865?

**Refuted: ZL3b-B holds 23,039 tokens and 20,562 pairs under T865's stated rule, not the 23,002 and 20,536 it reports.** T865's parser drops the rosettes page `fRos` (`$L=B`, 11 paragraph lines). The finding itself reproduces: delta matches in all four cells to within .0001 and stays positive, and the Bible median is -.1553 against -.1555.

Issue #480. Plan: [plan.md](plan.md), committed before any check. Script: `scripts/t877_recount.py`. All checks: [checks.csv](checks.csv).

## Checks

| check | cases | passed | largest difference |
|---|---:|---:|---:|
| tokens | 4 | 3 | 37 |
| pairs | 4 | 3 | 26 |
| delta | 4 | 4 | .00007 |
| bible delta (English, Finnish, German, Latin) | 20 | 20 | .0002 |
| bible median of 190 | 1 | 1 | .0002 |
| set iteration, gap parse, shuffle unit | 3 | 3 | |
| rerun with and without `python -I` | 1 | 1 | |

## Cells

20,000 within-page shuffles for delta. The p values use the first 10,000.

| cell | tokens (T865) | pairs (T865) | delta (T865) | p_pos | ordinary Spearman delta |
|---|---:|---:|---:|---:|---:|
| ZL3b-A | 11,194 (11,194) | 9,637 (9,637) | +.0432 (+.0432) | .0001 | +.042 |
| ZL3b-B | 23,039 (23,002) | 20,562 (20,536) | +.0505 (+.0506) | .0001 | +.049 |
| IT2a-A | 11,081 (11,081) | 9,524 (9,524) | +.0365 (+.0365) | .0004 | +.036 |
| IT2a-B | 22,797 (22,797) | 20,331 (20,331) | +.0590 (+.0590) | .0001 | +.057 |

## Failing cases

| case | stored at | cause at |
|---|---|---|
| ZL3b-B tokens 23,002, recount 23,039 | `results/t865/scores.csv:5` | `scripts/t865_alternation.py:34`, `:36` |
| ZL3b-B pairs 20,536, recount 20,562 | `results/t865/scores.csv:5` | `scripts/t865_alternation.py:34`, `:36` |

Both patterns ask for `f<number><r|v>`, so the header `<fRos>` (`dl/ivtff/ZL3b-n.txt:5253`) and its `P` loci are skipped. IT2a has no `fRos` paragraph lines.

After the comparison, dropping `fRos` from the recount gave ZL3b-B 23,002 tokens, 20,536 pairs, 82 pages, 4,754 types and delta +.0507 (`noros.csv`, `scripts/t877_noros.py`). ZL3b-A is unchanged.

## Found outside the checks

The Bible reader that T865 takes from `scripts/t859_surprisal.py:245` counts markup as words in two of the 19 languages. `scripts/t848_brevity.py` uses the same pattern.

| language | cause | example | extra words in the whole Bible |
|---|---|---|---:|
| Dutch | `<sup class="versenum">` inside verses; tag names are read as words | `dl/bible-corpus/bibles/Dutch.xml:509` | 376 |
| Italian | self-closing `<seg/>`; the next verse's opening tag is read as text | `dl/bible-corpus/bibles/Italian.xml:74433` | 72 |

The largest effect on a stretch delta is .0032 (Dutch A 3). The median of the 190 does not move at three decimals. None of the 20 checked stretches is Dutch or Italian, so the rule does not see it. `bible190.csv` holds the recount of all 190.

## What ran

| step | command | exit |
|---|---|---|
| recount, `-I` | `t877_recount.py DL results/t877 recount` | 0 |
| recount, no `-I`, `PYTHONHASHSEED=4242` | same, into a scratch folder | 0 |
| compare | `t877_recount.py DL results/t877 check` | 0 |
| without `fRos`, both ways | `t877_noros.py DL results/t877` | 0 |

`DL` is `~/Source/voynich-log/dl`. Its two transcriptions are byte-identical to the copies under `voynich-research/voynich_20261028/data` that T865 read. Python 3.14 with numpy through `uv`, one process at `nice -n 10`.

## Recommended tasks

- **Which findings change when `fRos` is read?** 98 files in `scripts/` match the `f\d+[rv]` pattern (not checked one by one). Why: the rosettes page's paragraph lines are missing from B cells. Accept: a table per affected finding with both numbers; fails for any finding whose verdict changes. Depends on: none.
- **Fix the Bible reader's markup words.** What: parse the XML in the T848 and T859 readers, then rerun the Dutch and Italian stretches. Accept: fails if any call or published median moves. Depends on: none.

No decoding was attempted.
