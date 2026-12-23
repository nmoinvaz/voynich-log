# T1329 · Does an independent recount reproduce T661's three-line opening runs?

**Verdict: supported.** Under the loader conventions T661's code uses, an
independent recount reproduces every deciding value in ZL3b and IT2a: all
counts exactly, the exact null mean and exact p to the last printed digit,
and the draw-based shuffle p within its tolerance. The call stays "pairs
only" (exact and shuffle p far above .05). GC2a was not recounted.

A reader working from T661's report alone does **not** get these counts.
My blind pass, from the report and plan, missed all of 712/147/45 (see
below). That is a plan defect (the report leaves the loader unstated), not
a failing check.

## Deciding rows (plan.md; tolerances fixed before any count)

| Quantity | ZL3b T661 | ZL3b recount | IT2a T661 | IT2a recount | Match |
|---|---:|---:|---:|---:|---|
| Paragraphs | 712 | 712 | 746 | 746 | exact |
| Order can change | 147 | 147 | 143 | 143 | exact |
| Triple count can change | 45 | 45 | 43 | 43 | exact |
| Observed triples | 101 | 101 | 100 | 100 | exact |
| Exact null mean | 101.7772 | 101.7772 | 99.6131 | 99.6131 | within .00005 |
| Exact upper p | .641259 | .641259 | .513329 | .513329 | identical |
| Shuffle p (10,000 draws) | .633837 | .644736 | .517248 | .512549 | within .0271 and .0283 (diff .0109, .0047) |

Call: ZL3b exact p .641 and shuffle p .645 are above .05, and neither is
below .01, so "pairs only" follows. All 17 deciding rows in `checks.csv`
match (14 values, 3 call conditions); 0 deciding failures, 0 other failures
among 39 rows. The call rests on the exact distribution, not on draws.

Non-deciding, also matching: four-line count 8 and 8; four-line shuffle mean
7.0156 against 6.9950 and 6.3966 against 6.3857; four-line shuffle p .3445
and .1739 against .3430 and .1684; planted target 128 and 126; planted
excess 7.419 and 7.648 null SDs.

Plan erratum: plan.md says "16 values". The table has 14 values plus 3 call
conditions = 17 rows flagged deciding in `checks.csv`. No row was added or
dropped after counting.

## Read after the counts were written (exploratory)

`tables.md` and the loader code were opened only after `blind_frozen/` and
its hashes were written.

| Item | T661 | Recount |
|---|---:|---:|
| Exact SD, ZL3b | 3.5346 | 3.5346 |
| Exact SD, IT2a | 3.4501 | 3.4501 |
| Ceiling on planted triples, ZL3b | 131 | 131 |
| Ceiling on planted triples, IT2a | 127 | 127 |
| Shuffle mean of triples, ZL3b | 101.7624 | 101.7897 (z .35 against exact) |
| Shuffle mean of triples, IT2a | 99.6787 | 99.6096 (z -.10 against exact) |

## Method

Own code, standard library only (`scripts/t1329_recount.py`; no reviewed
script imported or run, files read only after the blind pass). Per
paragraph, the exact distribution of triples over all legal class strings
(first two lines, last line and the whole pair table kept) by dynamic
programming over (remaining pair multiset, current class, listed-edge flag).
Exact mean, SD and p come from convolving the paragraphs. Draws use the
successor-list walk with rejection described in T661's plan (10,000,
Random(1329)).

Controls, run first, all passed in both readings (`reviewed/counts.md`):
DP equals brute-force permutations on 400 invented paragraphs; walk-sampler
frequencies within 2.57 SD of exact (limit 5) on 25; walk mean within 4 SE of
the exact mean; 0/20 pairs-only draws below p .01 (limit 1); planted +26 run
total drawn exactly by count, found 20/20 with every string valid.

## Blind pass against the reviewed pass

| Quantity | Blind ZL3b | Reviewed ZL3b | Blind IT2a | Reviewed IT2a |
|---|---:|---:|---:|---:|
| Paragraphs | 713 | 712 | 744 | 746 |
| Order can change | 146 | 147 | 144 | 143 |
| Triple count can change | 47 | 45 | 46 | 43 |
| Observed triples | 101 | 101 | 101 | 100 |
| Exact mean | 102.9744 | 101.7772 | 100.8533 | 99.6131 |
| Exact p | .752923 | .641259 | .539626 | .513329 |

The blind pass fixed my own reading in plan.md (paragraph = `<%>` to `<$>`,
unreadable first words kept as the class "other"). It fails the exact
counts but gives the same call. The frozen outputs are in `blind_frozen/`
(hashes in `blind_manifest.txt`); the final script reproduces them byte
for byte in `blind/`.

