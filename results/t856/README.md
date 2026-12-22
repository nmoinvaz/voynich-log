# T856 · Independent recount of T841 and T850

[Plan](plan.md) · [Checks](checks.csv) · [Recount T841](recount841.csv) · [Recount T850](recount850.csv)

**Supported.** Rebuilt from the plans, READMEs, frozen samples and the two IVTFF files,
every paragraph, pair, S, E and R matched the stored score files. No pair bridges a
paragraph or page break, and T850 keeps no adjacent lines. No defect found in the scripts.

| Reading | Rule | Pairs | S | E | Reduction | Stored |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | T841 pooled | 1,628 | 2.916 | 4.411 | 33.89% | 33.89% |
| IT2a | T841 pooled | 1,588 | 2.936 | 4.455 | 34.10% | 34.10% |
| ZL3b | T850 lag two | 114 | 2.816 | 3.802 | 25.93% | 25.93% |
| IT2a | T850 lag two | 112 | 2.911 | 3.832 | 24.05% | 24.05% |

Both T841 section rows (A, B) and both T850 opposite-parity rows also matched to 3 decimals.
Paragraph keys (258 per reading), all 258 interior-length lists per reading, the short-paragraph
counts (452, 486), 434 T850 pair rows and the T850 sample table matched exactly.

## What the checks cover

See [checks.csv](checks.csv). C1–C4 recount T841. C5–C6 test the shuffle side: fresh
9,999 shuffles with a new seed give p = .0001 (ZL3b, IT2a), and the stored draws match
the exact E and the stored tail counts. C7–C11 do the same for T850. C13 compares both
README tables with the recount.

Controls on the recount. Four deliberate mutants must fail ([mutant files](.)):

| Mutant | Result |
|---|---|
| Ignore `<$>` ends | fails C1, C3, C4, C6 (paragraph at f84v.41–42 merges) |
| Count characters, not glyph units | fails C2, C3, C6, C8, C10, C11b |
| Keep first and last lines | fails C1–C4, C6–C10, C11b |
| Ignore `<%>` starts | passes. Every start follows an end mark in these files, so the check has no power on starts |

## Limits

* The glyph rule is the standard EVA split (cth, ckh, cph, cfh, ch, sh, single letters), with
  `@N;` codes and other non-letters as one unit, `[a:b]` as `a`, `{xyz}` as its contents. The
  prose does not state this exactly. It reproduced every stored interior length with no tuning.
* The recount shares the prose rules and the data with T841 and T850. It cannot catch a
  flaw in the rules themselves.
* The T850 sample is the T846/T849 clear paragraphs, read from `samples.csv`. Those labels
  were not recomputed. All 18 paragraphs per reading are T841 paragraphs of the stated size.
* My p-values use my own shuffles, so they cannot match the stored draws. Both sit at the
  floor (.0001 or .0002).

## Reproduce

```sh
nice -n 10 python3 -I -B scripts/t856_recount.py "$PWD" /tmp/t856_out        # base
nice -n 10 python3 -I -B scripts/t856_recount.py "$PWD" /tmp/t856_m noend    # also nostart, chars, keepedge
```

About 25 s per run, standard library only.
