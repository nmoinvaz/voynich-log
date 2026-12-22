# T935: does a page that has written chedy write chedy again, rather than shedy?

**Verdict: refuted.** A word's ch/sh, k/t or a/o choice does not measurably follow that word's
previous use on the page. D is +.0012 in ZL3b and +.0020 in IT2a, both under the .0025 bar. The
page does have a habit shared by all words.

Rule, gate and verdict words: issue #538 and `plan.md`. Script: `scripts/t935_same.py`.

## Main result

D is how much more a later use agrees with the same word's previous use than with another
word's use at the same remove, both measured against the word's rate in its section.

| reading | pairs | D | null sd | p | next-page D' | p' |
|---|---|---|---|---|---|---|
| ZL3b | 12,831 | +.00123 | .00172 | .241 | +.00050 | .308 |
| IT2a | 12,678 | +.00205 | .00175 | .128 | +.00047 | .322 |

The IT2a value is .00045 under the bar. D itself does not depend on the seed.

## Gate

All 12 rows passed (`gate.csv`). Of 200 copies, ZL3b / IT2a:

| copies | supported | explained | refuted |
|---|---|---|---|
| unplanted | 2 / 1 | 0 / 0 | 182 / 182 |
| word plant .1 | 200 / 199 | 0 / 1 | 0 / 0 |
| frame-block plant .4 | 0 / 0 | 200 / 200 | 0 / 0 |
| page-habit plant .2 | 2 / 10 | 1 / 0 | 139 / 145 |

Timm's generator reads supported (D +.0119). Naibbe reads refuted (D -.0018).

## What the refutation covers

In the pilot, run before filing, a planted 5% word memory read refuted in 6 and 11 of 200
copies. So a memory of that size or larger is unlikely. A smaller one is not ruled out.

A shared page habit leaks into D upward, so it cannot have caused this refutation.

## Beside (no verdict)

| arm | D ZL3b | D IT2a |
|---|---|---|
| ch/sh | +.0017 | -.0001 |
| k/t | +.0028 | +.0050 |
| a/o | +.0003 | +.0015 |
| Currier A | +.0058 | +.0086 |
| Currier B | +.0001 | +.0004 |
| neighbor edges both differ | -.0024 | -.0013 |
| neighbor edges either differs | +.0008 | +.0016 |
| page habit (another word) | +.0057 | +.0062 |

- The page habit is well above its shuffle (p .0001 in both). A later choice agrees with an
  earlier choice of another word on the page. The same word adds little to that.
- Currier A is higher than B (p .066 ZL3b, .012 IT2a, on 2,600 pairs). This was not a
  registered test and no fresh data exists to check it.
- Italian reads supported (D +.0063, p .0007) and Latin does not (D .0000, 1,469 pairs).

## Reproducing

    uv run --no-project --with numpy --python 3.14 python -I -B scripts/t935_same.py gate ~/Source/voynich-research
    uv run --no-project --with numpy --python 3.14 python -I -B scripts/t935_same.py run ~/Source/voynich-research
