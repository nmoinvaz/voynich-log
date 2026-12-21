## T430: does the junction act on pen strokes?

### Controls (synthetic pairs, ZL size and strength)

| Partition | Kind | Runs with p < .005 | Median S | Pass |
|---|---|---:|---:|---|
| pen strokes | class-led | 0/10 | 0.20 | no |
| pen strokes | identity-led | 0/10 | 0.11 | yes |
| Stolfi classes | class-led | 0/10 | 0.51 | no |
| Stolfi classes | identity-led | 0/10 | 0.26 | yes |

Controls FAILED.

### Voynich

| Partition | Transcription | Pairs | Glyph excess MI (nats) | S (class share) | Random median | Random 99.5th | p |
|---|---|---:|---:|---:|---:|---:|---:|
| pen strokes | ZL | 29,183 | 0.1384 | 0.299 | 0.068 | 0.367 | 0.0290 |
| pen strokes | IT2a | 28,868 | 0.1279 | 0.339 | 0.063 | 0.418 | 0.0190 |
| Stolfi classes | ZL | 29,183 | 0.1384 | 0.532 | 0.271 | 0.655 | 0.0400 |
| Stolfi classes | IT2a | 28,868 | 0.1279 | 0.555 | 0.274 | 0.658 | 0.0440 |

- pen strokes: Verdict: control-failed
- Stolfi classes: Verdict: control-failed

### Exploratory: best 3 classes by greedy merging (ZL)

- ends: y d | n r s m k t | l o e a
- starts: o ch sh y cth ckh cph e | q d l k s t r p f | a
