# T1039 · Does the Bible markup audit reproduce?

**Supported.** The independent reader and control calculations reproduce
every [registered comparison](checks.csv). The new calls are false positives
on shuffled lengths and recoveries on planted data. None crosses a control
pass threshold.

| Language | Legacy words | XML words | Markup counted by each legacy reader |
|---|---:|---:|---:|
| Dutch | 729,651 | 729,275 | 376 |
| Italian | 679,735 | 679,663 | 72 |

Both readers use the same word rule, so one independent word count per
language checks both. A Dutch superscript leaks its element and attribute
names. In Italian the old reader takes a self-closing verse as the start
of a passage through the next closing tag. It then counts the next opening
tag as text. [Inputs and SHA256](inputs.csv) · [Synthetic examples](gate.csv)

## Which controls changed

| Measure | Unchanged languages | Affected raw | Affected XML | Combined raw | Combined XML | Bar |
|---|---:|---:|---:|---:|---:|---:|
| T859 false supported / 1,900 | 4 | 0 | 1 | 4 | 5 | ≤57 |
| T859 false reversed / 1,900 | 4 | 0 | 1 | 4 | 5 | ≤57 |
| T865 recovered / 1,000 | 863 | 97 | 100 | 960 | 963 | ≥900 |

All affected raw permutation coefficients match the stored rows to six
decimals, with identical calls. The additional positive call is
[Dutch A 2 copy 2](scr_Dutch_xml.csv). The negative call is
[Italian B 3 copy 7](scr_Italian_xml.csv). Both use zero-based indices.
Only Italian B 0 entered the affected plant sample.

| Italian B 0 copy | Raw | XML |
|---:|---|---|
| 65 | missed | found |
| 75 | missed | found |
| 89 | missed | found |

[Raw plants](copies_raw.csv) · [Parsed plants](copies_xml.csv) ·
[Combined counts](combined.csv)

| Dutch stretch | Raw | XML |
|---|---:|---:|
| T848 B 2, rho | −.354530 | −.360135 |
| T859 A 2, partial rho | −.018898 | −.030945 |
| T865 A 3, delta | −.126378 | −.123298 |

[Point estimates](points.csv) are within .0005 of both published sides
of each comparison. The recount checks these named stretches. It does
not search for a new largest change.

## Unstated steps

I count six plan defects. The T884 directions rely on the following
implementation choices without spelling them out.

| Step | Convention used for the recount | Source of convention |
|---|---|---|
| Old tokenization | Match a verse opening through the next closing tag, unescape HTML, lowercase, take Unicode word runs excluding digits and underscores. Reset context at the first token of each nonempty verse. | T848 bible_words and T859 bible_tokens |
| Sample | Start at the floor of each fraction of the whole word count. Fractions are .05, .25, .45, .65 and .85. A has 11,200 words and B has 23,000. Force a start at each cut. | T848 and T859 stretches |
| Brevity | Correlate midranks of type count and character length for types appearing at least three times. | T848 types and control calculation |
| Conditional information | Use types seen at least five times, sorted by descending count then spelling. For each occurrence take minus log base two of the leave-one-out pair count plus the word fraction, divided inside the logarithm by the context count. Average per type. Use partial rank correlation of length and information controlling for unigram surprisal. | T859 Cell and partial |
| Permutations | Seed PCG64 with the first 64 bits from Random on the task and colon-separated draw label. Shuffle lengths once per copy, then permute the resulting vector for the plus-one tail. Use the observed sign, tolerance 1e−12 and p ≤ .0025. | T859 nrng, cmd_controls and test |
| Alternation plant | Center token ranks of word counts, split pages at 400 tokens and omit pairs across pages or verses. Center adjacent products by their within-page expectation. Select ten sorted stretches with Random on 865:plantpick. Reorder each page by uniform keys for the null and by normal draws shifted in alternating directions for the plant. | T865 Cell, cmd_controls and calibrate |

For the permutation tail, stop at the 25th exceedance. At that point
the smallest possible final p is 26/10,001, already above the bar.
Each copy has its own seed. This preserves the call and saves time.
The saved rows give the number of null draws actually needed.

For the plant, take the sample SD of 2,000 null draws. Target the negative
of twice that SD plus the larger of .05 and 2.8070337683438042 times the SD.
Use 30 fixed normal samples and 24 bisections. A recovery needs delta at
most −.05 and strictly below the fifth smallest null. The scaled ranks
and rescaled normal keys preserve order. [Raw calibration](plant_raw.csv)
and [XML calibration](plant_xml.csv) give both fitted strengths.

## Independence and replay

T866 and T1017 exposed me to the earlier T848 and T859 parsers while
checking manuscript separators. I committed the [plan](plan.md) and XML
toy at `13e04d96` before inspecting the delegated details for this recount.
I used no imports or execution of T884, T848, T859 or T865. The PCG64
implementation uses T1010 as a reference for seed expansion. I checked the
normal sampler against [NumPy's distribution algorithm](https://github.com/numpy/numpy/blob/main/numpy/random/src/distributions/distributions.c)
and generated its strip widths by integration. Only standard-library
Python runs here.

As agreed with the coordinator for #642, the unchanged languages come from T859 and T865
`controls_part*of4.csv`. Those draws are shared evidence. This review
recomputes the affected draws only. It does not test the other languages
for overlooked markup.

From the worktree root set `DATA` to the local download directory. The
reader looks in `bible/` then `bible-corpus/bibles/` for the two XML files.

```sh
nice -n 10 python3 -I -B scripts/t1039_recount.py gate
nice -n 10 python3 -I -B scripts/t1039_recount.py all
nice -n 10 python3 -I -B scripts/t1039_recount.py all --verify
```

The separate `scramble`, `plant` and `report` runs and their verification
passes matched every generated CSV byte for byte. The toy rejects a deliberate element-name
leak with exit status 1.

```sh
nice -n 10 python3 -I -B scripts/t1039_recount.py --mutate
```
