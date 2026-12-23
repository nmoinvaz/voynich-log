# T1373 · Paragraph initials

**Recount supported.** All deciding values agree with T154 to the last
printed digit. No transform passes the decoration test. F150 remains
**refuted**. The p/f share falls from the first word to the rest of the
first line and again on later lines in both layouts. This supports the
descriptive F151 pattern without assigning a function to the glyphs.

| Comparison | Passed | Failed |
|---|---:|---:|
| Current report, including the Latin call | 78 | 0 |
| Findings and recurrence ordering | 23 | 0 |
| Superseded report, diagnostic only | 78 | 0 |

[Checks by value and source line](checks.csv) · [Blind and both reviewed readings](readings.csv) ·
[All unstated steps and effects](unstated.csv) · [Frozen plan](plan.md)

## Evidence

The ordinary rate counts tokens seen at least twice in a layout's lookup
pool. A transformed word needs one match there. The positive control adds
a marker to Latin block openings, then removes it. The comparison removes
the first letter from ordinary words of at least two letters.

| Layout or control | Change | Title hits | Title rate | Comparison hits | Comparison rate | Ordinary | Upper-tail p |
|---|---|---:|---:|---:|---:|---:|---:|
| Latin | Remove marker | 1350/1500 | 90.0% | 4477/58327 | 7.7% | 90.3% | 0¹ |
| A | Drop p/f | 56/92 | 60.9% | 49/61 | 80.3% | 80.6% | 1 |
| A | p/f to t/k | 34/92 | 37.0% | 33/61 | 54.1% | 80.6% | .99 |
| A | p/f to k/t | 28/92 | 30.4% | 30/61 | 49.2% | 80.6% | .99 |
| A | Drop t/k | 61/97 | 62.9% | 480/610 | 78.7% | 80.6% | 1 |
| B | Drop p/f | 185/270 | 68.5% | 141/158 | 89.2% | 86.7% | 1 |
| B | p/f to t/k | 61/270 | 22.6% | 90/158 | 57.0% | 86.7% | 1 |
| B | p/f to k/t | 68/270 | 25.2% | 87/158 | 55.1% | 86.7% | 1 |
| B | Drop t/k | 97/137 | 70.8% | 715/1025 | 69.8% | 86.7% | .44 |

¹ The Latin tail is positive. Integer summation followed by floating-point
division underflows to zero. The printed values use two significant digits.
See [counts](keep.csv) and [unrounded manuscript p values](keep_audit.csv).

The Latin control passed before manuscript scoring. The decoration rule
requires a title rate within ten percentage points of ordinary and above
the comparison group at one-sided Fisher p < .01. Even the smallest
shortfall is 15.89 points, for B after dropping t/k. This is the one
comparison where the title rate exceeds the comparison rate.

| Layout | First word | Rest of first line | Later lines |
|---|---:|---:|---:|
| A | 100/234 (42.7%) | 241/1656 (14.6%) | 54/9304 (0.6%) |
| B | 280/478 (58.6%) | 705/4280 (16.5%) | 208/18238 (1.1%) |

| First word recurs | Unchanged | Drop | p/f to t/k |
|---|---:|---:|---:|
| Herbal A | 1/95 (1.1%) | 14/95 (14.7%) | 3/95 (3.2%) |
| Dioscorides | 502/834 (60.2%) | — | — |

## Unstated steps and wording differences

Line references use base `f04365f227d76f25e72aba53a54cd59a5f154ab1`.
The following table summarizes [the full record](unstated.csv).

