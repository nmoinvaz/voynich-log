# T1597: recount of T123 (issue #1200)

**Refuted on the barline definition; T123's "undecided" call stands.** The T117 row says lyric coupling is measured across `|` in the text. The code takes its barlines from the Volpiano melody (3, 4, 5). Under the code's barlines every logged value reproduces. Under the stated `|`, all three pair counts fail and antiphons keep 70%, not 234%.

| Genre | Value | Logged | Stated `\|` (judged) | Volpiano barlines (code) |
|---|---|---:|---:|---:|
| hymn | chants | 85 | 85 | 85 |
| hymn | barline pairs | 7 | **9** | 7 |
| hymn | kept | n/a | n/a | n/a |
| antiphon | chants | 6,965 | 6,965 | 6,965 |
| antiphon | barline pairs | 5,547 | **6,385** | 5,547 |
| antiphon | kept | 234% | **70%** | 234% |
| responsory | chants | 2,275 | 2,275 | 2,275 |
| responsory | barline pairs | 1,850 | **2,138** | 1,850 |
| responsory | kept | 180% | 188% | 180% |

Kept is the replay with the target's seeds. The judged antiphon value over 200 replicates is 73.4% (95% of replicates 56 to 101), against a bar of 234 ± 49.

F120's "antiphon and responsory lyrics keep 180 to 234% (no reset)" holds only under Volpiano barlines. Under `|`, antiphons reach the row's 80% bar in 24% of replicates.

## Which barline to judge

- For `|`: the T117 row states it, "full_text_manuscript (barlines |) for lyric word coupling across | vs none; volpiano for notes". The rule judges stated steps as stated.
- For Volpiano: `|` in Cantus text also sets off cues. In 2,934 of the 6,385 antiphon `|` pairs the second word is "euouae", a tone cue and not a word of the text. The T123 report and F120 do not name the barline source.
- Both readings are in checks.csv. The coordinator decides.

Example chants: `dl/cantus/csv/chant.csv:901` (antiphon, `|` before word 10, melody barline before word 11), `:930` (melody barline only), `:997` (`|` only). All differing chants are in barline_cases.csv: 1 hymn, 1,621 antiphons, 343 responsories. Word numbers there count from 0.

The same applies to T117, which T1571 recounts. Under `|`, its all-genre lyrics keep 89% over 12,806 pairs, not 132% over 11,069. F114 refutes at 60% or more, so it stands.

## Noise in the kept share

One subsample seed sets each logged share. The spread over 200 seed sets is wide.

| Reading | Genre | Target seeds | Mean | 95% of replicates |
|---|---|---:|---:|---:|
| code | antiphon | 234% | 260% | 191 to 372 |
| code | responsory | 180% | 208% | 115 to 463 |
| stated | antiphon | 70% | 73% | 56 to 101 |
| stated | responsory | 188% | 212% | 122 to 403 |

The responsory bar (± 274 or more) cannot fail. Only the exact replay pins that value.

## Post hoc, not deciding: words split at staff breaks

The reviewed parser ends a word at every staff or page break, including one inside a word (`j7--f`). Such a split can make the word counts agree by accident. 703 of the 6,965 aligned antiphons, 1 hymn and 11 responsories align this way (`dl/cantus/csv/chant.csv:901` is one).

Ignoring mid-word breaks and aligning again (t1597_posthoc.py):

| Genre | Chants | Pairs, Volpiano | Kept, Volpiano | Pairs, `\|` | Kept, `\|` |
|---|---:|---:|---:|---:|---:|
| hymn | 253 | 162 | n/a | 199 | n/a |
| antiphon | 12,054 | 9,889 | 162% | 11,190 | 157% |
| responsory | 8,295 | 7,442 | 224% | 7,752 | 236% |

Under both barlines antiphons and responsories stay above 80%, and hymns stay under 200 pairs. The call does not change. The antiphon 70% above depends on this parser.

## Unstated steps

Each takes the code's convention. Effects are antiphon values when the step alone is changed. "V" is the Volpiano reading (base 5,547 pairs, 234%); "T" is the `|` reading (base 6,385, 70%).

| Step | Code's convention | Blind pass | Effect when changed |
|---|---|---|---|
| Alignment | text word count equals melody word count | same | not toggled |
| Short chants | at least 8 words | no minimum | 1 word: V 6,414, 176%; T 7,369, 59% |
| Braces | `{...}` removed | letters kept | kept: V 5,471, 242%; T 6,300, 120% |
| `~` and `#` | replaced by a space | non-letters dropped | not toggled |
| Hyphen in text | joins the word | joins | split: no change in the three genres |
| Melody words | split at `---` and at every barline or break | split at `---` only | `---` only, T, no melody filter: 10,985, 191% |
| Within pairs | no melody mark of any kind | no `\|` | T without the melody filter: 87% |
| `\|` beside a staff or page break (T only) | code drops marked pairs from "bar" | counted | dropped: 5,424, 63% |
| Excess | MI less the mean of 5 shuffles (seeds 0-4) | same | replicates above |
| Equal sizes | within sampled to the across size (seed 1) | same | replicates above |
| n/a | under 200 across pairs | none | hymn share is negative or undefined |
| Genres | genre_h, genre_a, genre_r exactly | same | none |

## How independent

- plan.md was pushed at f7a1dc4e and the blind counts at f7975901, both before the code was opened.
- Not blind on alignment or the estimator: this runner had read t117_122.py in an earlier session, and a memory note on T119 gave `mx.retention`.
- The blind pass did not reproduce the counts: antiphon 14,329 chants, 12,438 pairs, 162%; responsory 9,790, 7,817, 190%; hymn 755, 169.
- Read after the blind push: t123_126.py, the first 110 lines of t117_122.py, mx.py, and the import-time lines of repeat_screen.py and datatypes_screen.py.
- Printed before that: the docstring of t123_126.py.
- t1597_recount.py reimplements the parser. t1597_cross.py then ran the reviewed `aligned` and `mx.retention`: same chants, words and marks, same table.

## Runs

- `sh scripts/t1597_run.sh <dl> <voynich-research> <work> <out>`, run twice more into scratch folders: both exit 0, and all seven outputs match results/t1597 byte for byte.
- Python 3.10.0 standard library, one process, below-normal priority. Solver at 73d38a1c, not used.
- No value depends on set order, so no hash-seed spread was run.
- The planted wrong pair count and share in checks.csv were both caught.
