## T602: fewer spellings, more joins (plan, fixed before generating)

Issue #218. Written and committed before any T602 text was generated.

This is not a blind design. Both levers were chosen after their own runs were seen (T565: fewer tables lower types but
halve edge coupling at k 4 and 3; T598: dropped spaces raise split share a little and types a lot). The scribes, the
plaintext and the target are reused. Only the combination and the verdict seeds are new.

### Hypothesis (the scribe's process)

The scribe has fewer tables on his desk, so he has fewer spellings to choose from and fewer one-off words from rare
spellings. He also leaves out a space more often. One-off words then come mostly from joining common words, so split
share at 4,000 words rises while word types stay near the manuscript's.

Alternative: the two levers trade types against split share without reaching both, or the lost tables cost coupling and
other traits.

### Can the evidence go both ways?

Yes for refuted against not refuted: earlier runs bound types near the target at some k and d but do not say whether split
share passes half the manuscript's there. Favored is unlikely, since T565 missed edge and R on every text at k 4, but it
is not excluded for this pair.

### How k is applied

T565's rule, its code unchanged: `ORDER[:k]` of alpha, beta1, beta2, beta3, gamma1, gamma2 stays on the desk; the 52
cards are re-dealt by base weight times rank^-2, at least one each; the chart is not rewritten, and where it names an
absent table the scribe draws a card; revisions and the ambiguity check cover the tables on the desk; the reader is told
which tables are in use.

- **A** (T535's scribe, chart r2, q .50, f .08, as T595's `desk_a`): `t565.setup()` then `t565.desk(k)` before each text.
  T565's setup already runs the T531 setup, so the second call from `desk_a` is replaced by a no-op. k in {6, 5, 4}.
- **B** (T581's scribe, x .5, p_h .025, q .70, as T595's `desk_b`): it already takes k 4 through `t565.desk`, from the
  module value `t579_tables_lift_cap.TABLES`; T602 sets that value to k. k in {4, 3}.

### The d habit

T598's `drop`, imported unchanged: after each written word, with chance d, the next word of the same line follows with no
space, from `random.Random(f"drop 598 {section} {seed}")`. The reader splits at the true boundaries.

### Grid, seeds, cell rule

- A: k {6, 5, 4} x d {.04, .08, .16}. B: k {4, 3} x d {.04, .08, .16}. d 0 on the same texts is a reference and is never
  chosen.
- Fit seeds 480-482. Verdict seeds 1000-1004, at the chosen cell of each section. Nothing is refitted.
- A cell's value is the median over its three fit seeds. Split share at 4,000 words is T592's (median of 20 random page
  draws, `Random(592)`). Voynich values: T592's split share, and the types and singletons of T595.
- **Eligible**: all three seeds write a text and median types per 10k are within 10% of the section's Voynich value.
- **Chosen**: per section, the eligible cell with the smallest |split - Voynich| / Voynich at 4,000 words. Ties: smaller
  d, then larger k.
- **No eligible cell** in a section: the decodable cell with the smallest types error (then split error, smaller d,
  larger k) is run on the verdict seeds for the report only. That section cannot support favored.

### Controls, run first

1. A at k 6, d 0, seed 980, through the T602 code, reproduces `results/t595/A_seed980` (lines and layout) byte for byte.
2. B at k 4, d 0, seed 980, likewise reproduces `results/t595/B_seed980`.
3. The reader recovers at least 98.5% of the letters of both control texts and of every later text, and on B no spelling
   is shared between letters, no entry edge changes and no word passes its limit (A: the first two).

Any failure: control-failed. It is reported and nothing is compared with the Voynich.

### Decision rule (issue #218)

- **favored**: at the chosen cells, on the verdict seeds, in both sections: median split share at 4,000 words within 25%;
  edge and R (T448 traits, their bands) in band on at least 4 of 5 seeds; median types per 10k and median singletons
  within 10%; median traits missed of the 12, B at most 1, A at most 2.
- **refuted**: no cell of either section (fit medians) has both types within 10% and split share at 4,000 words above half
  the Voynich's. "Either" is read as: not one such cell in A and not one in B. A result where only one section has such a
  cell is not refuted, and is stated.
- **undecided** otherwise. If both readings held, refuted.

### Reported, deciding nothing

Per cell (fit seeds) and for the chosen cells (verdict seeds), medians: split share at 1,000, 4,000, 8,000 words and
whole; `gates.py` edge excess; T448 edge MI and R with in-band counts; types per 10k; singletons; length CV; h2;
near-repeat excess; the 12 traits with per-seed miss lists in the JSON; reader accuracy.

### Abstaining

Seeds are not replaced or added. A fit seed with no unambiguous spelling makes its cell ineligible (T565). A verdict seed
that writes no text: control-failed. The grid is not extended. Anything chosen after seeing results is labeled
exploratory.
