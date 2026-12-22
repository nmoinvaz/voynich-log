# T911 · Independent recount of T900

[Issue 514](https://github.com/nmoinvaz/voynich-log/issues/514). Written before any check ran.
No T900 or T898 code was opened. The recount of T909 used the same terms and the same IVTFF reader
logic, rewritten here.

## Inputs

`results/t900/plan.md` and `README.md` for the rule. `results/t898/plan.md` and `README.md` for the
parser T900 cites. Python 3.10 standard library, one process, below-normal priority, no random
numbers. Data: `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`, sha256 as in `results/t847/sources.csv`.

## Rule as recounted

1. Tokens. Every P locus on every page including fRos. Strip comments, `<%>` and `<$>`. Replace
   `<->` and `<~>` by a break. Take the first alternative of `[a:b]`. Break at `.` and `,`.
2. Keep a token if it matches `[a-z?]+`, holds exactly one `?`, and has at least 3 atomic glyphs.
   The left run and the right run of the `?` are parsed separately into glyphs (ch, sh, cth, ckh,
   cph, cfh, other letters), and the `?` counts as one unit. n = left + 1 + right.
3. Position. First if the left run is empty, last if the right run is empty, internal otherwise.
4. Null. Each word has its mark uniform over n slots, so an edge has probability 2/n.
5. Expected edges = sum of 2/n. Observed edges = first + last. Upper p = exact P(X >= observed),
   with X the sum of independent Bernoulli(2/n), by exact integer convolution.
6. Rows: {ZL3b, IT2a} x {all pages, numeric pages}. Numeric pages exclude fRos.
7. Gate numbers recomputed from the same lengths: cutoff = least x with null tail <= .05, exact null
   rejection, and exact power at threefold edge odds (edge slot weight 3, internal weight 1). Length
   histogram compared with `lengths.csv`.
8. Compare every row of `results/t900/score.csv` (counts exact, expected to 2 decimals, p to 3
   significant figures), plus `gate.csv` and `lengths.csv`.

## Unstated steps

The first convention is used. If a published number fails, each alternative is tried alone and logged
in `unstated.csv`. Reproduction counts under the first convention, or under one shown later to be
T900's convention by reading its code.

| # | Step | First convention | Alternatives |
|---|---|---|---|
| U1 | Separators | `.`, `,`, `<->`, `<~>` split | commas join; drawing marks join |
| U2 | Locus | type P, any marker, no suffix letter | any type; suffix loci kept |
| U3 | Alternatives, ligatures | first alternative; `{..}` content kept | second alternative; braces make a token unreadable |
| U4 | Glyph tokenizer | benches then ch, sh atomic | ch, sh only |
| U5 | Duplicate loci | each locus line counted | keyed, last wins |
| U6 | Numeric pages | every page except fRos | pages matching f<digits>[rv]<digits>? only |
| U7 | Comments `<!..>` | removed | none |

## Verdict rule

Supported if every decisive number reproduces: the two all-page rows (words, first, internal,
last, edges, expected, upper p). Refuted if a decisive number fails under that reading, with a
concrete case at file:line in `checks.csv`. Undecided if a check cannot run.

## Replay

```sh
python3 -I -B scripts/t911_recount.py ~/Source/voynich-log/dl results/t911
```

Two runs must give byte-identical tables.
