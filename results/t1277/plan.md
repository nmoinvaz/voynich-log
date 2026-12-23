# T1277 plan: recount of T829

Committed before any count. Sources read: results/t829/plan.md, results/t829/README.md, finding F923,
issue #880 and the two IVTFF files (layout only). No T829 script, log or output JSON has been opened.
The memory index of this session holds one line naming T829 and its verdict; no code.

Inputs: ZL3b-n.txt and IT2a-n.txt from dl/ivtff, checked against the sha256 in T829's plan.
Runs: python3.14 -I -B, standard library, one process, nice -n 10.

## What is counted

For ZL and IT2a, in B (and A): D with p under the free exchange (page, first glyph, paragraph-first),
the junction-held exchange (also last glyph) and two last glyphs held; held over free; the placebo;
certain spaces only; the share of words that can move; and the gate counts F923 quotes.

## Parse steps

The plan under review leaves these open. They are my first choices.

1. Loci of type P only (@P0, +P0, =Pt and so on). B is $L=B in the page header, A is $L=A.
2. `<!...>` is dropped. `<->` and `<~>` are spaces. A line holding `<%>` is a paragraph-first line.
   Other `<...>` tags are dropped.
3. `[a:b]` reads a. Braces are dropped, their letters kept. `@nnn;` is one glyph. `'` is dropped.
4. `.` is a certain space and `,` a doubtful one. Both split words.
5. A word holding `?` keeps its position, joins no pair and is not exchanged.
6. Glyphs: cth, ckh, cph, cfh, ch, sh, then single letters. Length is the number of glyphs.
7. Exchange cells: page, first glyph, paragraph-first status (free); plus last glyph (held); plus the
   last two glyphs.
8. E_k: Pearson r of the two lengths over all pairs k words apart on one line, minus the mean of r
   over 999 draws. D = E1 - (E2 + E3) / 2. p = (1 + draws with D at least the observed) / 1000.
9. Certain spaces only: held exchange; a pair counts only if every space between its words is certain.
10. Placebo: held exchange; word i of a line pairs with word i + k of the line two below on the same
    page, k = 1, 2, 3.
11. Random seeds are strings naming "t1277", the file and the run.

## Gate

200 runs per arm per file: match (.095), junction (.095), nothing, drift (.07), line (.07), shorten
(the slope of length on word position in real B), and the spread tie with two last glyphs held.
The plants are built from the plan's description, not T806's code:

- match, drift, line, shorten: a latent score per word (lag-one moving average, slow autoregression,
  one level per line, minus the word position), plus noise. Words of each free cell are ranked by
  length onto the score. Weights are set on pilot runs to give the stated size.
- junction: each next word drawn from the page's words with odds exp(tilt x a x b), as plan fill 3.
- nothing: exchange within free cells.

To fit one process in pure Python, a gate run uses 19 draws first and goes to 99 only if D is above
.02. "Supported" keeps the rule: D >= .035, D >= E1/2 (E1 of the free test of the same text) and
p <= .05.

## Tolerances

SE is the Monte Carlo standard error of the recounted value from my own draws. A value matches if
|T829 - recount| <= 3 SE plus half a unit of T829's last printed digit.

| Value | SE |
|---|---|
| D | sd of D over the draws / sqrt(999) |
| held over free | the two D errors carried through the ratio |
| p | sqrt(p (1 - p) / 1000) |
| gate count out of 200 | sqrt(200 q (1 - q)), q = (count + 1) / 202 |
| planted two-glyph D (mean of 200 runs) | sd over runs / sqrt(200) |
| exact counts (share of movable words) | 0, rounding only |

## Deciding rows

Every number F923 states: D free and held in B (ZL, IT2a), held p, the two ratios, placebo p, certain
spaces only in ZL, A's free D in ZL, the gate counts (spread 200, junction 0, other arms 0), and the
two-last-glyph D for the real text and the planted spread tie. All other README values are reported and
do not decide.

## Verdict

supported if every deciding row matches. refuted if one fails under the reviewed code's convention,
with a concrete case. undecided if a check cannot run. Steps where T829's code differs from the above
are listed in unstated.csv after my counts are pushed, and the numbers are then judged under its
convention. My first-pass counts stay in the history.
