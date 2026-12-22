# T536 plan: T533's scribe on other plaintexts

Written before any scoring run. Issue #152.

## Hypothesis

T533's fit does not depend on the Latin Bible. The same scribe, with the same desk (chart, habit card,
quire tables, modifier, fusion), copying another text gives the same traits. Nothing is fitted.

## Rule (from the issue)

- **Favored:** every plaintext has median B misses <= 2 and median A misses <= 3 (of the 12 T448 traits).
- **Refuted:** any plaintext has median B misses >= 5.
- Otherwise undecided.
- Controls: reader >= 99% on every text; Latin Bible seed 600, A and B, reproduced byte for byte (lines
  and layout). A failed control stops the run as control-failed, before any scoring.

## Settings

As T533: r .05 edge-keeping quire revisions, card habit h .4, T509 B (q .70, s 2, f .06) and T489/T504 A
(q .50) bases. Seeds 620-624 per plaintext and section. Median over the five seeds.

## Plaintexts

Each is cut to its first 56,000 letters. Words are lowercased letter runs, as `vx.bible`. Letters then go
through the cipher's own `clean_line`, as the Latin Bible's do: diacritics dropped, ae/oe opened, w to uu,
j to i, k to c. The cipher alphabet is a-i, l-v, x, y, z. Anything still outside a-z (Greek) is dropped.

| Plaintext | Source | Notes |
|---|---|---|
| Italian | `vx.bible("Italian")` | |
| Pliny | `dl/pliny` TEI, from the start of `<body>` | `note`, `bibl`, `head` removed, `hi` tags removed in place. The start is the preface and book 1, which is mostly lists of contents. |
| Herbal/medical | `dl/dioscorides`, else `dl/regimen` | See below. |

Dioscorides is Greek (Wellmann's edition, Latin only in the apparatus), so the issue points to
`dl/regimen`, the Latin Regimen sanitatis Salernitanum. It has about 14,500 letters, under the 56,000
needed, and fewer than either section consumes. It is **untestable**. It is not padded or repeated.

With one registered plaintext unrun, "every plaintext" cannot be shown: the verdict can be refuted or
undecided, not favored.

**Exploratory, decides nothing:** `Pliny 20`, the same file from the start of book 20 (plant remedies),
as a medical Latin stand-in and as running prose beside book 1's lists.

## Reader

T504's reader with every quire's tables. Its letter model is taken from text in the plaintext's language:
the Latin Bible from word 20,000 on (unchanged) for both Plinys, and the Italian Bible from word 20,000 on
for Italian, by the same procedure. The model is the only thing that changes.

## Falsifier and alternative

B misses >= 5 on any text means the fit leaned on the Latin Bible. Both outcomes are open: T466's cipher
scored differently on Italian and Latin, and Pliny's contents lists repeat far more than Genesis.

## Abstaining

A plaintext too short, or a control failure, is reported and not scored.
