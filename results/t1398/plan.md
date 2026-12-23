# T1398 plan: recount of T062

Written before any count.

## Read so far

results/t062.md, results/t061.md, the task rows of T061, T062 and T1398, finding F055
and issue #1001. No T062 or T061 script, import or log has been opened.

## Voynich text

Source: dl/ivtff/ZL3b-n.txt.

1. A page is a `<fNNN>` header line. Its language is the header's `$L` value. Pages with
   neither A nor B are dropped.
2. A line is one locus line `<page.n,...>`. All locus types are kept (paragraph, label,
   circle, radius).
3. `<!...>` comments are removed. `<->` separates words. Other `<...>` markers are removed.
4. `[x:y]` takes the first reading. `{...}` keeps its letters and loses the braces.
   `@nnn;` stays as one sign.
5. `.` and `,` both separate words. Apostrophes stay. Words with `?` are kept.
6. A and B are counted apart, each with its own word frequencies.

## Measure

- Mid-frequency type: 5 to 99 tokens (both ends included) within that language.
- Repeat occurrence: any token of such a type after its first, in reading order.
  Their number is the sum of (tokens - 1) over the types.
- Same-line repeat: a repeat occurrence whose previous occurrence is on the same line.
- Share = same-line repeats / repeat occurrences.
- Shuffle: permute the words of each page among themselves, keeping line lengths.
  Types and denominator do not change.
- Ratio = share / mean shuffled share.
- Own draws: 2000 per language, `random.Random` seeded per language from 1398.
  The exact expected share under the shuffle (hypergeometric) is reported beside it.

The task row says "same line (or same 8-word window for texts without lines)". The
report's table header and F055 say "8-word window". Voynich has lines, so the same-line
reading is the stated one and is what T062 is judged on. Window readings are computed
and shown beside it, and do not decide.

## Variants computed in the blind pass (not deciding)

- denominator = all mid-frequency tokens instead of repeat occurrences;
- `{...}` letters deleted (the loader before T796);
- paragraph loci only;
- words with `?` dropped;
- `,` not separating words;
- frequencies taken over A and B together;
- 8-word window: previous occurrence at most 7 words back;
- 8-word window: fixed blocks of 8 words from the start of each page.

## Code conventions

After the blind counts are committed and pushed, T062's code is read. Each step this
plan or the report leaves open takes the code's convention, is listed in unstated.csv
with its effect, and T062 is judged under it. A step that the task row or issue states
(same line for Voynich, 5 to 99 tokens, within-page shuffle) keeps the stated form; if
the code did otherwise and only that reproduces the printed values, it is reported as a
failing case.

## Tolerances

| Row | T062 value | Kind | Tolerance |
|---|---:|---|---|
| A share | 2.31% | exact | equal at two decimals |
| B share | 1.49% | exact | equal at two decimals |
| A shuffled share | 1.94% | draw | 4·sqrt(SEt² + SEo²) + 0.005 points |
| B shuffled share | 0.91% | draw | 4·sqrt(SEt² + SEo²) + 0.005 points |
| A ratio | 1.19 | draw | 4·sqrt(SEt² + SEo²) + 0.005 |
| B ratio | 1.64 | draw | 4·sqrt(SEt² + SEo²) + 0.005 |

SEo = sd of own shuffled shares / sqrt(own draws). SEt = SEo·sqrt(own draws / target
draws). Target draws are 10 (F055), replaced by the number the code ran once it is read.
The ratio's SE is ratio · SE(shuffled share) / mean shuffled share. No p value is
involved, so the pooled rule for shares at 0 or 1 does not arise.

## Deciding rows

The six rows above, plus two calls, for A and for B:

- ratio above every language (largest printed: 1.12);
- ratio within 25% of Timm's printed 1.40, that is 1.05 to 1.75.

The calls are judged on the own-draws ratio. F055's A and B ratios (1.19, 1.64) are the
same rows. The five language ratios and Timm's 1.40 are taken as printed. F055's later
caveats from other tasks are out of scope.

## Verdict

supported: every deciding row matches and the calls follow. refuted: one fails under the
reading above, with the concrete case. undecided: a check cannot run.
