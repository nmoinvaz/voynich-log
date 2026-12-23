## T1590: recount of T628 (plan, fixed before any count)

Issue #1193. Target: `results/t628/controls.md`, `results/t628/controls.json` and F704. Read so far: `results/t628/`,
the T628 row, F704, the T252, T592 and T615 reports, and the model and draw code (`t615_local_vocab.py`,
`t592_split_size.py`, `t595_two_scribes.py`, `t588_section_habits.py`). `t628_*` and `t252_joins.py` are closed until
the counts are pushed. No count has been made.

### What is counted

For the T595 seed 980 texts of sections A and B, three texts each (model, planted, words shuffled), 200 draws:

- split one-offs, split one-offs with a local part, share, one-off types, words in the sample, per draw;
- per text: the median of each over the draws, the lowest and highest share, empty draws, the section's word count;
- planted share / model share, and shuffled share / model share - 1, per section;
- the three gates and the call.

The Voynich is not scored unless all three gates pass.

### Parse steps (`scripts/t1590_count.py`, standard library, no project imports)

1. Model: `results/t595/{A,B}_seed980.lines.jsonl` holds one word list per line. `.layout.json` gives the pages,
   paragraphs and words per line. A word is a tuple of glyphs; a glyph that is a JSON list becomes a tuple. A page is
   its words in running order. All lines must be used.
2. Planted: each page's words drawn with replacement from that page, `Random("615 planted <L>")`, pages in order.
3. Shuffled: the section's words shuffled by `Random("615 flat <L>")` and dealt back into the pages' word counts.
4. Draws: per text a fresh `Random(628)`. For each of 200 draws, a fresh list of page indices is shuffled, and pages
   are taken until the words reach 4,000 or more. Texts of one section then share the page orders.
5. One-off: a word seen once in the sample. Split (T252 report): it cuts between two glyphs into two words, both
   non-empty, each seen 5 or more times in the sample.
6. Local part: sample count >= 5 and section count x sample words / section words < 5. Section count and section words
   come from the text being drawn (the planted text for planted draws). A split one-off counts if any valid cut has a
   local part on either side.
7. Share: split one-offs with a local part / split one-offs. Draws with no split one-offs are left out of the share
   and counted. Medians of counts and words use all draws.
8. `share_both` (in the json, not defined in T628's plan): guessed as split one-offs with a cut whose two sides are both
   local, over split one-offs, median over draws.

Steps 4, 6 and 8 are choices the T628 plan leaves open or half open. After the counts are pushed, T628's code is read
and each difference goes to `unstated.csv`. Rows are then judged under the reviewed convention, with both readings
reported.

### Checks on the model (`scripts/t1590_t615.py`)

Before the push: run `t615_local_vocab.py` unedited, with `t252_joins` replaced in `sys.modules` by the recount's own
rule so the closed file is never imported. Its model pages, `planted` and `flat_shuffle` must equal the recount's.
The T592 `curve` cut of each draw must hold the recount's words.

After the push: run it again with the real `t252_joins`. In every draw of every text, `S.point(sample)["splits"]` must
equal the recount's split count, and `S.curve(...)["4000"]` must equal `S.point(sample)`.

### Tolerances

- Exact: section word counts, empty draws, draw count 200, the 1.5x and 10% bars, gate outcomes, the call.
- Draw-based (every share, median count, range end, ratio and relative change): |recount - T628| <=
  4 x sqrt(SE_target^2 + SE_own^2) + half the last printed digit.
  - SE: standard deviation of the statistic over 2,000 bootstrap resamples of the recount's draws, `Random(1590)`,
    resample size = the target's draw count for SE_target (200 until the code shows otherwise) and 200 for SE_own.
    Ratios resample the draw index once for both texts, as they share page orders.
  - Where a share is 0 or 1 in either run (range ends can be 0): each SE from the pooled value,
    sqrt(pbar(1-pbar)/n), pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2), n the split one-offs of that
    draw.
  - Printed digit: the values in `controls.json` are compared at full precision; rounded values (md, F704) add half
    their last digit.
- Words in F704:
  - "about 70-90 split one-offs": the four unplanted median counts for model and shuffled, rounded to the nearest 10,
    lie in 70 to 90.
  - "the plant halves the split one-offs": planted median / model median is in 0.4 to 0.6, both sections.
  - "split one-off counts equal T592's point in every draw": zero mismatches in the post-push check.
  - "rerun here: controls.json identical": T628's script, run after the push, gives a byte-identical file.
  - "closes the local-vocabulary line" is a judgment, not judged.

### Deciding rows and decision

Deciding: every number in F704, every number in the table and gate lines of `controls.md`, the three gate outcomes and
the call (control-failed, Voynich not scored). Reported only: `share_both`, per-draw ranges of counts, any other json
field not printed in the md, and `explore.md` (exploratory in T628, not in F704, not recomputed).

**supported** if every deciding row passes and the gates and call follow; **refuted** if one fails, with the concrete
case; **undecided** if a check cannot run.

Gates, as T628 states them: (1) split counts equal `S.point` in every draw; (2) planted share >= 1.5 x model in both
sections; (3) |shuffled / model - 1| <= .10 in both.

### Running

`python3.14 -I -B` (the issue names Python 3.10 on surface-laptop-4; the coordinator assigned the Mac mini), one
process at `nice -n 10`. Two full runs, compared with `cmp`. `-I` leaves hash seeds random per run, so `cmp` also
covers set and dict order.
