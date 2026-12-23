## T1483 plan (written before any count)

Recount of T431 (F486). Sources read before this plan: issue #1086, results/t431/t431.md, the T431, T419 and T1483 rows,
results/t419b/t419b.md, findings F486, F487, F458 and F460, and the module docstring (not the code) of
scripts/t431_width_budget.py. The docstring was needed: neither the report nor the row states the split regex, the strata,
the plant's steps or p. results/t419b/t419b.md does not state the body and closer split.

### Parse steps (blind pass)

1. Font: ~/Source/voynich-log/dl/fonts/EVA2.ttf, sha256 starting 80862a77. Read cmap (format 4, else 6, else 0) and
   hmtx with struct. Letters: a to z without w (25).
2. Text: dl/ivtff/ZL3b-n.txt and IT2a-n.txt, loci of type P only. Page from the page header.
3. Remove <!...> comments and <%>, <$>; <-> and <~> split words; other tags removed. [a:b] takes a. Braces: keep the
   letters (committed loader); second variant deletes {...} (loader as logged). Split at . , and spaces.
4. Keep words made only of the 25 letters.
5. Split with ^(.*?)([ao]?i*[nrlmsg]|y)$ ; keep tokens with a non-empty body and a closer.
6. C = Pearson r(body width, closer width). Glyph-count r the same with all widths 1.
7. D = sum over tokens of (x - stratum mean x)(y - stratum mean y) / n, over sd x * sd y; stratum = page x body's last
   letter.
8. Null: 1,000 permutations of the 25 widths, random.Random(1483); p = share of tables with r <= real r.
9. Plant (ZL, seeds 0 to 9): shuffle closers within stratum; for each token draw two closers from its stratum with
   replacement and keep the one that brings body + closer nearer the page's mean real word width (tie: first). Each seed
   gets its own 1,000 tables.

### Tolerances

- Exact (token counts, widths, r, D, glyph-count r): equal at the last printed digit.
- Null medians: 4*sqrt(SE_t^2 + SE_o^2) + half the last printed digit. SE_o is a bootstrap SE (500 resamples) of the
  median; SE_t = SE_o (both 1,000 tables).
- p values: same form, SE = sqrt(p(1-p)/n), n = 1,000; pooled SE if either p is 0, 1 or 1/1001.
- Plant per-seed r, null median, p, D, D null median, D p: the seed streams need not match, so each T431 seed value is
  compared with the own 10-seed mean; SE_t = SE_o = the own sd across seeds (not less than the binomial SE for p).
- F486 ranges (plant null -.50 to -.51, p .016 to .032): each end against the own minimum and maximum with the same
  tolerance as a single seed.
- Flagged seeds (0 of 10): share, pooled SE with n = 10.
- Draw counts are revised to the code's count once the code is read, if it differs from 1,000.

### Deciding rows and rule

Deciding: ZL and IT2a tokens, r, null median, p; each plant seed's r, null median and p; plant flagged count; the call.
Not deciding: D columns, glyph-count r, font facts (qokeedy = 3983, widths mostly 520 to 610). Naibbe and Timm are
taken as printed; their p >= .05 enters the call.

Call: padding if p < .01 in ZL and IT2a, Naibbe and Timm p >= .05 and the plant p < .01 in >= 9 of 10 seeds; refuted if
real r >= null median in ZL and IT2a; else undecided. A failed plant is reported as control-failed.

supported if every deciding value matches and the control outcome and the call follow; refuted if one fails under the
reviewed code's convention, with the case; undecided if a check cannot run.
