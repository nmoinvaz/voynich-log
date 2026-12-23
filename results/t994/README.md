supported

# T994: replay of T404 (F428)

T404's script, run unchanged, reproduces every logged number. `t404.md` and `err.log` are byte-identical to the originals. `run.log` differs only in the original's trailing `exit 0` line.

## Command

From the worktree root, branch `runs/i597-t994`, one process at nice 10. Scope is the full script; 14.8 s wall.

```sh
nice -n 10 gtimeout 600 uv run -q --no-project --with numpy python -I -B scripts/t404_split_words.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible "$WORK" ~/Source/voynich-log/dl \
  results/t994/replay/t404.md > results/t994/replay/run.log 2> results/t994/replay/err.log
```

Exit code 0. `$WORK` is an empty scratch folder and stayed empty. No script was copied or patched.

## Inputs (SHA-256)

| File | SHA-256 |
|---|---|
| `voynich_20261028/data/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `voynich_20261028/data/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/bible/Latin.xml` | `5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31` |

## results/t404/t404.md

| Row | Value | Logged | Replayed | Match |
|---|---|---:|---:|---|
| Latin in the Voynich's lines | line breaks | 3311 | 3311 | yes |
| Latin in the Voynich's lines | joined | 0.0000 | 0.0000 | yes |
| Latin in the Voynich's lines | null | 0.0010 | 0.0010 | yes |
| Latin in the Voynich's lines | excess | -0.0010 | -0.0010 | yes |
| Latin in the Voynich's lines | z | -2.0 | -2.0 | yes |
| Latin, 10% of line ends split | line breaks | 3311 | 3311 | yes |
| Latin, 10% of line ends split | joined | 0.0489 | 0.0489 | yes |
| Latin, 10% of line ends split | null | 0.0014 | 0.0014 | yes |
| Latin, 10% of line ends split | excess | +0.0475 | +0.0475 | yes |
| Latin, 10% of line ends split | z | 71.2 | 71.2 | yes |
| Voynich ZL A+B | line breaks | 3311 | 3311 | yes |
| Voynich ZL A+B | joined | 0.0079 | 0.0079 | yes |
| Voynich ZL A+B | null | 0.0081 | 0.0081 | yes |
| Voynich ZL A+B | excess | -0.0002 | -0.0002 | yes |
| Voynich ZL A+B | z | -0.1 | -0.1 | yes |
| Voynich ZL A | line breaks | 1323 | 1323 | yes |
| Voynich ZL A | joined | 0.0045 | 0.0045 | yes |
| Voynich ZL A | null | 0.0051 | 0.0051 | yes |
| Voynich ZL A | excess | -0.0006 | -0.0006 | yes |
| Voynich ZL A | z | -0.3 | -0.3 | yes |
| Voynich ZL B | line breaks | 1988 | 1988 | yes |
| Voynich ZL B | joined | 0.0055 | 0.0055 | yes |
| Voynich ZL B | null | 0.0065 | 0.0065 | yes |
| Voynich ZL B | excess | -0.0010 | -0.0010 | yes |
| Voynich ZL B | z | -0.6 | -0.6 | yes |
| Voynich IT A+B | line breaks | 3277 | 3277 | yes |
| Voynich IT A+B | joined | 0.0058 | 0.0058 | yes |
| Voynich IT A+B | null | 0.0063 | 0.0063 | yes |
| Voynich IT A+B | excess | -0.0005 | -0.0005 | yes |
| Voynich IT A+B | z | -0.4 | -0.4 | yes |
| Voynich IT A | line breaks | 1304 | 1304 | yes |
| Voynich IT A | joined | 0.0031 | 0.0031 | yes |
| Voynich IT A | null | 0.0052 | 0.0052 | yes |
| Voynich IT A | excess | -0.0022 | -0.0022 | yes |
| Voynich IT A | z | -1.2 | -1.2 | yes |
| Voynich IT B | line breaks | 1973 | 1973 | yes |
| Voynich IT B | joined | 0.0025 | 0.0025 | yes |
| Voynich IT B | null | 0.0046 | 0.0046 | yes |
| Voynich IT B | excess | -0.0021 | -0.0021 | yes |
| Voynich IT B | z | -1.5 | -1.5 | yes |

The `err.log` z values and the closing line ("Controls: pass. Verdict: no split words.") also match.

## Findings row F428

| F428 value | Logged | Replayed | Match |
|---|---:|---:|---|
| ZL joined / null | .0079 / .0081 | .0079 / .0081 | yes |
| IT2a joined / null | .0058 / .0063 | .0058 / .0063 | yes |
| ZL z | -0.1 | -0.1 | yes |
| IT2a z | -0.4 | -0.4 | yes |
| A and B z range | -0.3 to -1.5 | -0.3 to -1.5 | yes |
| split Latin joined / null | .0489 / .0014 | .0489 / .0014 | yes |
| split Latin z | 71.2 (claim: 71) | 71.2 | yes |
| plain Latin z | -2.0 | -2.0 | yes |
| control: plain Latin abs(z) < 3 | pass | pass | yes |
| control: split Latin z >= 5 | pass | pass | yes |
| verdict | no split words | no split words | yes |

## Disagreements with the text

None among the computed numbers. F428's "a habit of about 1% would show" is not computed by the script, which plants splits at 10% only. It is an extrapolation, and the replay does not test it.
