# T666 plan: can a scribe who glances at the opener above also make the opening tie?

Issue #275. Written and committed before any T666 text was generated. Generated text only. The manuscript enters as
numbers T649 already reports (`results/t649/t649.json`, `results/t606/t606.json`, `results/t632/t632.md`,
`results/t595/runs_*.json`); nothing here recomputes a Voynich statistic.

## Hypothesis

T649's scribe (arm c, both freedoms) reaches the six later-line shares by choosing openers, but his openers carry no
tie to the opener of the line above (MI z -0.2 A, 0.3 B; q above ch 8 vs 8.0). If he also lets the opener above steer
his choice toward T658's seven directed pairs, his tables may allow the tie, the shares and the fitted traits together.
Or the tie may cost what the shares did not.

## The habit

The same man as T649: Latin into cipher, his tables beside the page, a feeling for how a line should begin. Now, as he
dips the pen for a new line, his eye falls on the first glyph of the line just above. Some glyphs below some others
look right to him. He leans toward spellings whose first glyph makes one of these pairs:

| Opener above | Openers he leans toward below |
|---|---|
| y | o, d |
| o | q |
| d | q |
| s | q |
| q | ch, sh |

These are T658's seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh). Glyphs are T649's symbols; `ch` and `sh` are
single symbols, and `cth`, `ckh`, `cph`, `cfh` are not `ch`. He never adds, drops or changes a word.

## How the glance enters T649's chooser

Arm c of T649 unchanged (seeds, tables, tally, targets, breaks), plus at each later line start:

1. **What he sees.** The opener above is the first glyph of the line just closed, as written. Paragraph first lines
   are written as T595 writes them and have no glance; they still serve as the line above for the second line.
2. **His first thought.** He draws his default spelling as T649 does. If the opener above is not one of y, o, d, s, q,
   or no spelling his tables offer for this word (T549 `options`, as T649 lists them) begins with a glyph he leans
   toward, nothing changes.
3. **The glance.** Otherwise the first thought stands if it begins with a glyph he leans toward. If not, he keeps it
   with probability 1/(1+w). If he sets it aside, he draws again from his options by card weight. He keeps a draw that
   begins as he leans at once and any other with probability 1/(1+w), until one is kept. A thought set aside leaves
   his cards as they were (the scribe's state is saved and restored as T649's break step does). The kept spelling is
   then written through the scribe's usual last-glyph change, exactly as a T649 respelling is.

   Net effect: relative to his card weights, every option whose opener makes a pair with the opener above gets weight
   1+w and every other option weight 1. This is exact for the redraws; the first draw comes from his deck as in T649.
4. **The tally.** T649's chooser then runs on the kept spelling as it runs on a default. If its kind (y, t, ch, other)
   is among the closest to the targets he writes it. Otherwise he draws among the spellings of the closest kind by
   card weight, and here too each spelling that makes a pair with the opener above has its card weight times 1+w.
5. **The break.** T649's break step (arm c) is unchanged. The glance does not move a line break.
6. **w = 0** runs T649's code path untouched, with no added draw. The glance uses its own stream,
   `Random("glance <seed>")`.

The code imports T649's `Hand` and overrides `start`, `close` and `open`; `open` ends in T649's own `open`.

## Weights, seeds, sections

| | |
|---|---|
| w | 0 (control), 0.5, 1, 2 |
| Seeds | 980-984 |
| Sections | A and B, T595's settings, T649's targets (T632, later lines) |

Fixed before any text. Seeds are not replaced or added.

## Measures (as T649 computes them)

Per text:

- the three later-line shares, y, t, ch (T649 `counts` on `later`), six over both sections;
- the opening tie, T549's MI z (`openings`, T649's `beside`), and same-opening O/E;
- q above ch, observed over T643's exact expectation (T649's `beside`);
- the 12 T448 traits and their bands (T649's run record, `misses` against T595's Voynich values).

Voynich values used, all as T649 reports them:

