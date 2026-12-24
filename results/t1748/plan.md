# T1748 plan: recount of T1736

Issue #1354. Written before any count. Python standard library, one process, `nice -n 10`.

## Seen before this plan

`results/t1736/` and `results/t1731/` README.md and plan.md (so every target value in them),
`results/t1616/SHA256SUMS`, and F1819. Every hash in `SHA256SUMS` passed. From the data: the sheet
names and columns of the Herne spreadsheets, rows and page counts per codex, the values of the
language, region, status and transcription columns, and the character inventory. No twin, no form
count, no `z`. No T1736, T1731, T1663 or T1616 script or data output was opened.

## Parse steps

Steps the two plans state are followed as written. Steps marked (own) are not stated there. They are
listed in `unstated.csv` once the reviewed code is read.

1. Check every line of `SHA256SUMS`.
2. Herne rows from `manuscript_data_metadata.xlsx`. (own) Keep rows with language `middledutch`.
   (own) A codex is one of the Herne manuscripts when at least 100 of its rows mark local Herne product
   `yes` or `maybe`. All its `middledutch` rows are then used. This must give 13.
3. (own) Page = codex, image file, folio. Regions in sheet order. Lines = the region text split at
   newlines. Words = split at whitespace, leading and trailing punctuation stripped, tokens without a
   letter or private-use character dropped.
4. (own) Abbreviated word: it holds a combining mark or a letter that decomposes to one, a superscript
   letter, U+02BC, a private-use character, or one of the Latin abbreviation letters
   (ꝫ ꝰ ꝑ ꝓ ꝯ ꝟ ꝝ ꝙ ħ ẜ).
5. Folding: casefold, NFC, r rotunda as r.
6. Expansion table from the rich sheet, all codices. (own) Written and expanded words of a region are
   aligned by longest common subsequence. A plain word matches its equal. An abbreviated word matches a
   word with the same first letter that holds its plain letters in order. Plain letters drop marks,
   superscripts and private-use characters, and map ꝑ ꝓ to p, ꝟ to v, ħ to h, ẜ to s, ꝙ to q.
   A spelling enters the table at 2 or more matches with 90% on one expansion.
7. Token: a mid-line word of a line of 4 or more words. Full form: unabbreviated token reading `w`.
   Abbreviated form (A): token whose expansion is `w`. Twin: at least 5 of each in the manuscript.
8. German (all TEI archives) is read for twins and cells only as far as the reviewed code's choice of
   four is needed: it decides nothing. CREMMA records no expansion, so it has no twin.

## Statistic and draws

* Pooled cell: a page, all twins. Stratum: the twin. `z = (O - E) / sqrt(V)`, `E` and `V` summed over
  twins (hypergeometric), page enters at `V >= 2`. Statistic: mean `z^2` over pages.
* Null: 10,000 permutations within each stratum. q99 = 9,900th smallest. Pass: strictly above (slack
  1e-9). p = (1 + at or above) / 10,001.
* Planted copy: one lean per page, normal, SD .6 log-odds. Labels redealt per stratum by Fisher's
  noncentral hypergeometric, total kept (binomials conditioned on the total).
* Forecast: 1,000 copies, qualifies at 970. Control: first qualifying manuscript, 20 copies, passes at
  18. Seeds are our own (1748 based, string seeds per manuscript and arm), not the target's.
* Beside: strata twin by line fifth `5i // (n - 1)`; strata twin by scribe and work (columns `scribe`,
  `content`); ground-truth pages only (all regions `GT`) and the other pages only; T1731's page by twin
  cell (stratum twin by fifth, V >= 2) with its own forecast.

## Tolerances

| Kind | Tolerance |
|---|---|
| counts, pages, twins, manuscripts, shares of tokens, mean `z^2` | equal to the last printed digit |
| q99 | 4 x sqrt(2) x SE_q + half the last digit. SE_q: half the gap between the own null's quantiles at .99 -/+ sqrt(.99 x .01 / 10,000) |
| power of 1,000, control of 20, p | 4 x sqrt(SE_t^2 + SE_o^2) + half the last digit. Binomial SE with the draws the reviewed code ran. Where either is at 0, 1 or the floor, both SEs from pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2) |

## Rows that decide

* 6 manuscripts qualify, and which (by page count and value).
* For each of the 6: page count, power, mean `z^2`, q99, p, and above q99.
* Control count (20 of 20) and its gate.
* 6 of 6 above q99; the q99 range 1.18 to 1.39.
* H1 2.93 and H5 4.32 with scribe and work held; 6 of 6 still above.
* 1 of 38 manuscripts qualifies under page by twin cells.

All other numbers in F1819 and T1736's report are compared and reported, not deciding.

## Decision

supported: every deciding value matches and the gates and the call follow. refuted: one fails, with a
concrete case. undecided: a check cannot run. If the reviewed code's convention differs from an (own)
step, the numbers are judged under the reviewed code's, and the blind values are shown beside them.
