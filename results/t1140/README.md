# T1140: replay of T451

**Supported.** Every number T451's script produces reproduces exactly. `controls.md`, `t451.md` and
`run.log` are byte-identical to `results/t451/`. The outcome is again control-failed (C1 stars), so no
Voynich label was scored.

One claim in the text is wrong, although it replays: the star sources do have two-word names. The
script drops them.

## Disagreement: two-word star names are dropped

`scripts/t451_label_names.py:44` keeps a row only if `p[2] == "HR"`, where `p` is the line split on
spaces. That holds only for one-word names. All 21 multi-word `HR` names approved by 2017-09-05 are
dropped, among them Cor Caroli, Deneb Algedi, Kaus Australis and Rigil Kentaurus.

These statements are therefore false:

* `results/t451/REPORT.md:14` and `results/t451/sources.md:20`: "285 names, all one word". The source
  has 306 such names, 21 with two words.
* `results/t451/REPORT.md:51` and `findings.csv:548` (F547): "0 of 285" two-word star names, and the
  sources having "almost no two-word names". For stars it is 21 of 306 (6.9%).

The outcome does not change. Post hoc, with all 306 names, heavy abbreviation shortens star names by
17.21% (logged 17.3%), still short of the 20% of C1. No Voynich label was scored.

## Compared

| Number (REPORT.md, F547, sources.md) | Logged | Replayed | Match |
|---|---|---|---|
| Plant names | 90 | 90 | yes |
| Plant names with 2+ words | 2 (Elleborus albus, niger) | 2 (same) | yes |
| Star names | 285 | 285 | yes (parser output) |
| Star names with 2+ words | 0 | 0 | yes as parser output; source has 21 |
| Macer / Hortulus headings | 77 / 23 | 77 / 23 | yes |
| C1 plants, mean signs plain to heavy | 7.47 to 5.53, -25.9% | 7.47 to 5.53, -25.9% | yes |
| C1 stars, mean signs plain to heavy | 6.68 to 5.53, -17.3% | 6.68 to 5.53, -17.3% | yes |
| Light abbreviation, plants / stars | -6.0% / -1.8% | -5.97% / -1.84% | yes |
| Light mean signs, plants / stars | 7.02 / 6.56 | 7.02 / 6.56 | yes |
| C2, A text vs plain Bible | .778 vs .351, +.428 | .778 vs .351, +.428 | yes |
| C3, Bible heavy minus plain | +.120 | +.120 (.471 - .351) | yes |
| C4 plants (n = 92) | .437 to .939 | .437 to .939 | yes |
| C4 stars (n = 285) | .192 to .947 | .192 to .947 | yes |
| C5 Ls labels, ZL / IT2a | 74 / 76 | 74 / 76 | yes |
| Outcome | control-failed | control-failed | yes |

Not replayed: the "about 14%" two-word Voynich labels, which REPORT.md and F547 quote from T435.

## Commands

From `~/Source/voynich-research` (816e49d8). `$WT` is this worktree. `$DL` is described below.

    nice -n 10 uv run -q --no-project --with numpy python -I -B -u \
      $WT/scripts/t451_label_names.py . $DL/bible $WT/scripts $DL $WT/results/t1140/replay
    # exit 0; stdout saved as replay/run.log

    nice -n 10 uv run -q --no-project --with numpy python -I -B \
      $WT/scripts/t1140_check.py $WT/scripts $DL
    # exit 0; stdout saved as replay/check.log

Then `cmp results/t451/F results/t1140/replay/F` for `controls.md`, `t451.md`, `run.log`: no difference.

No script was patched. No subset. The solver is not used.

## Inputs

`$DL` is a scratch folder of symlinks to `~/Source/voynich-log/dl` plus the two T451 folders below.
They were never copied into the ledger's `dl`, so they were fetched again from the URLs in
`results/t451/sources.md`. All three sha256 equal the logged values. They are not committed.

| File | sha256 |
|---|---|
| `t451_plants/macer.json` | f6f50cf911530149d38a9b432d1376c1b576248c224763ee8da5c1a7679d0793 |
| `t451_plants/hortulus.json` | a407caf432a5c435757bb82aec2d72c2ac95427584885199a232705b95e34581 |
| `t451_stars/IAU-CSN.txt` | 84fac0c90f1b19abc491c2793469e0caa7b003ad1bc93a790ca41147010d0eb0 |
