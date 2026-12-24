# T1764 plan: does an ordinary scribe's page lean carry over only while the same scribe writes?

Issue #1370. A new test, not a recount. Only real manuscripts are counted. Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1752 (#1358): consecutive pages of Dutch and German scribes lean alike. T1759 (#1365): at lag one,
  block-centered rho .429 with scribe and work held.
* From this corpus, only structure: file names, line writers, the markup and its characters. Pairs of
  consecutive pages by writer: 681 same and 209 change with writers read from the `basic` files, the
  issue's numbers; 668 and 200 with writers read from the `diplomatic-regularised` files. A few example
  lines of text, to write the tokenizer.
* No twin list, no token count, no page `z` and no product.

## Data

The Nuremberg Letterbooks, books 2 to 5: Mayr et al., Sci Data 12, 811 (2025),
doi:10.1038/s41597-025-05144-z, CC-BY 4.0, Zenodo record 13881575 (v1), at
`~/Source/voynich-log/dl/t1762_nuremberg`. `shasum -a 256 -c SHA256SUMS` passed on 4,887 files. The loader
checks every XML it reads against `SHA256SUMS`, and pins the hash of that file. No corpus text is
committed. No IVTFF file is read: the corpus is not the Voynich manuscript.

## Pages

* A page is one `basic` file. Its text comes from the `diplomatic-regularised` lines whose
  `imageFilename` is that page's.
* **Order**: the `basic` file names of one book, sorted by code point. **Choice**: the four files not named
  like the rest (a register opening and two slips of two lines) sort to the end of their book. Three image
  numbers are absent from the dataset; the pages either side of each count as consecutive, as in the
  issue's counts.
* **Page writer**: read from the `basic` lines (**choice**: the `basic` file is the whole page, and these
  give the issue's counts). A single-writer line has one `writerID` with no comma. The page writer holds at
  least 80% of the page's single-writer lines. A page without one has no writer.

## Tokens

* **Lines counted** (**choice**): the page writer's own single-writer lines. Another writer's lines on the
  page would put that writer's habit into the page's `z`. Six (page, line id) pairs occur in two letters
  with different text; each part is a line.
* **Markup** (**choice**): `del` is dropped with its content. `add`, `note`, `ab` and `hi` keep their
  content. Spaces inside an `expan` are removed, so one `expan` is one token. A token holding a `gap`, or
  an `ex` outside any `expan`, is dropped.
* Lines split at white space and `/`. Characters that are neither letters nor marks are trimmed from both
  ends of a token, and empty tokens go.
* A token is **abbreviated** if it holds any part of an `expan`. Its key is its whole spelling, `ex`
  included: NFC, lowercase, `ſ` as `s`, `ʒ` as `z`, dotless `ı` and `ȷ` as `i` and `j`.
* **Mid-line** (**choice**, as T1752): lines of at least 4 tokens, without their first and last. The issue
  does not say; T1752's page `z` leaves line ends out. The reading with them is reported.
* **Twins**: keys with at least 5 abbreviated and at least 5 full tokens among all counted tokens of the
  four books (**choice**: one list for the corpus).

## Page z

* **Strata** (**choice**): the twin within one book, the counterpart of T1752's manuscript.
  `E` and `V` are the hypergeometric mean and variance, `z = (O - E) / sqrt(V)`.
* **Kept page**: it has a writer, at least 10 twin tokens and `V > 0`.
* **Centering**: `z` less the mean `z` of the kept pages of the same writer in the same book.

## Statistic and null

* **Pairs**: two pages next to each other in a book's order, both kept. A page that is not kept breaks the
  chain. **Same** if both have one writer, else **change**.
* **D**: mean of (`z` x `z`) over same pairs minus the mean over change pairs, centered `z`.
* **Null**: 10,000 permutations, `random.Random(1764)`, of the same and change labels among the pairs of
  each book. One-sided `p = (1 + permutations at or above D) / 10,001`, slack 1e-9.

## Planted leans

Each page's lean is .6 times a standard AR(1) series with lag-one .43, on the log odds of the abbreviated
form (**choice**: SD .6, as T1752). Forms are redealt within each twin x book with its total kept
(`t1731.planted`), and `z`, centering and `D` are computed as for the real pages. Copy `i` of a step uses
`random.Random(seed * 100000 + i)`.

* **Size chain**: one series along all pages of a book.
* **Power chain**: a new series at each change of page writer. **Choice**: a page without a writer also ends
  the run; a thin page does not.

## Gates, in order

1. **Counts**, committed first: pages, writers, kept pages, pairs and the twin list's size. The 681 and 209
   pairs by writer, before the token floor, must come out again, or the task stops.
2. **Size check** (seed 17643): 1,000 size-chain copies, at most 20 with `p` below .01.
3. **Power forecast** (seed 17641): 1,000 power-chain copies, at least 970 with `p` below .01. If fewer, the
   lag-one value that gives 97% is found by bisection to .01 and reported.
4. **Positive control** (seed 17642): 20 more power-chain copies, at least 18 with `p` below .01.

A gate that misses: **control-failed**, and the manuscripts are not scored. The planted forms keep each
twin's observed total in each book, so the gates read the margins and no page's forms.

Fewer than 3 same or 3 change pairs would leave nothing to test: **undecided**.

## Decision

| `p` of D | Verdict |
|---|---|
| below .01 | supported: the carry-over is the scribe's own |
| above .05 | refuted: it carries across a change of hand as much as within one |
| .01 to .05 | mixed |

A hash mismatch, a bug, or a difference between two runs stops the task. No bar changes after a value is
seen.

## Reported, not deciding

* The mean product of same pairs and of change pairs.
* **Same-writer carry-over against page order shuffled** (T1752's statistic): the mean product and `r` over
  the same pairs, against 10,000 orders of the pages within each writer x book (`t1759_lag.LagPool`,
  lag one, centered `z`).
* **Each writer's page lean** (T1736's): mean `z^2` against its redeal null, per writer x book with at least
  10 kept pages, strata and twins' totals from that writer's kept pages alone.
* **Change pairs by writer pair**: count and mean product.
* `D` and `p` under three other readings of the choices: line ends kept; page writers from the
  `diplomatic-regularised` lines; every line of the page counted, not only the page writer's.

## How to read the verdict

* A refuted verdict also comes out if nothing carries over at all. The same-writer carry-over above says
  which; it does not change the verdict.
* The power chain assumes a same-writer lag-one of .43 in the lean itself. A weaker real carry-over is less
  likely to be seen.
* A change of writer may fall where the matter or the date changes too. A supported verdict then does not
  part the hand from the text.
* The abbreviation marks are the editors' transcription. A transcriber's habit that covers neighboring
  pages is not separated from the writer's.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes. No value depends on set order.

```
python3.14 -B -s scripts/t1764_carry.py check
PYTHONHASHSEED=0 sh scripts/t1764_run.sh counts|size|forecast|control|score <dl> results/t1764 <scratch>
```

Each step is committed before the next. All steps are then made again under `PYTHONHASHSEED=1` into
`<scratch>` and compared with `cmp`.
