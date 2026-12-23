# T1306: recount of T726

**Verdict: supported.** All 351 deciding values match under the reviewed code's conventions. ZL3b has
39 of the seven pairs in 643 label pairs on 46 pages against 31.7 expected (O/E 1.23). IT2a has 41 in
663 against 34.8 (O/E 1.18). T726's own verdict, "labels carry it", follows from its rule.

| Value | T726 | Recount |
|---|---|---|
| ZL3b p | 0.0242 | 0.0249 |
| ZL3b interval | 1.05 to 1.38 | 1.062 to 1.380 |
| IT2a p | 0.0498 | 0.0489 |
| IT2a interval | 1.04 to 1.30 | 1.035 to 1.294 |
| Openers, label pages, O/E (ZL3b) | 1.61 | 1.61 |
| Label under paragraph line, O/E (ZL3b) | 0.89 | 0.89 |

| Rows | Total | Pass | Fail |
|---|---|---|---|
| Deciding | 351 | 351 | 0 |
| Not deciding | 331 | 326 | 5 |

## What ran

Run from the repository root, data in `~/Source/voynich-log/dl/ivtff`. Each exit code was 0.

```sh
nice -n 10 python3.14 -I -B scripts/t1306_recount.py results/t1306/recount_run1.json
nice -n 10 python3.14 -I -B scripts/t1306_recount.py results/t1306/recount_run2.json
cmp results/t1306/recount_run1.json results/t1306/recount_run2.json
nice -n 10 python3.14 -I -B scripts/t1306_checks.py results/t1306/recount_run1.json results/t1306/checks.csv
nice -n 10 python3.14 -I -B scripts/t1306_unstated.py results/t1306/unstated.csv
```

## Order of work

1. `plan.md` was committed before any count.
2. The blind first pass (`blind.json`, `blind_checks.csv`, commit d2141873) read no script. 186 of 347
   deciding values failed. ZL3b gave 45 of the seven pairs in 760 label pairs, mostly because the 160
   loci of the `fRos` page were counted.
3. The first pass with the reviewed conventions (`checks_before_marker.csv`) left 13 deciding failures,
   all in IT2a. One locus, `f89v2.26`, carries the marker `!`, which T726's plan does not list and its
   code does not read.
4. With that locus skipped, every deciding value matches. No tolerance changed after `plan.md`.

`--blind` turns every reviewed convention off.

## Non-deciding failures

All five are wrong text. None is a counting difference in T726's tables.

| Text | Claimed | Recount |
|---|---|---|
| Labels opening with o (`t726.md:150`, `notes.md:6`, F821) | about 85% | 58.3% (ZL3b), 58.4% (IT2a) |
| Pairs ending in q, ch or sh (`t726.md:150`, `notes.md:6`) | four | five |
| Their expected total (same lines) | near 2 | 4.5 (ZL3b) |
| By-type O/E range (`findings.csv:822`) | 1.09 to 1.40 | 0.84 to 1.40; the range holds for ZL3b only |

## Other text slips

- `results/t726/t726.md:149` and `notes.md:5` say the observed 39 and 41 "are not above" the chain
  means 37.5 and 38.6. Both are above, though not significantly (p .40 and .31).
- `results/t726/plan.md:16` says `<->` is ignored. `scripts/t726_labels.py:37` makes it a word break.
  No count here depends on it.
- `results/t726/plan.md:15` says a pair has no other locus between its two labels. In IT2a the unread
  `!` locus `f89v2.26` sits inside a counted pair. Its word is `?ds??o`, so reading it would break the
  chain: 662 pairs rather than 663. O stays 41.

## Unstated steps

Effects are in `unstated.csv`.

| Step | Reviewed convention | Effect |
|---|---|---|
| Pages | only `fNNN[rv][n]` names | decides ZL3b: 39 over 643, not 45 over 759 |
| Openers | T343 and T328 line rules | decides the reference: 116 over 526, not 121 over 558 |
| Locus marker `!` | not read | IT2a 663 pairs, not 662 |
| Chain permutation | all chain labels of a page together | ZL3b mean 37.5 to 37.0 when chains are permuted alone |
| Benched gallows | class as plain gallows | none on the counts checked |
| `[a]` without a colon | read as `a` | none on the counts checked |
| `<->` | word break | none on the counts checked |
| Plant | one swap may add two hits | gate draws only |
| Post-stem units | T343 pairs after the first `<->` | needed for every post-stem row |
| Types in the per-type table | 20 pairs or more | La and Lc left out |
| Bootstrap | numpy stream | replaced by `random.Random` within tolerance |

## Limits

- The recount shows that the numbers follow from the rule. It does not test the rule. T726's own
  caveats stand: the chain permutation does not reject, and IT2a's p sits on the .05 line.
- The 21% and 22.5% power figures quoted in F821 belong to T743 (F847). They were not recounted.
- Matching post-stem values use T721's unit definition, read after the blind pass.
