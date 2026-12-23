# T1501: recount of T078 and T081

**Verdict: supported.** All 23 deciding values and calls of T078, T081, F078 and F079 reproduce
under the reviewed code's conventions, with the Voynich loader as it ran when logged. F078 stays
control-failed (Dioscorides ratio 0.73). F079 stays control-failed (Macer 1.69, under 2), and the
herbal ratio does not exceed the f58+ ratio by 0.5 (1.98 against 2.16).

## What the verdict rests on

- **Loader.** The logged Voynich values need braced letters deleted, as before T796. The committed
  `vx.lines` keeps them and gives the values below. No call changes.

| Pages | First line % | Later % | Ratio | Logged ratio |
|---|---:|---:|---:|---:|
| herbal (111) | 35.5 | 18.4 | 1.93 | 1.98 |
| f58+ (95) | 30.2 | 14.4 | 2.09 | 2.16 |
| all (206) | 27.5 | 13.0 | 2.11 | 2.18 |

- **Dioscorides control.** The logged 0.73 comes from a text that keeps the editor's footnotes.
  Without them it is 1.41 (791 chapters), as T1445 found, so F078's explanation that first lines
  hold fewer chapter-unique words does not stand. The call still holds under the reviewed tokens.
- **Other Dioscorides steps.** Keeping accents, removing headings, or taking chapters of 11 words
  or more leaves the ratio under 2, with footnotes kept (0.73 to 1.06) or removed (1.41 to 1.43,
  accents only).

## Blind pass

Pushed before any reviewed code was opened (`blind.txt`). Its shares did not reproduce; its page
counts for Macer, herbal, f58+ and all matched. It gave Macer 1.70, herbal 1.93, f58+ 2.15 and all
2.16. Its Dioscorides row (828 chapters, ratio 2.52) is wrong: some chapter elements in the XML
hold later chapters, and the script counted that text twice. `unstated.csv` lists the causes, and
`variants.csv` changes one step at a time.

Read before the blind pass: the two reports, the two task rows, F078, F079, the issue, and only the
docstrings of the two reviewed scripts. Neither says where the texts come from. The Macer text was
found through `historique/README.md` and `extract.py` in the research checkout.

## Text slips

- `scripts/t078_first_line.py:41` says uniqueness is judged against all pages. It is judged among
  herbal pages only, as `results/t078.md:4` says. Line 42 computes a value that is never used.

## Run

From the worktree, with `DL=~/Source/voynich-log/dl` and `R=~/Source/voynich-research`:

```sh
nice -n 10 python3.14 -B scripts/t1501_blind.py $DL $R                    # exit 0, blind.txt
nice -n 10 python3.14 -B -s scripts/t1501_recount.py $DL $R results/t1501  # exit 0, run.log
nice -n 10 python3.14 -B -s scripts/t1501_variants.py $DL $R               # exit 0, variants.csv
```

Each was run twice with identical output (`cmp`). The recount also gave identical files under
`env PYTHONHASHSEED=K` for K in 0 to 4. Research checkout at `816e49d8`.
