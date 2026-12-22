# T795 report: does Timm's generator repeat three-word strings across pages like the Voynich? (exploratory)

Plan hash: `1c7fc0f92c428558fababf123a42c4fa12d530fc3d25c808072568925c7fe704`. Plan, texts, build log and all gates were committed before any observed X on generated text.

## Call: **does not match**

Threshold: T790's B value in the ZL3b layout, +24.8% (120 against 96.15), and at least half the passing texts above their bars. No new verdict on T790.

## Build

T458's port reads Glyph.java (sha256 `130222af0e736a79dbfa507b24d0a2d182169ece6899ea64ac9147fc11c5169e`). No javac or mvn on dh170, so the port is the build. Seed 19, 1,200 lines equal the archived `timm_generated_text.txt` line for line (`logs/build.log`).

## Texts

| Texts | Lines each | Words, min | Words, median | Words, max |
|---|---|---|---|---|
| 20 | 3000 | 26072 | 27190 | 28506 |

Seeds: 420253, 942170, 476153, 518766, 172964, 308881, 320502, 811853, 921158, 206951, 357627, 253621, 198774, 626918, 30896, 447365, 139924, 164836, 405690, 57080.

## Gate: planted at .005 against the text's own 95th-percentile bar (16 of 20 needed), 20 texts per row

| Reading | Cell | Texts passing | Fewest detected of 20 | Median bar | Median null mean | Median planted |
|---|---|---|---|---|---|---|
| ZL3b | pooled | 20/20 | 20 | 273.4 | 246.3 | 349 |
| ZL3b | A | 20/20 | 20 | 81.9 | 66.6 | 118 |
| ZL3b | B | 20/20 | 20 | 79.0 | 66.2 | 126 |
| ZL3b | B_own | 20/20 | 19 | 100.7 | 85.8 | 142 |
| IT2a | pooled | 20/20 | 19 | 256.2 | 238.7 | 343 |
| IT2a | A | 20/20 | 18 | 70.1 | 61.0 | 113 |
| IT2a | B | 20/20 | 20 | 79.9 | 69.1 | 127 |

## Observed X on generated text against T790's Voynich values

| Reading | Cell | Texts above bar | Median X | Median null mean | Median relative excess | Range | Voynich (T790) |
|---|---|---|---|---|---|---|---|
| ZL3b | pooled | 1/20 | 237.5 | 246.3 | -1.1% | -6.4% to +16.2% | 195 against 166.3 (+17.3%) |
| ZL3b | A | 2/20 | 57.0 | 66.6 | +4.5% | -37.5% to +20.4% | 48 against 47.3 (+1.5%) |
| ZL3b | B | 4/20 | 68.5 | 66.2 | -0.2% | -18.9% to +44.9% | 120 against 96.2 (+24.8%) |
| ZL3b | B_own | 3/20 | 88.0 | 85.8 | +3.3% | -36.6% to +38.2% | none (beside) |
| IT2a | pooled | 2/20 | 239.0 | 238.7 | +2.1% | -7.7% to +24.2% | 172 against 140.6 (+22.4%) |
| IT2a | A | 3/20 | 54.5 | 61.0 | -4.4% | -48.2% to +33.0% | 40 against 37.1 (+7.7%) |
| IT2a | B | 4/20 | 70.5 | 69.1 | +4.0% | -16.1% to +29.3% | 112 against 96.6 (+15.9%) |

## Per text, B cell in the ZL3b layout (the verdict cell)

