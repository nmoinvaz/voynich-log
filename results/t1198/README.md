# T1198 · An independent recount reproduces T651's q above ch in GC2a

**Verdict: supported.** All 27 judged values match under the reviewed code's parse conventions. GC2a has q above ch
62 times against 25, with D of 37, 0 and 6 at lags 1-3, forward p 6.7e-10 and orientation p 2.0e-5. The agreeing
subset has 652 of 712 paragraphs and 52 against 17. The first pass, made from the write-ups alone, matched 15 of 27.

[Plan](plan.md) · [All checks](checks.csv) · [Effect of each convention](unstated.csv) · [Counts](counts.json)

## Acceptance

| Item | Published | Recomputed | Verdict |
|---|---|---|---|
| GC2a paragraphs | 750 | 750 | match |
| GC2a q above ch, reverse | 62, 25 | 62, 25 | match |
| GC2a D at lags 1, 2, 3 | 37, 0, 6 | 37, 0, 6 | match |
| GC2a rates | .0113115, 0, .0032293 | same | match |
| GC2a forward p, orientation p | 6.7e-10, 2.0e-5 | 6.7408361e-10, 2.0161227e-05 | match |
| Paragraphs: all, missing, different, dropped, kept | 712, 3, 57, 60, 652 | same | match |
| Agreeing q above ch, reverse | 52, 17 | 52, 17 | match |
| Agreeing D at lags 1, 2, 3 | 35, 0, 2 | 35, 0, 2 | match |
| Agreeing rates | .0120898, 0, .0012099 | same | match |
| Agreeing forward p, orientation p | 5.3e-10, 2.5e-5 | 5.2647759e-10, 2.5362716e-05 | match |

The unjudged values also match: the ZL3b row, the o above q and d above q rows, and the promoted-word counts
58, 0, 4, 0. All 108 published values are identical as printed, p values to 8 digits.

## Unstated steps

The first pass used the middle column. The judged pass uses the reviewed code's column. "Effect" flips one step
back from the judged parse. A step with no effect changes no judged value here.

| Step | First pass | Reviewed code (judged) | Effect of the other choice |
|---|---|---|---|
| Foldout page fRos ($L = B) | counted | left out (only fNr, fNv pages) | GC 754 paragraphs, F 63, D1 38; ZL 716, 7 missing |
| `@` locus marker without <%> | starts nothing | starts a paragraph | GC 748; agreeing 649 of 709, forward p 3.1e-10 |
| ZL line with no readable word | drops the paragraph | skipped | kept 651, missing 4, dropped 61 |
| <%> on a line with no readable word | starts a paragraph | paragraph joins the previous one | none |
| <$> | ends the paragraph | ignored | none |
| <~> inside a line | splits words | joins them | none |

Choices that were the same in both passes, with the effect of another:

| Step | Used | Other choice | Effect |
|---|---|---|---|
| Pages with no $L | left out | counted | GC 780 paragraphs; agreeing 677 of 740 |
| Word with an apostrophe | unreadable | apostrophe removed | agreeing F 51, orientation p 4.6e-5 |
| `[a:b]` | first reading | second | agreeing F 51, orientation p 4.6e-5 |
| First, second, last | of the readable lines | of all lines | none |

Neither GC2a p value moves at 2 significant figures under any of these. The agreeing p values move but stay below .01.
The first six steps have no explicit rule in T651's write-ups. Its "Pool A and B" settles the pages with no $L.

## Where the text and the code differ

T651's plan says "A missing or unreadable whole line drops its ZL paragraph". The code checks only the lines its
ZL loader retained. One paragraph, with an unreadable line at ZL3b-n.txt:5157 (f84v.50), is therefore kept.

The same sentence of the plan opens with "every retained line", so it can be read either way. This recount takes the
code's reading. Under the other, the subset is 651 of 712 and F, R, D and both p values are unchanged.

## How independent

- The first pass was committed (e179988f) before any script was opened.
- Before it I read T651's write-ups and F729, and also the plans of T637, T643, T644 and T442 that T651 imports.
- The conventions above were then read from t651, t644, t637, t632, t636, t385, t325, t442, nulls_hapax_confirm and song_check.
- No reviewed script was imported or run. Both scripts here use the standard library only.
- The GC conversion is T442's stored pooled table, used as input. It was not rederived.
- T651's plant calibration is not part of the hypothesis and was not rerun.

## Reproduce

```sh
python3 -I -B scripts/t1198_recount.py ~/Source/voynich-log/dl results/t1198
python3 -I -B scripts/t1198_compare.py ~/Source/voynich-log/dl results/t1198
```

Add `--set folio=any tilde=split start=mark end=close lost_start=keep agree=all` to the first command, with another
output folder, for the first pass. Both commands exit 0, and two runs gave byte-identical files (Python 3.10.0,
surface-laptop-4). The recount checks its per-paragraph counts against brute-force enumeration. The comparison
fails on 8 fields when q and ch are swapped, as it should.
