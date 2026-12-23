# T1358 plan: recount of T171

Written and pushed before any count.

## Read so far

T171 section of results/t170_176.md, T164-T165 section of results/t162_169.md, task rows T164, T165,
T171 and finding F173. Nothing of t170_176.py, t162_169.py, their imports or T171's logs.

Exposure: an earlier session on this line of work (T1351) read t156_161.py, t130_133.py zl_lines and
vx.py. That context was cleared. Notes kept from earlier tasks, seen today while setting up, state
reader conventions of t130_133.zl_lines and t328_gap_junction.lines. None of T171's code is
remembered. The parse below is this recount's own.

## Data

* ZL: dl/ivtff/ZL3b-n.txt. IT: dl/ivtff/IT2a-n.txt.
* Latin: the Vulgate, dl/bible/Latin.xml (unstated in the allowed text; chosen here).

## Parse

1. Every locus line in the file, all pages and all locus types. The locus id is page.number.
2. Remove `<!...>` comments and `<%>`, `<$>`, `<@...>` tags. `<->` and `<~>` break the line: no
   pair crosses them.
3. `[a:b]` takes a. `{` and `}` are removed. Letters are lowercased.
4. `.` is a clear space, `,` an uncertain one. A run of separators counts once, uncertain only if
   all of it is `,`.
5. One glyph is one EVA letter. `?`, `@nnn;` and any other non-letter make an unreadable glyph, and
   a pair touching one is left out.
6. Latin: the text of each `<seg>`, lowercased; words are runs of a-z; no pair crosses a verse.

## Classes

* T164 (ZL): a pair is (glyph before, glyph after). Comma pairs, clear-space pairs, and within-word
  pairs (adjacent glyphs with no separator).
* T165: loci present in both files whose glyph strings are equal with all separators removed (same
  breaks required). Per position: `.` in both = clear; a separator of either kind in exactly one =
  one-only; none in both = within; anything else left out.
* Latin: at share s, mark round(1500 s) within-word spots and the other marks up to 1,500 on spaces,
  drawn without replacement. Marked spots form the mark class; the unmarked spaces and unmarked
  within pairs are the other two.

## Statistic

* Excess = plug-in MI of the pair, in bits, minus the MI after shuffling the right glyphs (one
  shuffle per draw).
* 20 draws. Each draws n pairs from each class without replacement, n = the smallest class size.
* r = (mean excess mark - mean space) / (mean within - mean space).
* Shares s = 0, .10, .25, .50, .75, 1. Share of a Voynich r: linear interpolation on the first
  segment of the curve that brackets it, clamped to 0 or 1 outside.
* Bootstrap: 20 replicates. Each resamples the comma pairs with replacement, takes one equal-size
  draw of space and within pairs, computes r and reads its share. Range = min and max.

## Randomness and standard errors

The whole procedure (marks, draws, bootstrap) is repeated R = 40 times with seeds 0..39. The recount
value of a draw-based number is its mean over the 40 repetitions. sd is its standard deviation over
them, so it includes mark placement. SE_own = sd / sqrt(40) (own draws 800), SE_target = sd (target
draws 20), as SE_own sqrt(800 / 20).

## Tolerances

* Exact: comma spots 2,420; one-only spots 796; each share follows from the printed unrounded curve
  and r by linear interpolation (to 1e-12).
* Draw-based: |recount - target| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit
  (.005 for an r, .5 point for a percentage).

## Deciding rows

* Curve r at 0, 10, 25, 50, 75, 100%.
* Comma r .27 and one-only r .27.
* Comma share 42%, bootstrap 42% and 47%, one-only share 41%.
* Spot counts 2,420 and 796.
* The two shares following from curve and r.

Beside, not deciding: the excess columns and control r of the T164-T165 table, and 1,500 Latin spots.

## Rule (from #961)

supported if every deciding value matches and the shares follow; refuted if one fails under the
reviewed code's convention for unstated steps, with a concrete case; undecided if a check cannot run.
The first pass is committed under this plan. Then T171's code is read, each step this plan or the
report leaves open goes into unstated.csv with its effect, and the verdict is judged under the code's
convention.

## Running

python3.14 -I -B, standard library, one process at nice 10. Each run is made twice and compared.
