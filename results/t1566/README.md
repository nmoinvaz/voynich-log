# T1566: recount of T045 (issue #1169)

## Verdict: supported

All 44 deciding checks pass under the reviewed code's conventions, with the
loader as it ran when T045 was logged (letters inside {...} deleted). Both calls
follow. Edge MI excess separates: Voynich A +.118 and B +.226, Timm +.019, below
all five languages (+.029 to +.147). Hapax share does not: Timm 11.6% lies inside
the languages' 3.5 to 18.0%.

| Text | Edge MI | Excess | Hapax % |
|---|---:|---:|---:|
| Voynich A | 0.144 | +0.118 | 19.9 |
| Voynich B | 0.238 | +0.226 | 16.1 |
| Timm | 0.031 | +0.019 | 11.6 |
| Latin | 0.039 | +0.030 | 18.0 |
| Italian | 0.091 | +0.078 | 10.0 |
| German | 0.086 | +0.074 | 7.5 |
| Finnish | 0.039 | +0.029 | 16.9 |
| Vietnamese | 0.192 | +0.147 | 3.5 |

The committed loader keeps the braced letters. It gives A edge MI .147, excess
+.119 and hapax 20.6%, B excess +.225 and hapax 16.4%. Four logged cells would
then miss at the last digit (A edge MI, both Voynich hapax shares, A's rounded
20%). Both calls still hold.

## What ran

Python 3.14, standard library, nice 10, under one minute each.

    python3.14 -I -B scripts/t1566_count.py results/t1566/blind.json    exit 0
    PYTHONHASHSEED=0 python3.14 -B -s scripts/t1566_check.py results/t1566    exit 0
    PYTHONHASHSEED=1 python3.14 -B -s scripts/t1566_check.py <scratch>    exit 0

checks.csv, variants.csv and values.json of the two check runs are byte-identical.
No value depends on set order. The Timm file is
voynich_phase6/data/timm_generated_text.txt. Vietnamese is dl/bible/Vietnamese.xml.

## Order of work

plan.md (9d420548) and the blind pass (20d5e5c0) were pushed before
t045_separators.py and vx.py were read. Before that, only their docstrings were
printed: the two-line one of t045_separators.py and the one of vx.py, which names
ZL paragraph lines, 60k Bible words and pseudo-pages. F207, which quotes T045
values under the ligature fix, was seen only after the blind pass.

The blind pass (blind.txt) did not match at the printed digits. It differed in
the steps listed in unstated.csv. It reached the same two calls.

The plan counted hapax share as draw-free. The code draws its five windows at
random, so it is draw-based. With the code's seeds every share matches to the
last digit, so the stricter tolerance decided nothing.

## Robustness (exploratory)

variants.csv changes one convention at a time. Timm's excess stays below every
language and its hapax share stays inside them in each. The narrowest gap is with
60,000 Bible words: Finnish +.021 against Timm +.019. The 5-shuffle sd of a mean
is under .001 for every text, so this gap is small but not draw noise.

Voynich A's hapax share (19.9%) lies above all five languages. Its five windows
overlap almost wholly, since A has 11,232 words.

## Text slips

- findings.csv:50 (F049): "as in languages (+0.029 to +0.147)". B's +0.226 is
  above that range.
- results/t045.md:1 and F049 do not say that pairs cross line ends, that Bibles
  are cut to 30,000 words, or that ch, sh and benched gallows are one glyph.
