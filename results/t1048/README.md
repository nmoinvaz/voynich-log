# T1048 · Does an independent recount reproduce T793's drawing-gap agreement?

[Plan](plan.md) · [Checks](checks.csv) · [Sources](sources.md) · [Reading B counts](readingB/counts.csv) · [Reading A counts](readingA/counts.csv) · [Sensitivity](readingB/sensitivity.csv)

## Verdict: supported

Recomputed from T793's README and plan with my own code (standard library only, no import
of the reviewed scripts), every stated count reproduces exactly **once the parse steps the
plan leaves open are filled in with the reviewed code's conventions** (reading B).
Reading B has 0 failing checks. Read literally (reading A), the plan does not give 452
pairs, so the plan is under-specified even though the numbers are sound.

| Claim | Stated | Reading B | Reading A (plain) |
|---|---:|---:|---:|
| T721 pairs on ZL3b | 452 | 452 | 457 |
| ZL3b P lines with `<->` | 616 | 616 | 616 |
| IT2a marks a gap on those | 600 | 600 | 600 |
| ZL 1b, 1c same word | 449 | 449 | 454 |
| ZL 1r, 2b, 3a same word | 451 | 451 | 456 |
| IT2a same / moved / lost | 303 / 137 / 12 | 303 / 137 / 12 | 310 / 137 / 10 |
| IT2a different word or none | 149 (32.96%) | 149 (32.96%) | 147 (32.17%) |
| CD2a same / moved / lost / missing | 80 / 89 / 209 / 74 | 80 / 89 / 209 / 74 | 80 / 90 / 207 / 80 |
| CD2a changed | 298 (65.93%) | 298 (65.93%) | 297 (64.99%) |
| RF1b-e, RF1b-er same / moved / lost | 312 / 138 / 2 | 312 / 138 / 2 | 324 / 133 / 0 |
| FG2a, GC2a, VT0e | 452 missing | 452 missing | not comparable (lost) |

The three early-ZL moves land where T793 names them: f89r1.9 in all five editions and
f42v.2 in 1b and 1c ([cases](readingB/cases.csv)). Controls: 17 synthetic cases in B and 20 in A,
all pass ([B](readingB/controls.csv), [A](readingA/controls.csv)). The control run came first and
would have stopped scoring on a failure. Two runs were byte-identical (`diff -r`).

After the recount I compared my 452 pairs with T793's `units.csv` `double` rows. The sets are
identical (0 differences). That check is post-hoc and uses T793's output, not its code.

## Unstated steps

Each step below is a plan defect to report, not a failing check. "Effect" is what the plain
alternative does, from [sensitivity.csv](readingB/sensitivity.csv) (exploratory; all variants
reuse reading B except the one named).

| Step | Plan says | Reviewed convention (used) | Effect of the plain alternative |
|---|---|---|---|
| Paragraph limits for pairing | "one paragraph" (T721) | lower line not `<%>` or `@`; upper line not `<$>`. Locus letters `*` and `=` are ignored | Type letters give 452 pairs by coincidence (14 swapped); IT2a 146 not 149 |
| Adjacent line pairs | "adjacent" | next line in the list of lines that have a readable word, so margin label loci (`*L0`, `=L0`) and lines with no readable word are skipped | 15 of the 452 pairs have non-consecutive numbers (f11v.4>6, f49v.28>30 and nine more, f75v.1>3 and four more; [pairs.csv](readingB/pairs.csv)). Numeric adjacency gives 437 pairs, IT2a 144 |
| Readable word | "unreadable and numeric slots" count as slots | a gap is usable only after and before words that match `[a-z]+`. Words with `?`, `@NNN;`, apostrophes (`{c'y}`) or capitals are slots but not readable | Reading A takes any nonempty word as readable. Together with its paragraph and adjacency choices it gives 457 pairs; the single effect was not isolated |
| Gap before unreadable words | not stated | the gap attaches to the next readable word and the last mark in a run is its cut | not isolated |
| Language gate | not stated | pages need `$L=A` or `$L=B` in the ZL3b header | Dropping the gate gives 456 pairs, IT2a 149, CD2a 65.35% |
| How other editions are mapped | "Pair exact word offsets first" | the edition's cut is moved to the first reference readable slot at or after it, then compared with ZL3b's cut | Direct slot compare: IT2a 141 moved, 10 lost, 151 changed (33.41%); RF lost 0 |
| Source with no marks | "no comparison" | all 452 are missing | read plainly they are lost |
| `<~>` | "report both marks" | splits words in slot counts, deleted in the readable loader, never a first gap | no effect here: 6 pair lines have `<~>`, none before its first `<->`. A latent slot mismatch on other lines |
| Apostrophes, `[a:b]`, `{..}` | first alternative, retain braces | same; apostrophe words are not readable | see "Readable word" |
| Glyph units `cth ckh cph cfh ch sh` | glyph offsets | used only to class spacing-only moves; the first-gap counts do not use them | none on the numbers tested |
| Commas | divide words | same as periods | none |
| fRos | not stated | 11 `Pb` lines, none with a gap; page not in the readable loader | none |
| Locus suffix letters | "numeric P loci" | lettered loci are skipped | none |
| `#396` rule | cited | not reachable from this sprite. I used T721's plan and T793's plan only | not testable here |

## What the agreement does and does not show

* The counts follow from the stated rule plus the conventions above. Without those, the 452
  is not recoverable from the plan (457 under the plainest reading).
* 452 is not unique to the reviewed reading. The type-letter reading also gives 452, with 14
  pairs swapped. The exact 149 therefore depends on the pair set and the slot mapping.
  Across the five variants IT2a changes 144 to 151 pairs (32.3% to 33.4%). The "about a third" claim is robust.
* 15 of the 452 pairs bridge a margin label. T721's "consecutive lines" wording does not say so.
* Agreement here confirms the arithmetic, not that a drawing gap is the same physical gap
  across transliterations. Editions that share a layer stay one source.

## Reproduce

```sh
cd ~/w651 && ./scripts/t1048_run.sh results/t1048
```

Standard library only, no random draws. Scripts: [t1048_recount.py](../../scripts/t1048_recount.py),
[t1048_checks.py](../../scripts/t1048_checks.py), [t1048_run.sh](../../scripts/t1048_run.sh).
