# T1541 · Recount plan for T931

[Issue 1144](https://github.com/nmoinvaz/voynich-log/issues/1144). Written before any count.

## Read before writing

`results/t931/`, the reports of T929, T652 and T641 (their Markdown, CSV and hash files),
the four task rows and F1020, F721, F736, F1018. No T931, T929, T652 or T641 script or log
has been opened. No script docstring has been printed. The input files were opened only to
learn their formats: XML tags, zone and line labels, spreadsheet column names and values,
and archive member names.

## What is counted

1. All 36 candidates of T652, so the pooled vocabularies and the native screen exist.
2. Pooled and own vocabulary streams for the 21 admitted witnesses.
3. For each witness and stream: later lines; per initial with 100 or more tokens on later
   lines the token total, openings O, expectation E, variance V, O/E, z, ratio bar, SD bar
   and call. Then eligibility, both-threshold witnesses and the verdict.
4. T931's gate: own later lines sorted within the line, `random.Random(641)` anew per
   witness, 20 within-line shuffles, false pairs, both planted letters, 1,000 lines.
5. The T652 gate: physical lines, power table, later and first openings, adjacent ratios.
6. T929's transitions: native and own slot and reason per later line.

## Parse steps

Inputs under `~/Source/voynich-log/dl`, checked against the SHA256SUMS of T641 and T652.
Only files named in a manifest are read.

- **ALTO** (12 witnesses of T641). Blocks labelled `MainZone*` (any case), `Main` or
  unlabelled. Lines labelled `DefaultLine`, `Main*` or unlabelled. Text is the `CONTENT`
  of the line's `String` elements joined by spaces. Files in name order, B3 as 134 then 135.
- **Vienna PAGE**. Every TextLine outside `marginalia` regions; text of the line's own
  `TextEquiv/Unicode`. Explicit mark: the previous line ends in `¬`. No guesses.
- **Berlin TEI**. `line` elements per `surface`; `w` elements in order. Keep the `abbr`
  side of `choice`; drop `expan`, `note`, `del`. Explicit mark: the first word has `prev`,
  or the previous line has a hyphen `metamark`. No guesses.
- **Herne**. `manuscript_data_metadata.xlsx`. Rows of the witness's shelfmark with
  `language` middledutch, `region_type` paragraph or empty and `content` in the works
  listed for it. One row is one block; lines are its newline-separated nonblank lines.
- **Paris**. PAGE XML of LL123. Regions with at least ten alphabetic lines, no dummy block.
- **Lines and blocks**. A line with no alphabetic token is dropped before anything else.
  The first line of a block, and a line starting with `¶` or `⸿`, is a First line. The rest
  are Later lines. The previous line is the previous alphabetic line of the same block.
- **Tokens**. NFD, drop category M, casefold. Split at whitespace and category P. In each
  piece keep the alphabetic characters only. Drop empty pieces. The initial is the first
  character.
- **Vocabulary**. Tokens that are neither first nor last on their line, from all alphabetic
  lines. Pooled: all T641 Latin candidates, all T641 French candidates, all Herne
  candidates, and Paris alone. Own: the witness alone. Berlin and Vienna use none.
- **Split filter**, first rule that applies, on the line's first token: `marked` (previous
  line ends in a hyphen or `=`, or the source's explicit mark); `joined` (previous line's
  last token plus this token is in the vocabulary and this token is rarer than that);
  `rare` (this token is absent from the vocabulary and the previous line has no terminal
  punctuation). A removed token leaves the line; the next one opens it. A line left empty
  is dropped. Terminal punctuation is taken as the last character being one of `. ! ? : ;`.
- **Slot** (T929). 1 if the first token is kept, 2 if it is removed and a token remains,
  0 if nothing remains.
- **Statistics**. Over Later lines, exact fractions: E = sum of k/n, V = sum of p(1−p).
  Ratio bar `high` at O/E ≥ 12/5, `low` at O/E ≤ 2/5. SD bar at (O−E)² ≥ 25 V with V > 0,
  by the sign of O−E. Call = both bars in one direction. A witness shows the pattern with
  one `high` call and another letter's `low` call.
- **Plants** (T641). From the sorted multisets: low letter with target floor(0.4 E), not
  below the count of lines holding only that initial, and z ≤ −5 there; high letter with
  target ceil(2.4 E), not above the count of lines holding it, and z ≥ 5 there. Both
  among letters with 100 or more tokens, distinct, each the largest E that is feasible,
  low chosen first. On each shuffle, lines in reading order: swap away the low opener to
  the first other word until O ≤ 0.4 E, then move a high word to the front until O ≥ 2.4 E.
  Found if both chosen letters get their calls.
- **Adjacent ratio**. Same-initial pairs of consecutive openers within a block over the
  sum of (same-initial pairs)·2/m for its m openers, over Later lines.

## Choosing among unstated readings

The reports leave details open: hyphen characters, terminal punctuation, the previous line,
tokens with symbols or private-use signs, line and region labels. A reading above may be
replaced only when it fails to reproduce a **pooled** value of T652 or T641 (physical line
table, `t641.md` split counts, power table, openings) or a pooled column of T929's
`summary.csv`. T931's own-vocabulary values and T929's own-vocabulary columns are never
used to choose. Each change is recorded with the pooled value that forced it. The counts
are then committed and pushed before any script is opened.

After that commit, T931's code and its imports may be read to find steps left open. Each
goes into `unstated.csv` with its effect, and the values are judged under the code's
convention. The blind values stay in the commit.

## Tolerances

- Line, token, opening, eligibility and witness counts, letters, bars, calls, slots and
  reasons: exact.
- E, V, O/E, z and shares: my exact value formatted like the target must give the same
  string.
- Draw values are the false-pair and recovered counts, 20 draws each. They match within
  4·sqrt(SE_target² + SE_own²) plus half the last printed digit. At 0 or 20 in either run
  both SEs come from pbar = (hits_target + hits_own + 1)/42, SE = sqrt(pbar(1−pbar)/20),
  in count units after multiplying by 20. If the code ran another draw count, that count is
  used.
- The planted letters are chosen without draws: exact.
- Nothing may depend on set or dict order. The two final runs use fresh random hash seeds
  and are compared byte for byte.

## Deciding rows

Deciding: `witnesses.csv`, `letters.csv`, `changes.csv`, `call.csv` and `gate.csv` of T931;
every number in F1020's finding and key numbers and in T931's README; the gate rows (T652
screen and openings, T929 transitions); and the call.

Not deciding, reported only: adjacent ratios, the wording of F1020's controls and caveats
(the Herne margin caveat is checked after the counts against the definition in T931's
issue), and the gate-before-score commit order, read from git history.

Not rerun: T632's Voynich rows, which enter no number of T931, and T931's own `--verify`
and mutation runs. A changed-count mutation of my own toy check replaces the latter.

## Decision

`supported` if every deciding value matches, the gate passes and 0 of 21 witnesses show the
pattern. `refuted` if a deciding value or gate outcome fails, with the concrete row.
`undecided` if a check cannot run.
