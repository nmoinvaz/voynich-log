# T1035 · Reimplementation of label word divisions

**Same-runner disclosure.** I also ran T840. This is a fresh implementation
by the original runner. Independent review requires a different reader.

**Numerical reproduction supported.** All seven [recount checks](checks.csv) match [T840](../t840/README.md).
The original division claim remains **refuted**. On labels with the same readable
letters, IT2a has more eligible words. The difference goes in the opposite
direction from the +64 needed to explain half the ZL surplus.

| Key class | Keys | ZL words | IT2a words | ZL minus IT2a |
|---|---:|---:|---:|---:|
| Missing | 146 | 156 | 0 | +156 |
| Duplicate | 0 | 0 | 0 | 0 |
| Empty or unreadable | 38 | 14 | 22 | −8 |
| Different letters | 199 | 252 | 257 | −5 |
| Same letters | 645 | 650 | 666 | −16 |
| Total | 1,028 | 1,072 | 945 | +127 |

The [key list](keys.csv) puts 136 missing keys on fRos alone, accounting for
145 ZL words. Missing means absent from the admitted label sample. It says
nothing about why the records differ.

## Division and the length cutoff

On the same-letter keys the raw division difference is −11. The length
cutoff removes five more words from ZL, giving D = −16. Both descriptive
checks also match. [Full breakdown](summary.csv) · [Locator exclusions](excluded.csv)

| Sample | Same-letter keys | Raw difference | Length effect | D | Overall difference |
|---|---:|---:|---:|---:|---:|
| Registered | 645 | −11 | −5 | −16 | +127 |
| Omit comma keys | 621 | −22 | 0 | −22 | +105 |
| Admit both excluded locators | 645 | −11 | −5 | −16 | +128 |

## Unstated steps

I counted three plan defects. T840 names T409 and gives the two exceptions,
but a parser built from the written directions still needs these conventions.

| Step | Convention used | Source inspected |
|---|---|---|
| Glyph length | Each of cth, ckh, cph, cfh, ch and sh counts as one glyph. Other letters count singly. | t409_label_closers.py line 15 |
| L locator prefix | Allow no prefix or one of `@ + = * & ~`. The documented slash and exclamation cases enter only the sensitivity. | t409_label_closers.py line 17 and t840_gate.py line 46 |
| Drawing separators | Split at `<->`. Strip `<~>` as a tag. | t409_label_closers.py line 26 and t840_gate.py lines 62–63 |

T1017 had exposed me to the parser conventions. I wrote the new reader from
the [plan](plan.md), the original report and [#443](https://github.com/nmoinvaz/voynich-log/issues/443).
After the toy commit I checked the source lines for undocumented conventions
and made unexpected locator prefixes stop the run. No original code was
imported or executed. The first manuscript pass matched. The result concerns counts under shared conventions. Historical accuracy
remains outside its scope.

## Gate and replay

Commit `8f07e5cd` froze the [toy checks](gate.csv) before any manuscript
counts. Joining a comma on purpose failed the key, net and order checks.
The main partition reconciled with the direct word counts. Swapping the
two readers reversed every signed difference. Self-copies gave zero.
The second run matched all generated CSV files byte for byte.

From the repository root set `DATA` to the directory containing `ivtff/`
with the [two normalized inputs](inputs.csv). Use the Python standard library.

```sh
nice -n 10 python3 -I -B scripts/t1035_recount.py --gate
nice -n 10 python3 -I -B scripts/t1035_recount.py
nice -n 10 python3 -I -B scripts/t1035_recount.py --verify
```

The negative check below must exit with status 1 and print the failed checks.

```sh
nice -n 10 python3 -I -B scripts/t1035_recount.py --mutate
```
