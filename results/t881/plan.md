# T881 plan

Committed before the fixture, the gate and the score. The rule is the filed one (issue #484), with
Random(f'881:{label}'). No statistic has been computed on the manuscript's word order: the pilot
shuffled it before every run.

## Inputs

ZL3b-n.txt and IT2a-n.txt from dl/ivtff/, dl/bible/Latin.xml and results/naibbe/sr_0.004.txt. Each
JSON file records their sha256.

- Parse: scripts/t806_tie.py. `<->` and `<~>` are word spaces.
- Pages: `$L=A` or `$L=B`. Lines: P loci, one line each.
- Words: each line's first and last word is dropped. A word with `?` stays in its slot and pairs
  with nothing.
- Touching: neighboring slots in one line, both readable.

## Statistic

- J[language, last glyph, first glyph] = (observed + .5) / (expected + .5) over touching slots. The
  exchange below leaves it unchanged.
- For each pair of different words touching n >= 2 times in one language, k times with one first:
  p = J(its last, other's first) / (that + J(other's last, its first)).
- T = sum[(k - np)^2 - np(1 - p)]. S = T / sum[n(n - 1)/4].

The filed rule does not say which of T and S the p-value reads. It reads T, as the pilot did.

## Null and placebo

- Null: words exchanged among slots on one page with the same first and last glyph. 999 draws.
  p = (1 + draws with T at or above the real T) / 1000, one-sided.
- Placebo: each touching slot pair, with the right word taken from the same column of the line half a
  page away (line j + lines // 2, wrapping). Its J comes from its own pairs. Same null.

## Controls

Fixture, per transcription layout: Latin and the Naibbe ciphertext poured into the pages. Each must
give adjacent p <= .01 and placebo p > .01. All four have to pass. Also checked: drawing gaps split
words, the exchange keeps every slot's page and edge glyphs, and J does not move under it.

Gate, per transcription, on the manuscript with its word order shuffled:

| Arm | Sets | Word order | Passes if p <= .01 in |
|---|---:|---|---|
| shuffled | 40 | exchanged within cells | at most 2 |
| planted 75/25 | 20 | each word drawn from its cell, its pair's order weighted 3 to 1 | at least 18 |
| planted 70/30 | 20 | the same, weighted 1.4 to .6 | side number, not gated |

A failed fixture or gate arm makes the call control-failed, and nothing is scored.

## Calls

| Call | Condition |
|---|---|
| supported | adjacent p <= .01 and placebo p > .01, in both |
| explained-by-control | adjacent p <= .01 in both, placebo p <= .01 in either |
| refuted | adjacent p > .05 and S minus its null mean < .04, in both |
| undecided | anything else |
| control-failed | a control fails |

## Side numbers, no verdict

- Currier A and B apart.
- Pairs one glyph edit apart against the rest.
- The null with cells matched on two glyphs at each end. J stays on one.
- Caruana, Layfield and Abela's skewed pairs, |k - (n - k)| > 5, against the same null. Theirs use a
  three-word window, sections and a stop-word cut; this count uses the touching pairs above.

## Reruns

`scripts/t881_run.sh fixture|gate|score`, with and without `-I`, byte-identical.
