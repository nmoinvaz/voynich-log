# T920 · Independent recount of T895

[Issue 523](https://github.com/nmoinvaz/voynich-log/issues/523). Written before any check ran.
No T895 or T865 code was opened. Only tag types and characters of the IVTFF files were surveyed.

## Inputs

`results/t895/plan.md` and `README.md` for the rule, `results/t865/plan.md` for the reader it names.
Python 3.10 standard library, one process, below-normal priority. Data: `dl/ivtff/ZL3b-n.txt` and
`IT2a-n.txt`, sha256 as in `results/t847/sources.csv`. Seed `Random("920:<reading>")`. `results/t895/
results.csv` and `reader.csv` are read only to compare.

## Rule as recounted

1. Reader. P loci of pages with `$L` A or B, fRos out. Delete `<!..>`, `<@..>`, `<%>`, `<$>`. `<->` and
   `<~>`, commas and periods separate words. `[a:b]` takes `a`. `{x}` keeps x. A token that is not
   `[a-z]+` is dropped, and its neighbors become adjacent. A line is a locus with at least one token.
2. Pairs. Adjacent tokens within a line. A pair of identical or edit-distance-1 words (Levenshtein
   on letters) is dropped, in the manuscript order and in every draw (judged again on each draw).
3. Glyphs. `ch`, `sh` or one letter. First and last glyph of a word. Length is the glyph count. Gallows
   kinds of a word are the set of its glyphs in {p or f, t, k}. A pair shares a kind if the sets meet.
4. Band. Bit length of the word type's token count over all tokens of its Currier language in the
   reading (every kept token, in lines of any length).
5. Strata. (page, band, position). Position is first, last or middle, with first taking a one-word
   line. Every kept token is in a stratum. A word alone in its stratum never moves.
6. Null. Tokens exchanged within strata, pair slots fixed, `D` draws. One set of draws serves all four
   arms. Per draw each arm's statistic is taken over the pairs left after the near drop.
7. Arms.
   - length: Pearson correlation of the glyph lengths of the first and second word over pairs.
     Excess = observed minus null mean.
   - first, last: share of pairs with the same first or last glyph. Excess = observed / null mean - 1.
   - gallows: share of pairs sharing a kind, same excess.
   - null sd: sd over draws (of the share divided by the null mean for the three share arms).
   - upper = excess + 1.645 null sd. p = (1 + draws with null >= observed) / (1 + D).
8. Calls as filed: supported if excess >= bar and p <= .001 in both readings; refuted if upper < bar
   in both; else undecided. Bars .02, .05, .05, .05.
9. Compare every row of `results/t895/results.csv`: pairs and pairs_dropped exactly, observed to 5
   decimals, excess to 3 decimals within Monte Carlo error, null mean, null sd and upper likewise, p
   within Monte Carlo error, the call exactly. Also `reader.csv`: pages, lines, tokens, in-line pairs,
   strata, strata of one.

## Monte Carlo tolerance

A null-based value differs from T895's by at most `.0005 + 3 sd sqrt(1/D + 1/10000)`. For p the bound
is `3 sqrt(p(1-p)/D + p(1-p)/10000) + 2/D`. T895 drew 10,000. `D` is set in the README.

## Unstated steps

First convention is used. Each alternative is run alone with fewer draws and logged in `unstated.csv`.
Reproduction counts under the first convention, or one shown later to be T895's.

| # | Step | First convention | Alternative |
|---|---|---|---|
| U1 | Near pairs in a draw | judged on each draw | slots dropped as in the manuscript order |
| U2 | Non `[a-z]+` token | dropped, neighbors adjacent | line cut there |
| U3 | One-word line position | first | last |
| U4 | Strata hold | every kept token | tokens of lines with two or more words |
| U5 | Length correlation | across pairs, pair-end moments | token moments over all pair ends |
| U6 | Gallows kind of a word | set, pair shares if sets meet | first gallows glyph only |
| U7 | Band counts | all kept tokens | tokens in lines with two or more words |
| U8 | p | (1 + k)/(1 + D) | k/D |
| U9 | Edit distance on | letters | glyph tokens |
| U10 | Locus suffix | all P loci | drop suffix loci |

## Verdict rule

Supported if every decisive number reproduces: the eight rows of `results.csv` and `reader.csv`.
Refuted if one fails under every convention, with a concrete case at file:line in `checks.csv`.
Undecided if a check cannot run. Beside, not decisive: the gate, the lag, Bible, Timm and Naibbe
tables, the beside variants. The gate plants draw from T895's seeds and are not rerun.

## Replay

```sh
python3 -I -B scripts/t920_recount.py ~/Source/voynich-log/dl results/t920
```

Two runs must give byte-identical tables.