| Seed | X | Null mean | Bar | Relative excess | Above bar | Own lines X | Own lines excess | Own lines above |
|---|---|---|---|---|---|---|---|---|
| 420253 | 311 | 308.8 | 327.2 | +0.7% | no | 405 | +8.1% | yes |
| 942170 | 46 | 33.8 | 41.2 | +36.3% | yes | 52 | +8.7% | no |
| 476153 | 46 | 49.2 | 68.4 | -6.5% | no | 45 | -26.2% | no |
| 518766 | 108 | 122.3 | 141.2 | -11.7% | no | 124 | -10.0% | no |
| 172964 | 111 | 88.5 | 108.3 | +25.4% | yes | 123 | +11.7% | no |
| 308881 | 203 | 205.4 | 227.0 | -1.2% | no | 260 | +0.3% | no |
| 320502 | 56 | 64.8 | 76.1 | -13.6% | no | 89 | +17.6% | no |
| 811853 | 22 | 23.8 | 32.2 | -7.6% | no | 24 | -36.6% | no |
| 921158 | 54 | 66.5 | 77.0 | -18.9% | no | 80 | -11.1% | no |
| 206951 | 50 | 34.5 | 43.0 | +44.9% | yes | 63 | +38.2% | no |
| 357627 | 76 | 75.2 | 86.0 | +1.1% | no | 94 | -8.4% | no |
| 253621 | 171 | 173.8 | 189.1 | -1.6% | no | 206 | +4.2% | no |
| 198774 | 58 | 59.4 | 67.5 | -2.3% | no | 87 | +6.6% | no |
| 626918 | 28 | 25.0 | 34.2 | +12.0% | no | 46 | +31.1% | yes |
| 30896 | 120 | 126.1 | 140.4 | -4.8% | no | 149 | +3.8% | no |
| 447365 | 120 | 104.3 | 129.1 | +15.0% | no | 123 | -2.0% | no |
| 139924 | 49 | 50.9 | 63.0 | -3.7% | no | 58 | -6.1% | no |
| 164836 | 73 | 65.8 | 75.4 | +10.9% | no | 76 | -4.3% | no |
| 405690 | 162 | 139.2 | 151.3 | +16.4% | yes | 177 | +15.0% | yes |
| 57080 | 64 | 60.3 | 81.0 | +6.1% | no | 70 | +2.7% | no |

## Beside: repeats within one page, median over texts (no gate)

| Reading | Cell | Timm median repeats | Voynich repeats (T790) | Voynich null mean |
|---|---|---|---|---|
| ZL3b | pooled | 22.0 | 10 | 7.05 |
| ZL3b | A | 6.0 | 1 | 0.95 |
| ZL3b | B | 9.0 | 9 | 6.00 |
| IT2a | pooled | 19.5 | 9 | 5.80 |
| IT2a | A | 6.5 | 1 | 0.75 |
| IT2a | B | 9.0 | 8 | 5.40 |

## Notes

* The call is **does not match**. In the verdict cell the median relative excess is -0.2% against the threshold +24.8%, and 4 of 20 texts are above their bars (half needed).
* Every cell sits near the null: median relative excess from -4.4% to +4.5%, and 1 to 4 of 20 texts above their bars. At a 95th percentile bar about 1 in 20 is expected by chance, so 4 of 20 (B in both readings) is above that rate but no cell reaches half.
* The own-lines cut gives +3.3% median excess and 3 of 20 above, no different from the pour (-0.2%, 4 of 20). The layout choice does not move the result. Beside, no verdict.
* Timm's text has more repeated strings than the Voynich's in these layouts (median null mean 246 against 166 pooled, ZL3b), and its pair chains make those repeats under the null, which is consistent with no cross-page excess beyond them. Within a page Timm repeats more than the Voynich (pooled median 22 against 10), beside only.
* One text can pass by chance or by its own draw: per-text excess in the verdict cell runs from -18.9% to +44.9%. The median over 20 texts is the measure.
* Every gate passed (120 of 120 and 20 of 20 own lines), so a plant at .005 would have shown in each text. The gate says nothing about a smaller effect, and T790's observed B excess is equal to about a plant of .002.
* The text is poured across pages in layout order, so a page's neighbors are the text's next stretch; the generator's own paragraph and page breaks are not used (own-lines beside keeps its line breaks).
* The gate step ran as two units of four workers each, eight processes against the limit of four. Results do not depend on the process count.
* 20 texts of one generator under one default setting. It does not say another generator, or a self-citation with phrase memory, would behave the same. Scaled bars proved lenient in T719 and T720 (Bibles clear them). Exploratory.

