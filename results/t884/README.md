# T884: the Bible reader's markup words

**Supported by the rule, on three counts only.** With the XML parsed, T859's permuted false calls move from 4 and 4 to 5 and 5, and T865's plant count from 960 to 963. No published median, no natural stretch call and no pass/FAIL moves.

The three counts are draws on text that shifted when the markup words left. Had the rule counted only medians, natural calls and pass/FAIL, the verdict would be refuted.

Issue #487, plan `plan.md`, scripts `scripts/t884_reader.py` and `scripts/t884_rerun.py`.

## Which readers count markup as words

| reader | Dutch | Italian | other 17 languages |
|---|---:|---:|---:|
| `t848_brevity.bible_words` | 376 | 72 | 0 |
| `t859_surprisal.bible_tokens` | 376 | 72 | 0 |

Dutch `<sup class="versenum">` adds "sup class versenum sup". A self-closing Italian verse adds the next verse's opening tag, "seg id b mat type verse". `fixture.csv` shows both on one verse. Importers are listed in `plan.md`.

## Moved numbers

| task | number | bar | stored | parsed |
|---|---|---:|---:|---:|
| T859 | permuted false supported, of 1,900 | <= 57 | 4 | 5 |
| T859 | permuted false reversed, of 1,900 | <= 57 | 4 | 5 |
| T865 | plant on shuffled stretch found, of 1,000 | >= 900 | 960 | 963 |

All other compared numbers are unchanged (`numbers.csv`), including:

- T848: 190, 0, 0 and 997, and all 12 Bible rho min, mean and max values.
- T859: median -.090 (A -.106, B -.072), 0 of 190, 979, 29 and 19 called reversed.
- T865: median -.155 (A -.136, B -.164), 182 of 190, 0 and 5 false calls, largest +.006.

Largest change on one natural stretch (`stretches.csv`):

| task | stretch | stored | parsed |
|---|---|---:|---:|
| T848 rho | Dutch B 2 | -.3545 | -.3601 |
| T859 rho_c | Dutch A 2 | -.0189 | -.0309 |
| T865 delta | Dutch A 3 | -.1264 | -.1233 |

## Acceptance

| item | result |
|---|---|
| plan and fixture table committed before any rerun | da5d40a2 |
| original reader reproduces the stored Dutch and Italian rows | pass, 3 of 3 tasks |
| merging the stored rows gives the stored `controls.csv` | pass, 3 of 3 |
| parsed rows again without `-I`, hash seed 4242 | 60 of 60 files byte-identical |
| merge and fixture again | byte-identical |

## What ran

macmini, 2 processes at nice 10, numpy threads 1. Every job exited 0, in under 2 minutes for both readers.

```
uv run --no-project --with numpy --python 3.14 python -I -B scripts/t884_reader.py DL WORK results/t884
... scripts/t884_rerun.py REPO DL WORK run t848|t859|t865 as_read|parsed 0/2|1/2
... scripts/t884_rerun.py REPO DL WORK merge results/t884
```

T879 (#482) had no script or controls on any pushed branch, so it was not rerun. `t864_curves.py` uses the T859 reader and publishes Bible medians of h_n; it has no control step, the rule does not name it, and it was not rerun.

## Disagreements with published text

Both hold under the stored rows, so neither comes from the reader.

- T859's README and F945 say no language mean is above 0. Albanian's is +.0018, with 7 of 10 stretches positive.
- T848's README gives -.241 for the largest B-size rho_all. The value is -.240497, so -.240 (`beside.csv` rounds it to -.2405 first).

## Not covered

- 31 other scripts carry their own copy of the regex reader. Which of them read Dutch or Italian was not checked.
- Albanian holds 64 escaped annotations such as `<aaa see>`, which every reader keeps as words.

Proposed caveats: `caveats.csv`.
