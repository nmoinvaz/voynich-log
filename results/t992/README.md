# T992: replay of T395

**supported.** The unchanged script gives output byte-identical to the logged `t395.md` and `run.log`,
so every number in them reproduces. Two roundings and one sentence in findings row F418 do not match that output.

Full replay, no subset (plan.md, committed before the run). One process at nice -n 10, 19 s. Seed 395 (the script's own).
Research checkout at 816e49d8; Bible corpus in `~/Source/voynich-log/dl/bible`.

## Commands

Run from the worktree root.

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t395_slot_columns.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t992_work \
      ~/Source/voynich-log/dl results/t992/replay/t395.md > results/t992/replay/run.log          # exit 0

    cmp results/t992/replay/t395.md results/t395/t395.md    # exit 0
    cmp results/t992/replay/run.log results/t395/run.log    # exit 0 (after appending "exit 0")

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t992_t395_slot_columns.py \
      (same first four arguments) results/t992/replay/t395_6dp.md                                # exit 0

| File | SHA-256 (same for the logged and replayed file) |
|---|---|
| t395.md | c5f5c3363e6ce7cff1d3acf7869bcf0733ca6452b33283ac652a5678c1774acb |
| run.log | 07d1d62d347afbec6490d19458be65bbedda5689d177155f4f9ab17db4b0d890 |

`scripts/t992_t395_slot_columns.py` is a sed copy of the old script that prints 6 decimals instead of 3
(`s/:\.3f}/:.6f}/g`). It was added after the replay, only to settle the roundings below.

## t395.md

| Compared | Logged | Replayed | Match |
|---|---|---|---|
| Coverage ZL A, ZL B, IT A, IT B, Timm | 92.4, 95.8, 92.3, 95.9, 96.4% | same | yes |
| D, four Voynich cells | .071, .112, .071, .111 | same | yes |
| S, four Voynich cells | .685, .558, .689, .559 | same | yes |
| D, independent columns | .000, -.000, .001, -.000 | same | yes |
| S, independent columns | .992, .994, 1.005, .995 | same | yes |
| D, Timm, Korean, Latin, Italian | .071, .135, .140, .116 | same | yes |
| S, Timm, Korean, Latin, Italian | .586, .310, .274, .302 | same | yes |
| Tokens, entropies, TC (12 rows) | as filed | same | yes (bytes) |
| Pair table (30 values) | as filed | same | yes (bytes) |
| Calibration | pass | pass | yes |
| Verdict | bound, as in spelling | same | yes |

## Findings row F418 (findings.csv line 419)

| Claim | Logged | Replayed | Match |
|---|---|---|---|
| Tokens that conform | 92-96% | 92.3-95.9% | yes |
| Tokens that do not conform | 4-8% | 4.1-7.7% | yes |
| D in A; in B | .071; .111-.112 | .071, .071; .111, .112 | yes |
| D, free columns | .000, within .001 of 0 | -.0004 to .0008 | yes |
| S, independent columns | .99-1.01 | .992 to 1.0047 | no: top rounds to 1.00 |
| Phonetic slot scripts D | .116-.140 (.135, .140, .116) | .116-.140 | yes |
| Word types used | 56-69% (S .685/.558/.689/.559) | 56-69% | yes |
| Timm D, S | .071, .586 (.59) | .071, .586 | yes |
| Crust prefix-core, ZL A, B | .22/.26 (.221/.260) | .2206/.2595 | yes |
| Crust prefix-crust suffix, ZL A, B | .036/.044 | .036/.044 | yes |
| Timm mantle prefix-core | .37 | .3699 | yes |
| Timm mantle suffix-crust suffix | .28 | .2753 | yes |
| Timm crust prefix-core | .10 | .0946 | no: rounds to .09 |
| "The tightest tie is the crust prefix with the core" | A and B | A only | no for B |
| Calibration gate | pass | pass | yes |

## Where the text disagrees

- F418, "tightest tie": in ZL B the mantle prefix-core pair (.311, t395.md line 30) is above crust prefix-core
  (.260, line 26). The sentence holds for ZL A only. The same numbers are in the filed t395.md.
- F418, Timm crust prefix-core .10: the value is .094642 (t395.md line 26 shows .095). .10 rounds an already rounded number.
- F418, S .99-1.01 for independent columns: the largest is 1.004719 (t395.md shows 1.005). Same double rounding.
- None of the three touches the rule's inputs (D and S per cell) or the verdict.
- The pair table is computed for ZL only, so the pair claims have no IT2a check.
- "qo- with k/t" glosses the crust prefix-core pair. The script does not break the pair down by glyph, so it was not checked.
