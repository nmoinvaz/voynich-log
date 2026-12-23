# T1110 · Does an independent recount reproduce T788's v101 d-form test?

**Supported.** From T788's plan alone, with its unstated parse steps filled by the reviewed code's conventions, a
recount gives the same 117 word types, S -7.5, r -.065, and a gate that finds a word preference of SD .5 logit in
199 to 200 of 200 runs. The shuffle SD and p agree within the draw error of T788's 10,000 draws.

Read as the plan states it, the recount does not reproduce: the plan leaves open which glyph unit gives a `d` its
neighbors, and the plan-literal choice gives 114 types and S -3.2. The conclusion (p far above .05, S negative) holds
under every variant tried; the exact counts do not. See [unstated steps](#unstated-steps).

## Results

| Measure | Published | Recount | Match |
|---|---:|---:|---|
| paragraph-locus glyphs 8 / 7 / 6 | 9,429 / 2,370 / 88 | 9,429 / 2,370 / 88 | exact |
| d tokens kept | 8,077 | 8,077 | exact |
| word types, 3+ tokens in each half | 117 | 117 | exact |
| tokens covered by them | 5,527 | 5,527 | exact |
| minority share | .229 | .2286 | yes |
| types varying in both halves | 107 | 107 | exact |
| S | -7.5 | -7.509 | yes |
| r (107 varying types) | -.065 | -.0646 | yes |
| null mean of S | 0.0 | 0 exact (draws .017, SE .052) | exact |
| null SD of S | 10.3 (10.281) | 10.463 exact; 10.477 from 40,000 draws | 2.5 SE of T788's draw error |
| 95% point | 17.1 | 17.3 | 1.3 SE |
| one-sided p | .774 | .765 (40,000 draws) | 1.8 SE |
| gate, word preference SD .5 | 200 / 200 | 200 (conditional design), 199 (Bernoulli design) | pass, bar 198 |
| gate, no preference | 10 / 200 | 4, 12 | pass, bar 20 |

The recount is standard library only. Its null SD is computed exactly, from the hypergeometric covariances of the types
within strata and the independence of the two halves (they never share a page), and agrees with the 40,000-draw
value. The exact SD is 10.46, not 10.3.

## The shuffle SD sits at the edge

T788's 10,000-draw SD of 10.281 is 2.5 SE below the exact 10.463. After the recount I ran T788's own shuffle under 12
other seeds (exploratory, `x_seedspread.json`, `scripts/t1110_x_seedspread.py`). Its seed 790 reproduces 10.281, 17.052
and p .7735; the 12 others average SD 10.457 (SD .065 across seeds), p .757 to .770. So the published SD is a low draw of
a pipeline that agrees with the exact value. It passes the 3 SE rule.

## Gate

The plan does not say how stand-in labels are planted beyond "keep each stratum's share on average". Two designs ran:

- conditional (my first reading): stratum totals fixed, minority tokens placed with weights exp(u) per word type.
- Bernoulli (the plan's "on average", and the reviewed code): per token, p = stratum share shifted by u on the logit
  scale, u ~ N(0, SD) per word type; strata with share 0 or 1 stay fixed; fresh shuffles per run.

Both find the SD .5 preference at the bar and keep the no-preference arm under 20. Bernoulli shuffles used 1,000 draws
per run, not 10,000 (800 runs at 10,000 each exceeds the time budget in the standard library). The local copying and
line drift arms are not specified at a level that can be rebuilt and were not run.

## Unstated steps

Each step below is a plan defect. The "effect" column is what the plan-literal or alternative choice does, with the
convention taken from the reviewed code in the first column.

| # | Step the plan leaves open | Convention taken (reviewed code) | Effect of the alternative |
|---|---|---|---|
| 1 | What an "EVA glyph" is for the previous and next neighbor | single letters of the EVA word, so `ch`, `sh`, `cth` split | with units: 7,944 tokens, 114 types, S -3.22, p .620, r -.029; the 117 fails |
| 2 | Which pages count as paragraph loci | every page with a P locus, `fRos` included (11 P loci) | without it the glyph counts are 9,427 / 2,364 / 86, not the filed ones |
| 3 | What "line starts a paragraph" means | `<%>` at the start of the text | with the `@`/`*` locus mark: 8,303 tokens, 119 types, S -2.48; the two marks disagree on 522 loci |
| 4 | Line position when a word is unreadable | position among all split words; one-word line is first | among readable words: 7,911 tokens, 112 types |
| 5 | Which types enter r | the 107 types varying in both halves | over all 117: r -.058, not -.065 |
| 6 | Inline `<@H=n>` hand marks (2 in `f115r`) | left in the text, so the word holding one is dropped | not run; 2 words |
| 7 | `<~>`, `<!...>` | deleted, not split | none occur in P loci of GC2a |
| 8 | `[a:b]`, braces, apostrophes, `<->` | as the plan says | none occur in GC2a P loci |
| 9 | High-ascii `@NNN;` codes | one unreadable glyph; digits inside are not forms | not run |
| 10 | Gate planting, stratum totals, shuffles per run | Bernoulli per token, per-run moments, run-specific shuffles | conditional design also passes (200 / 200) |
| 11 | Gate arms `local copying` and `line drift` | page x word and line effects | not rebuilt; not run |
| 12 | Tolerance in `p`: `>=` with 1e-9 | as coded | none |

Items 1, 3, 4 and 5 move the filed counts or r. Item 3 and 1 also move S by 4 to 5 units, enough to change the
second digit; none changes the call (p stays far above .05).

## Limits

- The recount shares T788's reading of GC2a and T442b's table; it checks arithmetic and parse, not that the table is right.
- The 117 types were compared by count only, not by list.
- Gate counts depend on my own draws; Bernoulli shuffle draws are 1,000 per run.
- The worst single-cell moment check was 3.66 SE over 223 cells (Bonferroni p about .06); the mean of z^2 over cells is
  .95 for means and .99 for variances.
- The 12-seed spread uses T788's code and was run after the recount; it is exploratory.

## Reproduction

```sh
cd ~/w713 && python3 -I -B scripts/t1110_recount.py dl/ivtff results/t442/t442b_tables.json results/t1110 parse single
python3 -I -B scripts/t1110_recount.py dl/ivtff results/t442/t442b_tables.json results/t1110 score single
python3 -I -B scripts/t1110_recount.py dl/ivtff results/t442/t442b_tables.json results/t1110 gate single arm=bern_pref shard=0 runs=100 M=1000
```

Arms: `cond_pref`, `cond_none` (runs=200), `bern_pref`, `bern_none` (shards 0 and 1, runs=100). Variants: `readpos`,
`markerstart`, no flag (plan-literal units). Reruns of the score, one shard per gate design and the counts were
byte-identical. Data: `GC2a-n.txt`, sha256 `b09570cb6c99...`. No solver was used.
