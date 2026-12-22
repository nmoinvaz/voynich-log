# T968 · independent recount of T956

**Supported.** T956's f115r census reproduces exactly: every assignment, paragraph, run, switch
locator and token count in ZL3b-n, IT2a-n and GC2a-n. All 32 checks have no failing case.

| Hand | Lines | Paragraphs | ZL3b tokens | IT2a tokens | GC2a tokens |
|---|---|---|---:|---:|---:|
| 2 | 1–12 | 1–4 | 129 | 120 | 137 |
| 3 | 13–45 | 5–13 | 332 | 324 | 360 |
| Both | 45 lines | 13 paragraphs | 461 | 444 | 497 |

The hand changes at f115r.13, the start of paragraph 5. No paragraph spans the change.

## How independent

`scripts/t968_recount.py` was written from the README, the rule on #559 and T442's tokenizer. It
was committed at bced82df before T956's scripts and CSVs were read. The hand totals were already
visible in the README, so their match is not blind. The per-locus and per-paragraph rows were not
seen before the recount. The recount was not changed afterwards.

`scripts/t968_compare.py` then compares the rows with T956's `loci`, `events`, `runs`,
`paragraphs`, `hands` and `summary` CSVs, in file order, and with the README's table and claims.
A one-locus delay of the hand column is caught at its 6 expected rows.

## Unstated steps

Neither the README nor the rule on #559 fixes these. T956's code convention is listed. Some of
them also appear in T956's `plan.md`, which the recount did not use. None changes a number on
f115r. Per-file counts are in ZL3b/IT2a/GC2a order, from [unstated.csv](unstated.csv).

| Step | T956 convention | On f115r | Effect |
|---|---|---|---|
| Missing, malformed or incompatible page header | flag every locus | `$H=@` in 1/1/1 | none |
| Label for unset and flagged | `@` and `?` | 2/2/2 tags, no unset locus | label only |
| Malformed tag | any `<@H` not closed as `<@H=v>`, v in 1–5 or `@` | 0/0/0 | none |
| State after a flagged locus | unknown until a valid tag | 0/0/0 flags | none |
| Flags in the census call | any flag blocks `supported` | 0/0/0 flags | none |
| First P locus without `<%>` | opens paragraph 1 | 0/0/0 | none |
| Non-P loci | skipped by paragraphs and runs | 0/0/0 | none |
| Switch locator | tag locus with prior and new value | 2/2/2 tags | f115r.13 either way |
| Wrapped or unparsed locus line | stop the run | 0/0/0 wraps | none |
| Comma (T442) | word break | 29/0/37 commas | 461/444/497; 432/444/460 if not cut |
| Unreadable token (T442) | counted | 0/0/1 `?` | 461/444/497; 461/444/496 if dropped |
| Alternative reading (T442) | first | 5/0/0 | none, no break inside |
| Ligature braces (T442) | dropped, contents kept | 3/0/0 | none, no break inside |
| Drawing gaps `<->`, `<~>` (T442) | word break | 0/0/0 | none |
| Comments in a locus | removed before tags and marks | 0/0/0 | none |

## Not recomputed

T956's gate (T442 inventories and digests, T689's page list, T729's tag count, synthetic
fixtures, the late mutant) and T689's filtered sample of 459 words are outside this rule. The
input digests in [inputs.csv](inputs.csv) match `results/t442/sources.md`.

The three files share a metadata convention. Their agreement does not verify who wrote the page.
No decoding was attempted.

## Replay

Python 3.10 standard library, one process. Both scripts set below-normal priority on Windows.
Two runs gave byte-identical CSVs.

```sh
DATA="$HOME/Source/voynich-log/dl/ivtff"
python3 -I -B scripts/t968_recount.py "$DATA" results/t968
python3 -I -B scripts/t968_compare.py "$DATA" results/t956 results/t968
```
