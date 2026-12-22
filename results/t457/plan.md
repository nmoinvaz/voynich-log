# T457 plan: can page-local copying produce the published topic clusters?

Written before any generated text was made or scored. The one thing computed first is the ARI of the
authors' released labels (below), plus reachability figures that use labels only and no text.

## Hypothesis

The NMF topics of Sterneck, Polish and Bowern (arXiv 2107.02858) line up with hand and section
(ARI .63). That may come from a scribe copying and altering words he has just written on the page in
front of him, with no meaning behind the words.

## Where the .63 comes from

The paper gives no ARI. It judges the match from MCA plots. The .63 is the ARI between two columns of
the authors' released table `nmf-notebooks/nmf_out/nmf_6_map.csv`: `topic_nmf` against `hand` x
`topic` (.6276 on 225 pages, .6289 without f57v). That table is the target here. An older table in the
same repository, `out/nmf_6_map.csv`, gives .4523 with an earlier hand map and earlier topics.

## Pipeline (reimplemented, no downloaded Python run)

1. Takahashi's lines (`;H>`) of `data/text16e6.evt`; one document per page, 225 pages.
2. Comments dropped, words split at `.`. The published code joins a page's lines with no space, so
   the last word of a line fuses with the first word of the next. That is kept, for every text.
3. TF-IDF with `max_df=.95, min_df=2` and the default token pattern (one-letter words are dropped).
4. NMF, 6 topics, `alpha=.1, l1_ratio=.5, init=nndsvd, random_state=1`, scikit-learn < 1.2.
5. Page weights standardized per topic; a page's topic is its largest weight.
6. Score: ARI of topic against hand x section. Hand, section and quire come from the released table
   (Davis's hands).

## The scribe

He writes a page by looking back at words higher up on it, altering a glyph or two, and writing them
down (Timm and Schinner's program, page source, default settings). When he turns to a new page he
starts from the last line he wrote.

A **batch** is the pages one hand wrote in one quire (28 batches). When a quire is full it leaves the
desk. He takes a blank one and has only his own last written sheet to start from. So each batch
restarts the program with an empty word stock, and its starting line is the last line of six or more
words that the same hand wrote. A hand's first batch starts from one common model line, the program's
default, so hands differ only by what copying does to that line. The starting line is not scored.

One manuscript page is one program page: the program writes enough lines for the page's word count,
and extra words are cut. Words are then poured into that page's own lines, so page lengths and line
joins equal the manuscript's.

### Why not restart every batch from the common line

Then the batches of one hand share nothing, and .6 is out of reach whatever copying does. Labels only:
giving each of the 28 batches one of 6 topics at random yields a median ARI of .17 and never .6 in
5,000 draws. One topic per hand gives .75. With his own last line as the start, both outcomes of the
rule are possible. The common-line restart is still run, as arm Q.

## Arms, 20 seeds each

| Arm | Batches | Start of a batch | Question |
|---|---|---|---|
| **D (rule)** | hand x quire | the hand's own last line | the hypothesis |
| DX | same sizes and the same five writers, order shuffled, laid as unbroken runs | the writer's own last line | does cutting at the true hand boundaries drive the score? |
| C | none, one run through the book | - | copying alone |
| Q | hand x quire | common line | restarts with no memory |
| L | one per hand x section, cut at the labels themselves | common line | the trap at its worst |
| N | as D, but source words drawn from the whole batch, not the page | the hand's own last line | does page-locality matter? |
| V | hand x quire | the first Voynich line of that batch with 8 or more plain words | most favorable start; borrows from the manuscript |
| U | as D, the program's own 29-line pages, poured | the hand's own last line | does fitting the page length matter? |

Seeds: 0 to 19 per arm. Each batch's Java seed is a hash of arm, seed and batch number.

## Rule (from issue #73, on arm D)

- Median ARI over 20 seeds >= .6: the meaning-free explanation is favored.
- Median < .4: the topic test is informative; copying does not explain the clusters.
- .4 to .6: undecided.

The full spread and the share of seeds past each bar are reported. The other arms are outside the rule.
If they land in another band than D, the verdict is reported as depending on the batch design.

## Quire-block permutation null

The page topics stay in place. The sequence of hand x section labels is cut at quire boundaries (18
blocks), the blocks are put in random order and laid over the pages again. This keeps runs of labels
inside a quire. 10,000 orders for the Voynich, 2,000 for each generated text. p = (1 + orders with ARI
at least the observed) / (1 + orders). Reported for the Voynich and for every arm.

## Controls, in order

| Control | Pass | If it fails |
|---|---|---|
| C1 reproduction: our pipeline on the Voynich | ARI within .02 of .628, and ARI of our topics against the released topics >= .95 | stop; report the step that differs |
| C2 generator: built from source, seed 19, 1,200 lines | equals the shipped text exactly, also with our page-length patch inactive and when run after another job | stop |
| C3 no structure: Voynich words shuffled over all pages, 20 shuffles | median ARI < .2 | stop; page length alone drives topics |
| C4 real topics: a different Latin Bible book for each hand x section, running text, 20 random assignments | median ARI >= .6 | verdict cannot be "informative" |
| C5 reach: a different Latin book for each hand, words shuffled within the book, 20 assignments | median ARI >= .6 | verdict cannot be "informative" |

Books need enough words for the largest group they may receive, so assignments are drawn among books
long enough for each group.

## Descriptive, outside the rule

- ARI against hand, section, Currier language and quire for each text.
- The Voynich and D with the line-join flaw fixed.

## Saved texts

`.lines.jsonl` files are kept for D seeds 0 to 2 and for seed 0 of each other arm. All 160 texts are
about 150 MB, so the rest are recorded by SHA-256 and rebuilt from their seeds.
