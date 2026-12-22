# T882 · One glyph among short second words

Issue #485 follows T697 and T168. The mean length dip at word two does not determine how often
short second words are single glyphs. Test each of ZL3b-n and IT2a-n on T442 numeric P lines
with the ZL A/B page map. Both drawing marks and commas split words. Require at least seven
tokens with every word matching [a-z]+. Count glyphs by T409, including benches as single glyphs.

Discard first and last words. Short means one or two glyphs. Keep lines with word two short and
at least one more short interior word. The other word may have either short length, regardless
of word two's length. Given the positions of n short words and k single glyphs among them, exchange
one- and two-glyph labels uniformly within each line. X counts lines where word two has one glyph.
Sum independent Bernoulli probabilities k/n for the expectation and convolve for the exact inclusive
upper tail. A reading is positive at p <= .05. Both positive means supported, neither refuted at
gated strength, one undecided. Show rates and expectation. Repeat without commas and drawing gaps
as a sensitivity. No inference about function or segmentation.

## Gate before scoring

Check the pilot SHA256 of the UTF-8 representation of sorted ((page, number), 1, n-1, k) tuples.
These margins were frozen before an observed comparison.

| Reading | Lines | Single glyphs | SHA256 |
|---|---:|---:|---|
| ZL3b | 235 | 172 | 6a8316f2a57a5a2b01195b1865c3cbfc8f4080d61011a63acc24fdf5e6fe8248 |
| IT2a | 173 | 68 | 7051828c5685092656eabbded3df4fb3714145e6e468a2e2846dea394ef97f35 |

Exhaust a small example. Check bench glyphs, unreadable tokens, the seven-word minimum, both gap
signs, edge exclusion and a deliberate position error. Stop on a fixture failure. Random(882), ZL
then IT, integer sampling from the exact distribution with planted weights multiplied by 2^X.

| Arm | Exact call probability | Required calls in 200 per file |
|---|---:|---:|
| Uniform | <=.05 | <=16 |
| Twice the odds | >=.80 | >=160 |

Failure of any bound means untestable. Commit all gate files before measuring either position.