| Source | Reviewed convention and effect |
|---|---|
| `scripts/t130_133.py:13–21` | Only `@` or `<%>` marks a start. Commas split words. The reader splits at `<->` and removes `<~>` without splitting. This joins six pairs on f34r. |
| `tasks.csv:155`, `scripts/t154_initials.py:43–47` | “Not paragraph-first” understates the exclusion. T154 omits **every line opener**. Holding tested words fixed, excluding only paragraph openers raises the B p/f to t/k title rate from 22.6% to 32.2%. [All lookup comparisons](keep_lookup.csv). |
| `results/t154.md:15,39`, `scripts/t154_initials.py:46–56` | “Mid-line” includes line endings. Transforms require at least two glyphs. The singleton k at f5v.1 is a paragraph start but cannot enter the t/k test. |
| `results/t154.md:51–56`, `scripts/song_check.py:22`, `scripts/t154_initials.py:79–84` | “Containing p or f” counts standalone glyph units. Counting their letters in compound glyphs too would raise the A first-line remainder from 241 to 324 hits. |
| `results/t154.md:5–8`, `scripts/t154_initials.py:30–38` | Blocks have 40 words. The comparison excludes one-letter words. The baseline includes them. The code uses a strict lower floor for Latin. Both that floor and the stated band pass. |
| `results/t154.md:29–31`, `scripts/t154_initials.py:65–71` | “Dropping the tall glyph” deletes the first glyph from **every title**, including 12 without an initial plain p/f/t/k. A match may also use a transformed tall-initial body word. |
| `results/t154.md:32`, `findings.csv:151`, `scripts/t153_odd.py:43–51` | The Dioscorides “pages” are chapter slices. Each first Greek token serves as the title. Four later prefaces remain. Removing them gives 499/830. The procedure does not identify plant names. |
| `findings.csv:151–152` | F150 tests decoration. F151 reports a position pattern. Only F150 carries a refuted verdict. |

Two page matches depend on transforming body words. At f28r.1 and f28r.3,
the two forms agree after removing their different tall initials. At
f8v.1 the first two tokens are unreadable. The retained opener starts with
a plain s. Removing it and the initial k of a word at f8v.14 produces a
match. Requiring tall initials on titles loses f8v and gains f35r with
no net change. See `ZL3b-n.txt:392,406,1161,1163,1458,1468`.

## Independence and loader history

I did not write T154. No original script or dependency was imported or
run for this recount. Plan `1588e439` was pushed before counting.
The blind code and fixtures are in `1cc5f907`. The [blind results](blind.csv)
were committed at `00981aa5` before inspecting the code or superseded run.
The provisional comparison selected interior positions only and used a
broader lookup. The provisional Greek sample omitted every preface and
kept accents. The blind pass differs on 47 printed fields, including
repeated baselines. The reviewed pass uses the source conventions.

**Keeping brace letters is the deciding reading.** It gives the current
`results/t154.md` and both findings. Deleting those letters reproduces
`results/t154_before_ligature_fix.md`. This agrees with
`results/t796/README.md:3,9`. The two readings differ on 50 printed
fields. Both give the same decisions. [Side-by-side values](readings.csv)
include the unchanged control results and [earlier counts](discard.csv).

## Reproduction

Use the repository root and a 3.10 interpreter with only its standard
library. Run serially at niceness 10. [Input digests](inputs.csv) identify
the local files.

```text
~/Source/voynich-log/dl/
├── bible/Latin.xml
├── dioscorides/dioscorides.xml
└── ivtff/ZL3b-n.txt
```

Set `PY` to the interpreter path. Use a fresh output directory for each
pass. The final stage reads the two published reports and finding rows
from the checkout. A p row in the count files holds the first and
comparison hit counts in its last two columns.

```sh
set -e
data=~/Source/voynich-log/dl
for file in scripts/t1373_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1373/$pass
    for stage in blind review checks
    do
        nice -n 10 "$PY" -I -S -B "scripts/t1373_$stage.py" "$data" "$out"
    done
    for file in "$out"/*.csv
    do
        cmp "$file" "results/t1373/${file##*/}"
    done
done
```

The fixtures passed and each mutation exited 1. Two complete serial runs
reproduced all ten generated CSVs byte for byte. The unstated-steps table
is a manual source audit.
