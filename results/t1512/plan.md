# t1512 plan (frozen once pushed)

Issue #1115, T1512: independent recount of T055 (results/t048_055.md, F058), measure of T054
(results/t054.md). Runner surface-laptop-4, Python 3.10 standard library, one process, below-normal
priority. Branch runs/i1115-t1512.

## What I have read and not read

Read before this plan: the issue; results/t048_055.md; results/t054.md; the T054 and T055 rows of
tasks.csv; finding F058; the closing comments of #1015 (T1412), #1048 (T1445) and #1100 (T1497);
the docstring of scripts/t048_055_genres.py (two lines, no file names in it); scripts/t1266_fetch.sh
and results/t1266/sources.sha256 (to find the Apicius, Dioscorides and Sworn Book URLs).
Not read and not run before my counts are pushed: scripts/t048_055_genres.py beyond the docstring,
every t054 script, every t1497 file, results/t1412, results/t1445, results/t1497.

What the closing comments told me (exposure, listed in the README):
- T1412: T054's Voynich shares reproduce with letters inside `{...}` deleted (the loader as logged) and
  edit distance on characters (EVA letters), not glyph units.
- T1445: the logged Dioscorides loader keeps the editor's footnotes (45% of its words).
- T1497: the Liber iuratus stream is mostly English; the psalm row also holds Hebrew Psalms 120 and 137
  (Vulgate numbering is in play); the two ratios use only the first 20,000 words of the 30,000-word texts.

I have read t184_192.py, t156_161.py, t162_169.py, t051_uniformity.py, the t044 spectrum and the T110 and
T116 code in earlier sessions. My code imports none of them.

## Texts (first reading; any change made to match a printed word count is listed as fitted)

Tokens are lower-cased word forms. A word is a maximal run of letters of the text's script.

| Row | Source | First reading |
|---|---|---|
| Apicius (Latin), 7,733 | thelatinlibrary apicius1-5.shtml (hashes = results/t1266/sources.sha256) | HTML tags stripped, entities decoded, Latin letters, lower case |
| Macer (Latin), 13,967 | research/2026-11-18-opcheor-paralleles/latin/vers.tsv, column texte_edite | all rows in file order, letter runs, lower case |
| Dioscorides (Greek), 30,000 | First1KGreek tlg0656.tlg001 (hash as T1266) | all text in the TEI body including notes (logged loader), first 30,000 Greek words |
| Liber iuratus, 30,000 | esotericarchives juratus.htm (hash as T1266) | tags stripped, first 30,000 words |
| Genealogies 1 Chr 1-9 (Latin), 5,209 | dl/bible/Latin.xml | verses of b.1CH.1 to b.1CH.9 |
| Census lists (Latin), 3,923 | Latin.xml | chapters Num 1, 2, 3, 7, 26 |
| Psalm 119 + Ps 136 (Latin), 2,230 | Latin.xml, Vulgate numbering | chosen chapters fitted to 2,230 words (candidates: 118+135, 119+136, 118+119+135+136, 118+136) |
| Latin Bible narrative, 30,000 | Latin.xml | first 30,000 words from Genesis on |
| Voynich A and B | dl/ivtff/ZL3b-n.txt | pages with `$L=A` or `$L=B`; paragraph (P*) loci; words split at `.` and `,`; `[a:b]` first reading; `{...}` deleted with its letters (logged reader); `<!...>` comments removed; words holding `?` kept as written unless fitted otherwise |

Pages for the genre texts: consecutive blocks of 300 words, the last block short, kept as its own page.
Pages for the Voynich: manuscript folios.

## Measure (T054, from the report and task row)

For each token, the share with an earlier token within the previous 10 positions whose type differs from its own by
exactly one edit (Levenshtein 1 on characters: one substitution, insertion or deletion). The window is on the
token stream across page boundaries (the whole stream is one sequence). Excess = real share minus the mean
share over 5 within-page shuffles, in percentage points, printed to 0.1.

Shuffles: random.Random(f"1512:{row}:{k}"), k = 1..5, shuffling each page's tokens in place, page order kept.
For the spread I run 100 more shuffles (k = 6..105) and take sd of one shuffle's share; SE_own = sd / sqrt(5).
These 100 are used only for the SE and for reporting the expected excess; the judged excess is the 5-shuffle one.

## Tolerance

SE_target = SE_own (target also ran 5 shuffles; its SE is not printed).
An excess matches if |own - target| <= 4 * sqrt(SE_target^2 + SE_own^2) + 0.05 points.
The real Voynich shares (23.1 and 23.6) are exact and must match to the printed digit. The Voynich shuffled
shares (20.7 and 20.8) use the same tolerance with 0.05 half-digit.
Word counts of the eight genre texts must match exactly (7,733; 13,967; 30,000; 30,000; 5,209; 3,923; 2,230; 30,000).
Page counts: the report prints none; I list mine.
Where a value depends on set or dict order I report it over PYTHONHASHSEED 0 to 4 (my code is order-free; the check is run once).

## Deciding rows

1. Word counts, 8 rows.
2. Excess of the 8 genre rows (Apicius +0.2, Macer -0.1, Dioscorides +0.9, Liber iuratus +0.8, genealogies -0.5, census -0.7, psalms -1.5, narrative -0.0).
3. Voynich A and B: real share, shuffled share, excess (+2.4, +2.8).
4. The call: no genre excess reaches the +2.0 bar and the Voynich excess exceeds it in A and B.

Verdict: supported if every deciding value matches and the call follows; refuted if one fails, with a concrete case; undecided if a check cannot run.
If the values reproduce only under the loader as it ran when logged (braces deleted; Dioscorides with footnotes), I judge under that
loader and report the committed-loader values beside them.

## Runs

`python3 -I -B scripts/t1512_recount.py DL SRC OUT`, run twice, outputs byte-identical (cmp). Home paths never written.
