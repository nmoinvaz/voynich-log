# T790 report: do three-word strings recur across pages beyond what word pairs make? (exploratory)

Plan hash: `b3de5cdabf76a87550f4afed8808a76ebd87bdb64293bcb3c5e06c417448119e`. Plan, counts, gates and both controls were committed before any observed X.

## Call: **one language's**

## Counts

| Reading | Cell | Pages | Words | Three-word slots |
|---|---|---|---|---|
| ZL3b | pooled | 173 | 23370 | 17512 |
| ZL3b | A | 114 | 11194 | 8087 |
| ZL3b | B | 59 | 12176 | 9425 |
| IT2a | pooled | 173 | 23205 | 17347 |
| IT2a | A | 114 | 11081 | 7974 |
| IT2a | B | 59 | 12124 | 9373 |

## Gate: slots overwritten at .005 by 15 strings, against the 95th percentile of 20 bases (16 of 20 needed)

| Reading | Cell | Bar | Null mean | Planted median | Detected | Gate |
|---|---|---|---|---|---|---|
| ZL3b | pooled | 184.5 | 166.3 | 257 | 20/20 | pass |
| ZL3b | A | 56.4 | 47.3 | 99 | 20/20 | pass |
| ZL3b | B | 114.5 | 96.2 | 154 | 20/20 | pass |
| IT2a | pooled | 169.0 | 140.6 | 247 | 20/20 | pass |
| IT2a | A | 42.6 | 37.1 | 92 | 20/20 | pass |
| IT2a | B | 109.2 | 96.6 | 156 | 20/20 | pass |

## Controls: Latin text poured into the page layouts, against their own 20 bases

| Reading | Text | Cell | Words | X | Null mean | Bar | X against null mean | Against the bar |
|---|---|---|---|---|---|---|---|---|
| ZL3b | bible | pooled | 23370 | 1241 | 1049.0 | 1066.5 | +18.3% | above |
| ZL3b | bible | A | 11194 | 360 | 286.1 | 301.2 | +25.9% | above |
| ZL3b | bible | B | 12176 | 463 | 349.1 | 370.1 | +32.6% | above |
| ZL3b | pliny | pooled | 23370 | 345 | 283.4 | 301.4 | +21.7% | above |
| ZL3b | pliny | A | 11194 | 147 | 129.3 | 139.4 | +13.6% | above |
| ZL3b | pliny | B | 12176 | 188 | 157.6 | 168.2 | +19.3% | above |
| IT2a | bible | pooled | 23205 | 1237 | 1052.2 | 1077.2 | +17.6% | above |
| IT2a | bible | A | 11081 | 363 | 305.4 | 315.1 | +18.9% | above |
| IT2a | bible | B | 12124 | 411 | 329.6 | 346.1 | +24.7% | above |
| IT2a | pliny | pooled | 23205 | 346 | 274.2 | 289.2 | +26.2% | above |
| IT2a | pliny | A | 11081 | 164 | 142.2 | 150.1 | +15.3% | above |
| IT2a | pliny | B | 12124 | 184 | 157.7 | 174.6 | +16.7% | above |

## Observed X (slots whose three-word string also occurs on another page)

| Reading | Cell | X | Null mean | Bar (95th pct) | X against null mean | Against the bar |
|---|---|---|---|---|---|---|
| ZL3b | pooled | 195 | 166.3 | 184.5 | +17.3% | above |
| ZL3b | A | 48 | 47.3 | 56.4 | +1.5% | not above |
| ZL3b | B | 120 | 96.2 | 114.5 | +24.8% | above |
| IT2a | pooled | 172 | 140.6 | 169.0 | +22.4% | above |
| IT2a | A | 40 | 37.1 | 42.6 | +7.7% | not above |
| IT2a | B | 112 | 96.6 | 109.2 | +15.9% | above |

## Beside: repeats within one page (no plant, no gate)

| Reading | Cell | Repeats | Null mean | Bar (95th pct) | Against the bar |
|---|---|---|---|---|---|
| ZL3b | pooled | 10 | 7.05 | 11.15 | not above |
| ZL3b | A | 1 | 0.95 | 2.05 | not above |
| ZL3b | B | 9 | 6.00 | 8.05 | above |
| IT2a | pooled | 9 | 5.80 | 9.15 | not above |
| IT2a | A | 1 | 0.75 | 1.15 | not above |
| IT2a | B | 8 | 5.40 | 9.05 | not above |

## Beside: excess as a share of the plant (post hoc, descriptive)

| Reading | Cell | Excess slots over the null mean | Plant rate with the same excess |
|---|---|---|---|
| ZL3b | pooled | +28.7 | +0.0016 |
| ZL3b | A | +0.7 | +0.0001 |
| ZL3b | B | +23.8 | +0.0021 |
| IT2a | pooled | +31.4 | +0.0015 |
| IT2a | A | +2.9 | +0.0003 |
| IT2a | B | +15.4 | +0.0013 |

## Notes

* The call is **one language's**: pooled ZL3b X is 195 against a bar of 184.5 (null mean 166.3, +17.3%) and pooled IT2a 172 against 169.0 (+22.4%). B is above its bar in both readings (ZL3b 120 against 114.5, IT2a 112 against 109.2); A is below in both.
* The margins are thin: pooled ZL3b clears its bar by 10.5 slots and pooled IT2a by 3.0. The bar is the 95th percentile of 20 bases, a coarse cut.
* The excess is small. The planted rate of .005 gave a median near 257 slots in pooled ZL3b; the observed excess equals a plant of about 0.0016 (32% of the gate's), on the order of 28 slots in 17512. The gate shows the test would have seen a plant of .002; it does not say the excess is phrases.
* Both controls clear their bars in every cell and both layouts, so the test sees running Latin. Their excess is about the Voynich's, not larger (Latin Bible pooled ZL3b layout +18.3%, Pliny +21.7%, against the Voynich's +17.3%). The pooled controls clear their bars by 15% to 21% of the null mean; the Voynich's pooled readings clear by 6% (ZL3b) and 2% (IT2a).
* The null holds each page's word pairs, so a three-word string that is only a chain of pairs the page already has is not counted. B's excess may be local copying that spans two pages as well as phrase memory; X does not separate them.
* Within-page repeats: pooled is not above its bar in either reading (ZL3b 10 against 11.15, IT2a 9 against 9.15). B is above in ZL3b only. No gate, beside the call.
* A has 114 pages and B 59, and B carries 9,425 of the 17,512 slots. A's X is within 1.5% of the null mean in ZL3b and 7.7% above it in IT2a, below its bar in both. A cell counts as held only if it is above its bar in both readings.
* Timm's generator was not run. T686 made 4,800 lines but did not store them, and rebuilding them means fetching Glyph.java and running T458's port. Skipped under the plan, not scored. Controls start at one random point of each text (Random(790)), so a different start gives a different count.
* Scaled bars proved lenient in T719 and T720 (Bibles clear them). Exploratory.

