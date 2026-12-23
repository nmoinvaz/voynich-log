# T1026 · Independent recount of T853

[Issue 629](https://github.com/nmoinvaz/voynich-log/issues/629) · [Plan](plan.md) · [Checks](checks.csv) ·
[Unstated steps](unstated.csv) · [Exact tails](exact.csv) · [Sampled cross-check](sampled.csv)

**Supported.** A stdlib-only rebuild from the T853 README, plan and the rule on issue 456 reproduces
every eligible-offset count, paired-gallows count and expectation (to 2 decimals), and the slot set
matches T853's slots one for one. It needed two parse conventions the plan leaves unstated. Under the
blind reading, ZL3b was 6 offsets off and IT2a 27 offsets off; both are explained in the table.

| Reading | Scope | Offsets | Pairs | Expected | Ratio | T853 sampled p | Exact upper tail |
|---|---|---:|---:|---:|---:|---:|---:|
| IT2a | Pooled | 18,911 | 642 | 629.75 | 1.019 | .2740 | .2782 |
| IT2a | A | 3,266 | 89 | 88.78 | 1.002 | .5071 | .5124 |
| IT2a | B | 15,645 | 553 | 540.97 | 1.022 | .2646 | .2681 |
| ZL3b | Pooled | 16,856 | 584 | 557.54 | 1.047 | .0816 | .0845 |
| ZL3b | A | 2,977 | 94 | 78.81 | 1.193 | .0161 | .0175 |
| ZL3b | B | 13,879 | 490 | 478.73 | 1.024 | .2640 | .2688 |

Every offset, pair and expectation matches T853's README. The exact tail comes from integer
convolution of the stratum hypergeometrics, so it has no sampling error. T853's sampled p lies within
1.1 Monte Carlo standard errors of it in all six rows. My own 9,999-draw `random.Random` null gives
the same picture ([sampled.csv](sampled.csv)); its stream differs from numpy PCG64, so only the exact
tail judges. Neither pooled p is at or under .05, so refuted at the gated strength holds.

## Acceptance

| Criterion | Result |
|---|---|
| plan.md committed before any check | `ec9ff6cb`, before any count |
| offsets and pairs reproduce exactly | yes, all six scopes, under the two conventions below |
| expectations to 1 decimal | yes (also to 2 decimals) |
| slot set equals T853's | yes, 18,911 and 16,856, compared after the blind pass |
| no line on both sides of a stratum | yes |
| toy exhausts the permutations | yes, mean 11/5 and exact tail match enumeration |
| one-space mutation is caught | yes: IT2a 18,911/642 becomes 16,596/634; ZL3b 16,856/584 becomes 14,830/527 |
| two runs byte-identical | yes, checks, unstated, exact and sampled tables |

## Unstated steps

The plan leaves these parse steps open. "Taken" is the convention the final counts use. Effects are
measured by rerunning with the alternative, everything else held. Offsets / pairs / expected, IT2a then
ZL3b; "same" means identical to the final reading.

| Convention taken | Alternative | IT2a | ZL3b |
|---|---|---|---|
| Numbered folios only; fRos excluded (reviewed reader's page pattern `f\d+[rv]\d?`) | keep fRos, which has `$L=B` in ZL3b | same | 16,863 / 584 / 557.54 (+7 offsets) |
| `<@H=n>` tags removed before the readable test (fitted to T853's counts, see below) | tag leaves the line unreadable | 18,884 / 642 / 629.37 | 16,843 / 584 / 557.39 |
| `,` splits words | comma stays in the word | same | 5,118 / 195 / 185.83 |
| `[a:b]` takes the first reading | second reading | same | 16,617 / 574 / 550.16 |
| `{xy}` keeps xy when a-z | braced word unreadable | same | 15,011 / 515 / 495.63 |
| Paragraph begins at an explicit `<%>` line | first P line of a page also begins one | same | same |
| `ch`, `sh` one glyph, benches one glyph | two glyphs each | 23,785 / 604 / 598.85 | 21,321 / 545 / 526.05 |
| Parity of the zero-based ordinal among all P lines on the page | parity of the locus number | 18,911 / 642 / 629.15 | 16,856 / 584 / 557.18 |
| Fifth uses lower width of glyphs plus spaces | glyphs only | 18,911 / 642 / 625.25 | 16,856 / 584 / 556.37 |

Other fixed parse steps: page map is the `$L=A|B` header of ZL3b applied to both readings by page
name; native P line is any locus type starting with P; `<!...>` comments, `<%>` and `<$>` are removed;
`<->` and `<~>` make a line unreadable; an unreadable line breaks adjacency, so nothing bridges it.

## How independent

- Counts were written from the three allowed sources. T853's scripts and slot tables were read only
  after the blind pass was committed (`28b15ca7`).
- The blind pass already matched IT2a's 642 pairs and all ZL3b pair counts. Offsets were short by 27
  (IT2a) and 6 (ZL3b), and ZL3b expectation was 557.39 against 557.54.
- `<@H=n>` handling was a fit: I found the missing slots by comparing against the published offset
  counts, then saw the two IT2a lines (`IT2a-n.txt:5303`, `:5315`) and ZL3b line `:8297` start with an
  `<@H=n>` tag. Treat it as a convention confirmed by the counts, not as a blind confirmation.
- fRos: the blind pass kept ZL3b's fRos (`$L=B`) and added 7 offsets (`ZL3b-n.txt:5307-5308`,
  `:5423-5424`, `:5424-5425`). The reviewed reader `scripts/t442_ivtff.py:17` only accepts
  `f<n>[rv]` pages. Taken from the reviewed code. The extra offsets carry no paired gallows, so pairs and the
  expectation (557.54) do not move; only the offset count does.
- The reviewed code's parity (`layout.loc[b]%2`) agrees with my ordinal parity (same slots).

## Failing cases under the blind reading

[checks.csv](checks.csv), last column, lists each failing slot as `file:line`. Under the blind reading
ZL3b has 7 extra offsets (the fRos lines above) and 13 missing (`ZL3b-n.txt:8297-8298`); IT2a is missing
27 (`IT2a-n.txt:5303-5304`, `:5315-5316`). Both counts are exact under the final reading.

## Reproduction

```sh
py -3.10 -I -B scripts/t1026_compare.py C:/Users/nathan/Source/voynich-log/dl "$PWD" results/t1026 --sample
```

About 50 s without `--sample`, about 6 min with it. The module is `scripts/t1026_recount.py`.
