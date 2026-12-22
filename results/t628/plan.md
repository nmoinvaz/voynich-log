## T628: are the parts of the manuscript's split one-offs common only nearby? (plan, fixed before any scoring)

### Hypothesis

A scribe who fills each page with that page's own words makes a sample of whole pages hold words that are common
in the sample but rare across the section. A one-off word built from two such words would split only in the sample.
T615 tried to see this through split share and failed its planted control, since a page-local plant moves the
one-offs and the splits together. This test looks at the parts directly.

Strongest alternative: the manuscript's excess of split one-offs at 4,000 words (F664) is built from parts that are
common everywhere in the section (a different frequency tail or join structure). Then its split one-offs use local
parts about as often as the model's.

### Definition

- Draws: T592's (p), 200 draws at 4,000 words. `Random(628)` shuffles the page indices; a draw takes pages until
  its word count reaches 4,000 or more (T592's `curve` cut). `S.point` of the sample must equal `S.curve`'s 4,000
  point (checked).
- Split one-off: a word seen once in the sample that cuts into two words each seen >= 5 times in the sample
  (`t252_joins.joins`; the count is checked against `S.point` `splits`).
- Local part: a part with sample count >= 5 and expected count < 5, where expected = section count of that word
  (whole text of that section) x sample words / section words.
- A split one-off has a local part if at least one of its valid cuts has a local part on either side.
- Statistic per draw: split one-offs with a local part / split one-offs. Draws with no split one-offs are left out
  and counted. The statistic is the median over draws, with lowest and highest draw. Counts (split one-offs, those
  with a local part) are medians over draws as well.

### Texts

Voynich A and B (`V.U.V`, as T592/T615 load them); T595 A and B seed 980 rebuilt with `t588_section_habits.rebuild`
(the model). Controls use T615's `planted` and `flat_shuffle` on the model's pages, imported unchanged. Texts of one
section share the page orders.

### Controls (run first, output kept; a failure stops the task and the Voynich is not scored)

1. Counts reproduce: the number of split one-offs here equals `S.point`'s `splits` in every draw of every text.
2. Planted page-local text (T615 `planted`): share >= 1.5 x the model's share, in both sections.
3. Words shuffled across the section (T615 `flat_shuffle`): share within 10% of the model's, in both sections.

### Rule (medians at 4,000 words; V = Voynich share, M = model share, same section)

- **Favored** (local vocabulary): V >= 2 x M and V >= .20 in both sections.
- **Refuted**: |V - M| <= .25 x M in both sections.
- **Undecided** otherwise.
- Also reported: the Voynich's excess split one-offs (median V splits - median M splits), the Voynich's median count
  of split one-offs with a local part minus the model's, and their ratio.

### Abstaining

If a control fails the verdict is control-failed and the Voynich is not scored. Anything added after seeing
results (other cuts, other thresholds, T615's `strong` plant) is labeled exploratory and decides nothing.