| Section | MI z | 0.8 of it | q above ch | Expected | Ratio | Ratio band (20%) |
|---|---:|---:|---:|---:|---:|---|
| A | 15.29 | 12.23 | 32 | 19.01 | 1.683 | 1.347-2.020 |
| B | 11.63 | 9.30 | 31 | 18.09 | 1.713 | 1.371-2.056 |

## Rule (issue #275)

For a weight w > 0 and a section, a seed **passes** when on that seed all three later-line shares lie within 20%
(relative) of T649's targets, MI z is at least 0.8 of the Voynich's, and q above ch over its expectation lies within
20% of the Voynich's ratio.

- **Can**: some w has at least 4 of 5 passing seeds in A and at least 4 of 5 in B, with the fitted traits held as
  T649 counts them in both sections.
- **Cannot**: for every w the median MI z over the five seeds is at most 5 in A and at most 5 in B.
- **Partial** otherwise.

"Held as T649 counts them": a trait is held when it is in its T448 band on at least 3 of 5 seeds, and every trait
T595's own texts hold (T649 `held_by_t595`, 10 in A and 10 in B) must be held. This is T649's rule as written. T649's
own arm c did not meet it in A (edge MI 2/5, R 1/5), so "can" in A needs the glance to restore those two traits. That
is a known hurdle, stated here before any text. Beside, deciding nothing, the report also gives the reading "no trait
lost that T649's arm c held".

## Controls, run first

1. **w = 0 is T649's arm c.** All ten w = 0 texts (lines and layout) equal T649's arm c files byte for byte
   (`git show agent/t649-opener-choice:results/t649/c/<file>`), and their run records give T649's shares and
   misses.
2. **Reading back.** Every text of every weight passes T649's `reads_back`: T595's `sound` (at least 98.5% of
   letters, no shared spelling, no changed entry edge, no word over its limit) and no opener misread. T649's tally
   agrees with the text, every later line start is seen, and the shares recount from the saved files.
3. **The glance sees what is written.** In every text the opener above recorded at each later line start equals the
   first glyph of the line above in the saved text, and every kept first thought is reproduced after the restore.
4. **Made-up tables.** For every word add made-up spellings: its default with the first glyph replaced by each of o,
   d, q, ch, sh (as T649's plant does for y, t, ch), each carrying the mean card weight of the word's real options.
   The seven pairs are then always available. Seed 980, A and B, w 0 and w 2. Pass if the count of the seven pairs
   over adjacent lines within paragraphs (lower line a later line) is higher at w 2 than at w 0 in each section.
   These texts are not readable and are used for nothing else.

A failed control 1, 3 or 4 stops the run before any w > 0 is scored: the verdict is control-failed. A text that fails
control 2 makes its weight control-failed, and that weight cannot give "can".

## Reported beside, deciding nothing

- Per weight and section, medians: the six shares, MI z, same-opening O/E, q above ch and its expectation, ch above q.
- The seven pairs: observed count and O/E against T658's exact means (`t658_screen.means`, first, second and last
  lines fixed, middle lines exchangeable), per pair and summed.
- How often the glance acts: thoughts set aside, tally respellings, lines whose opener makes a pair with the line
  above.
- Fitted traits, seeds of 5 in band, all 12.
- A graph of MI z against w for A and B, seeds as dots, medians joined, the Voynich values and the 0.8 and 5 lines
  marked.

## Can the evidence go both ways?

Yes for "cannot" against "partial": the glance acts at most at the later line starts where his tables offer a pair,
and his tally overrides it where the kind is wrong, so MI z may stay low; or it may rise past 5. "Can" is harder: it
needs the ratio of a small count (q above ch expected about 6-8 in T649's c texts) within 20% on 4 of 5 seeds, and A's
two junction traits back in band. A "can" would show only that his tables allow it, not that anyone wrote this way:
the pairs are handed to him from the manuscript, as T649's targets were. The pairs are T658's pooled A+B list, so a
section-specific fit is not claimed.

## Abstaining

A text that runs out of plaintext makes its weight control-failed. No w, seed or rule is changed after text exists.
Anything chosen after seeing results is labeled exploratory.
