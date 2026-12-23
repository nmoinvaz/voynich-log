# T1446 plan: recount of T094

Written before any count. Sources read: issue #1049, the T094 section of
`results/t093_094_145_146_148.md`, T094's task row, F154, the T1402 README on
its branch, and the raw data files (head of each, plus Dioscorides tag counts).

## What is counted

A page is a folio side (Voynich) or a chapter (Dioscorides). The running text
is paragraph text. For each word type, its count is its number of tokens in the
running text, banded 1, 2-3, 4-9, 10+. Types with count 0 are left out. Label
types are the types that occur as labels; other types are the rest of the
running-text types. The share is the part of types in a band whose running-text
tokens fall on 2 pages or more.

A band passes when the other-types share minus the label-types share is at
least 10 points (unrounded). A corpus is name-like when 3 of 4 bands pass. The
control is Dioscorides: if it is not name-like, the call is control-failed.

## Voynich parse (ZL3b, `dl/ivtff/ZL3b-n.txt`)

1. A locus line is `<fN.n,XTt> text`; page `fN`, type letter `T`.
2. Paragraph text is type `P`; labels are type `L`. Other types are not used.
3. Delete `<!...>` comments; `<->` and `<~>` split words; delete other `<...>`.
4. `[a:b]` takes the first reading.
5. Braces: run A keeps the letters inside `{...}`; run B deletes `{...}` with
   its letters. Apostrophes are deleted.
6. Split on `.`, `,` and whitespace. Keep tokens made only of `a-z`.

## Dioscorides parse (`dl/dioscorides/dioscorides.xml`)

1. A chapter is each `div` with `subtype="chapter"`, prefaces included; a
   chapter with no words is left out.
2. Running text is all text inside the chapter `div`, footnotes kept, `add` and
   `del` kept. Every tag becomes a space. `head` elements sit outside chapters.
3. Normalize to NFD, drop combining marks, lowercase. A word is a maximal run
   of letters.
4. A chapter-title name is the first word of each numbered chapter outside its
   footnotes. Prefaces give no title word.

## Tolerances

T094 logs no draw-based value, so no standard error is needed.

| Kind | Match rule |
|---|---|
| type counts and band tallies | exact |
| shares | equal at one decimal of a percent, as printed |
| control outcome and call | exact |

## Deciding rows

Every count and share in both row groups of the T094 table and in F154, the
number of passing bands per corpus, the control outcome and the call.

## Decision rule

supported if every deciding value matches and the control outcome and calls
follow; refuted if one fails under the reading judged, with a concrete case;
undecided if a check cannot run. Where a step above differs from the reviewed
code, the code's convention is listed in `unstated.csv` and judged. If values
reproduce only under one brace rule, judge under it and report both.
