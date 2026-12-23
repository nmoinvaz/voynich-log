# T1339: independent recount of T403 (#942)

**Verdict: supported.** All 20 counts, 4 swap shares and the call "not dyslexic-like" in the Voynich rows of
`results/t403/t403.md` follow under T403's reviewed conventions, as do the six values F427 repeats.

The call depends on an unstated step. With one EVA letter as the symbol, ZL A's swap share is .0209, above the .0139
bar, so T403's rule would give "undecided".

## Results

| Row | Pairs | Sub | Ins | Del | Swaps | T | (Sub + ins) / pairs |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL A | 6783 | 4094 | 1855 | 780 | 54 | .007961 | .877 |
| ZL B | 5628 | 3259 | 1574 | 748 | 47 | .008351 | .859 |
| IT A | 6934 | 4187 | 1890 | 801 | 56 | .008076 | .876 |
| IT B | 5784 | 3365 | 1618 | 751 | 50 | .008645 | .862 |

`checks.csv`: 31 checks, 0 fail. No deciding value is draw-based. The Bible, error-planted and Timm rows and the control
were not recounted.

## Unstated steps

None of these is in t403.md, the task row or F427. The numbers are judged with the reviewed convention
(`scripts/t403_dyslexic.py`, loader `lines` in `scripts/t328_gap_junction.py`). Each was changed alone.

| Reviewed convention | Alternative | Failed checks of 31 | Call |
|---|---|---:|---|
| Symbol is a glyph: cth ckh cph cfh ch sh or one letter | one EVA letter | 31 | fails |
| Paragraph (P) loci only | all loci | 30 | holds |
| Base types are also variants, so two close base types count twice | non-base variants only | 30 | holds |
| `<->` splits words | joins | 28 | holds |
| A word with any non a-z character is dropped | kept | 25 | holds |
| A comma splits words | joins | 16 | holds |
| `[a:b]` takes the first reading | the second | 16 | holds |
| `{..}` keeps its letters | word dropped | 16 | holds |
| `<~>` joins words | splits | 8 | holds |
| Only pages f<n>r/v, so fRos is skipped | every page | 0 | holds |

Also taken from the code, with no alternative run: language from the page header `$L`; the first 10,000 tokens in file
order; insertion means the variant is longer than the base. Position markers make no difference, since only `@ + * =`
occur on paragraph loci.

## Disagreements with the text

- Symbol unit: 74 of the 103 ZL A swaps counted in EVA letters exchange a bench letter (c, h) with a gallows letter
  (k, t, p, f). These come from EVA spelling one benched gallows as three letters. ZL B has 27 of 54.
- "Almost all substitutions and insertions" (F427) is loose. They are 86 to 88% of pairs, and deletions are 12 to 13%.

## How independent

- The plan (533d12b2) and blind counts (fbbba1fb) were pushed before I opened T403's script or what it imports.
  I never opened `results/t403/run.log`.
- Not fully blind. My handover notes from earlier recounts, read before the plan, describe the T328 loader (P loci,
  first reading, a-z words, `<->`). A search of findings.csv and STRUCTURE.md also showed F1090, which names one line of
  the error model. That model is out of scope.
- The blind default (EVA letters, `<->` joins) matched none of the 20 counts.
- One blind sweep cell matched 15 of 20: glyphs, P loci, comma and gaps split. ZL A, IT A and IT B were exact and ZL B
  was off by 1 to 5. It was picked by its match, so it is fitted. The rest was the `<~>` rule.
- The sweep's gap toggle was not in the plan. I added it before any count.
- `t1339_compare.py` reuses the blind script's counting and adds its own page filter and toggles.

## Runs

Python 3.10.0 standard library, one process, below-normal priority, about 30 s for both scripts. Exit 0.
A second run gave byte-identical `blind.json`, `reviewed.json`, `checks.csv` and `unstated.csv`.

```sh
py -3.10 -I -B scripts/t1339_recount.py DL results/t1339
py -3.10 -I -B scripts/t1339_compare.py DL results/t1339
```

DL is the IVTFF folder. Negative control: the blind default fails all 31 checks.