## Unstated steps

Convention is T661's code (T661 loader, T644, T643, T636, T586, T325,
`nulls_hapax_confirm.lines_from`). "Effect" is the change in the exact
counts when only that step is changed from the reviewed loader
(`sensitivity.md`, exploratory).

| # | Step | Report says | Reviewed code | Effect if changed (ZL3b / IT2a) |
|---|---|---|---|---|
| 1 | Pages | "A and B pooled" | page header `$L=A` or `$L=B`; other pages dropped | not varied |
| 2 | Lines | "T643's paragraphs" | locus type P only, any marker `[@+*=~&]?P\w?` | not varied |
| 3 | Paragraph boundary | not stated | starts at `<%>`, locus `@`, or a new page; never ends at `<$>` | closing at `<$>` too: no change |
| 4 | Words kept | not stated | only words matching `[a-z]+`; a line with none is dropped from its paragraph | keeping them as "other" (my blind pass): 713/146/47 and 744/144/46, IT2a triples 101, mean 102.97 / 100.85 |
| 5 | Apostrophe words (`c'y`) | not stated | dropped with step 4 | apostrophe removed instead: ZL triples 100, 46 vary, mean 101.7369 |
| 6 | `{..}` markup | not stated | braces removed, contents kept | contents dropped: ZL triples 100, mean 100.8813 |
| 7 | `[a:b]` | not stated | first alternative | not varied |
| 8 | Commas | not stated | word break | deleted: ZL triples 100, mean 100.7772 |
| 9 | Drawing gap `<->` | not stated | word break; `<~>` and other tags deleted | deleted: ZL triples 100, mean 100.7772 |
| 10 | Glyph units | "ckh, cth, cph, cfh in their gallows classes" | `cth ckh cph cfh ch sh` then single letters | not folded into t k p f: 46/44 vary, means 102.0272 / 99.8631 |
| 11 | Twelfth class | "twelve classes" | q ch sh o d y s t k p f, and every other glyph as one class | not varied |
| 12 | fRos pages (f85r2, f86v3 to v6) | not stated | included (language B, P loci) | dropped: 692/139/43, triples 98, mean 99.0272; IT2a 722/136/41, triples 97, mean 96.8631 |
| 13 | One-line paragraphs | not stated | kept | dropped: 711 and 717 paragraphs; exact quantities unchanged |
| 14 | "Order can change" | not stated | more than one legal class string (lines in a class interchangeable) | matches |
| 15 | Triple count | "three-line run" | windows of three consecutive lines with both edges on the list, overlaps counted | matches |
| 16 | Data file | not stated | `voynich_20261028/data/ZL3b-n.txt`, `IT2a-n.txt` | byte-identical to `dl/ivtff` (cmp) |

Steps 4, 5, 6, 8, 9, 10 and 12 each move at least one deciding value, and
step 13 moves the paragraph count, so the match is specific to the reviewed
loader. For the ledger: the numbers are reproducible, but only with the
loader's conventions. The report names none of these steps.

## Disclosures

- A `grep F757 findings.csv` run before plan.md also printed F905, F921,
  F1199 and F1388 (reviews of T661's gates; F1388 mentions fRos, 3,939
  eligible openings and a GC2a alignment point). I did not use them to pick a
  convention. My blind pass did not drop non-`[a-z]` words, so it did not
  follow them either.
- plan.md was written before any count but not committed (the sprite brief
  forbids commits). Its sha256 and the blind outputs' are in
  `blind_manifest.txt`; its mtime (08:48 UTC) precedes the blind run (08:53).
- The reviewed pass ran in the same script after I read the reviewed loader.
  The conventions in the table were adopted from it, as the rule directs.
- Runner: a Fly sprite (Python 3.13), not surface-laptop-4 with 3.10. Two
  full runs went in parallel only for the byte-identity check (`diff -r`
  identical over all files). One run takes about 3.5 minutes.
- I deleted my own scratch directory once with `rm -rf` (not my deliverables)
  before noticing the rule; later cleanups used `mv`.
- Not rerun on Python 3.10. Exact values do not depend on the version; draws
  use `random.Random.shuffle` and `randrange`, whose streams may differ.

## Files

- `plan.md`, `blind_manifest.txt`, `blind_frozen/`, `blind/`
- `reviewed/counts.md`, `reviewed/values.json`, `reviewed/paragraphs.csv`
- `sensitivity.md`, `checks.csv`, `check.log`, `reviewed.log`, `blind.log`
- `scripts/t1329_recount.py`, `t1329_sensitivity.py`, `t1329_check.py`, `t1329_run.sh`

Rerun: `scripts/t1329_run.sh results/t1329` from the repo root.
