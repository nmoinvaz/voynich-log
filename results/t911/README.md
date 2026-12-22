# T911 · Independent recount of T900

[Issue 514](https://github.com/nmoinvaz/voynich-log/issues/514) · [Plan](plan.md) ·
[Checks](checks.csv) · [Scores](score.csv) · [Words](words.csv) · [Unstated steps](unstated.csv)

**Supported.** Rebuilt from `results/t900/plan.md` and `README.md` and the T898 plan, with no T900 or
T898 code opened, the recount reproduces all 4 rows of `results/t900/score.csv`. Counts are exact,
expected edges match to 6 decimals and p to 10 significant figures. `score.csv` here is byte-identical
to T900's.

| Decisive number | T900 | T911 | Match |
|---|---|---|---|
| ZL3b all: words, first, internal, last | 66, 16, 31, 19 | 66, 16, 31, 19 | yes |
| ZL3b all: edges / expected | 35 / 28.94 | 35 / 28.938961 | yes |
| ZL3b all: upper p | .0766 | .07663340974 | yes |
| IT2a all: words, first, internal, last | 44, 17, 20, 7 | 44, 17, 20, 7 | yes |
| IT2a all: edges / expected | 24 / 20.52 | 24 / 20.523810 | yes |
| IT2a all: upper p | .1772 | .1771902572 | yes |

## What ran

| Step | Result |
|---|---|
| Source sha256 (ZL3b, IT2a) | match T847's `sources.csv` |
| Numeric-page rows | match: ZL3b 64 words, 34 edges, 28.14, p .0808; IT2a unchanged |
| fRos | two ZL3b words (`?opar` first, `ok?dy` inside), at `ZL3b-n.txt:5421` and `:5428` |
| Length histogram | equal to `lengths.csv` for both readings |
| Cutoffs 36 and 27, exact null .0461490755 / .0315407187, exact power at 3x .9952442144 / .9479950349 | match `gate.csv` |
| Convolution against enumeration of every placement of three toy words | equal for 0 to 3 edges |
| Checks | 57 run, 0 fail, so `checks.csv` lists no failing case |
| Replay | two runs byte-identical (score, checks, words, unstated) |

Exit codes were 0 throughout.

## Unstated steps

Each row of `unstated.csv` is a full rerun with one convention changed.

| # | Step | Convention used | Alternative and effect |
|---|---|---|---|
| U1 | Separators | `.`, `,`, `<->`, `<~>` split | commas joined: ZL3b 60 words, not 66. Drawing marks joined: 68 |
| U2 | Locus | type P, any marker, no suffix letter | any type: 104 ZL3b words. Suffix loci kept: no change |
| U3 | Alternatives, ligatures | first alternative, braces content kept | second alternative: 88 words. Braces unreadable: no change |
| U4 | Glyph tokenizer | benches, ch, sh atomic | ch and sh only: 67 words |
| U5 | Duplicate loci | each line counted | keyed, last wins: no change |
| U6 | Numeric pages | every page except fRos | f-digits pages only: no change |
| U7 | Comments `<!..>` | removed | not varied |

Separators, locus type, the alternative rule and the bench rule are decisive. The others are not
exercised by these data.

## Limits

- The recount shares T900's inputs and the same nulls. It cannot test whether a lone `?` is the right
  unit or whether the uniform-placement null is fair.
- The parse draws on the T442 rules as T898 and T900 state them. T442's code was not read.
- T900's code was not read after the recount. The conventions above reproduce its numbers, which is
  the only evidence that they are its conventions.

## Replay

```sh
python3 -I -B scripts/t911_recount.py ~/Source/voynich-log/dl results/t911
bash scripts/t911_unstated.sh ~/Source/voynich-log/dl results/t911/unstated.csv
```

The script reads `results/t900` tables only to compare.
