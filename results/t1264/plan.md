# T1264 plan: independent recount of T719 (item 2's halves by hand)

Written before any count. Issue #867.

## Independence

Read so far: issue #867, `results/t719/plan.md`, `expect.md`, `t719.md`, finding F831, and the headers, locus types and characters of the two IVTFF files. No T719 or T690 script, JSON or log has been opened. The runner holds no memory of their code. A memory index line says T719 was replayed (T1100); that note was not opened.

Run on the Mac mini with python3.14 -I -B at nice 10, per the coordinator. The issue names surface-laptop-4 and Python 3.10.

## Parse, phase A (the recount's own reading)

1. Files `ZL3b-n.txt` (decides) and `IT2a-n.txt`.
2. Page header gives hand `$H` and Currier language `$L`. Pages with no digit hand (f115r) are left out.
3. Keep loci whose type starts with `P` (paragraph text).
4. Remove `<!...>` comments, `<%>` and `<$>`. `<->` breaks a word. `[a:b]` takes the first reading. Braces are dropped and their content kept. `@NNN;` becomes `?`.
5. Words split on `.` and `,`. Apostrophes are dropped. Words are lower case. A word holding `?` is kept.
6. A glyph is one EVA letter. F is a word's first letter, L its last. A junction with `?` on either side is dropped.
7. A paragraph starts at `<%>` and ends at `<$>`, or at a new page.
8. Cells: hand 1 (A pages), hands 2, 3, 5 (B pages), A-1 (A pages of any other hand). Pooled cells: all pages of a language.
9. Place in line: first, inner, last. Line class: first line of its paragraph, last line, inner line.

## Statistics

- Junctions: adjacent words of one line.
- MI: mutual information of (L of word i, F of word i+1). Same-glyph: O = junctions with L = F.
- Null: within each line, inner words are permuted among the inner slots; first and last words stay. 200 permutations. z = (observed - mean) / sd. Screen O/E = O / mean.
- Exact E: the sum over junctions of the chance of L = F under that permutation. No draws.
- Base: words permuted among slots of the same paragraph, place in line and line class.
- Plant 1: left to right, each word after the first has its first letter redrawn with chance `mix` from the language's pooled F given previous L.
- Plant 2: left to right, when a word's F equals the previous word's L, with chance `q` it takes another letter drawn from the language's pooled mix of F.
- Strengths: the eight `mix` and `q` values printed in T719's plan. Their 10% rule is checked on 20 pooled bases of my own.
- Bars: 95th percentile of 20 unplanted MI z (present and found if above), 5th percentile of 20 unplanted same z (if below). Linear interpolation. A hand is testable for a half at 16 of 20.

## Draws and tolerances

Exact values match exactly, at T719's printed digits: lines, pages, junction O, exact E (1 decimal), exact O/E (3 decimals), and the three observed O/E differences.

The hand tables' O/E (2 decimals) and pooled O/E (3) divide by a 200-permutation mean, so they are draw-based here. The issue lists O/E as exact; that is read as the exact-expectation O/E.

For a draw-based value the tolerance is 3 SE plus half a unit of T719's last printed digit:

| Value | My estimate | SE |
|---|---|---|
| real z, screen O/E (hands, pooled) | mean of 40 blocks of 200 permutations | sd of the blocks x sqrt(1 + 1/40) |
| bar, plant count | 100 bases per cell; 4,000 resamples of 20, each with its own bar and count; the mean | sd over resamples; for a count at least sqrt(20 p (1-p)), p = (found + 0.5) / 101 over the 100 bases against their pooled bar |
| calibration planted mean and target | 20 pooled bases, at T719's strength | sd / sqrt(20) of the paired (planted - halfway) |
| bootstrap interval ends, share above 0 | 2,000 page draws, 40 seeds | sd over seeds x sqrt(1 + 1/40) |

The calibration passes if |planted - target| <= 10% of the target + 3 SE. F831's "within 4%" passes if |planted - target| <= 4% of the target + 3 SE.

Also checked: present, testable and shared calls, and the two verdict tables.

F831's two claims that files agree (T389's log, T690's files) are checked after the counts are committed, by reading those files. The pooled z of phase A also stands against the logged values in T719's plan.

## Phase B

After phase A is committed and pushed, read T719's code and the code it imports. List every step left open above in `unstated.csv` with its effect. Rerun with the reviewed code's conventions, keeping my own random draws and the tolerances above.

## Decision rule (from the issue)

Judged on phase B. **supported** if every exact value matches and every draw-based value is within tolerance. **refuted** if one fails, with the concrete case. **undecided** if a check cannot run.
