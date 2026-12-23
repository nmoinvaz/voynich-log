# T1186 · Replay of T789

[Issue 789](https://github.com/nmoinvaz/voynich-log/issues/789). The issue fixes the rule.

## Commands

From the worktree root:

```sh
REPO=$HOME/Source/voynich-research
DATA=$HOME/Source/voynich-log/dl
nice -n 10 python3.14 -I -B scripts/t1186_run.py "$REPO" "$DATA/bible" scripts "$DATA"
nice -n 10 python3.14 -I -B scripts/t1186_run.py "$REPO" "$DATA/bible" scripts "$DATA" pair     # must stop
nice -n 10 python3.14 -I -B scripts/t1186_run.py "$REPO" "$DATA/bible" scripts "$DATA" archive  # must stop
```

One process at a time.

## Wrapper

`scripts/t1186_run.py` imports `scripts/t789_pairs.py` unchanged and sets its output folder to
`results/t1186/replay/`. The arguments keep their positions. No other change and no patched copy.
T789's README names `python3`; the replay uses `python3.14 -I -B`, without numpy.

## Run time

One set of 10,000 null draws (ZL3b, 14 pairs) took 3.0 s. That step ran before this file was
committed and printed nothing. The full run needs 12 such sets plus the plants, under 5 minutes.
The whole scope runs. No subset.

## Compared

The six JSON files and `tables.md`, byte for byte. Every number in T789's README and in F880.
The two deliberate failures, `pair` and `archive`, must stop at their checks.
All outputs are under 100 kB, so they are committed and there is no `texts.sha256`.

## Drift and solver

The script calls no solver and does not import `t156_161.py`, so no drift value is involved.

## Earlier rerun

The issue says the ledger holds no replay of T789. T822 did rerun T789 on the original ZL3b
through its own wrapper (`results/t822/V0/t789/`, hashes in `results/t822/manifest.csv`).
This replay runs as filed.

## Inputs

Imported modules are unchanged since T789's result commit `a4ada8c8`:
`t782_plant`, `t328_gap_junction`, `vx`, `datatypes_screen`, `repeat_screen`, `slot_types`,
`song_check`, `chord_order`, `neume_test`. So are `results/t782/` and `results/t783/pairs.csv`.

The transliterations are outside git:

```text
bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc  dl/ivtff/ZL3b-n.txt
7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5  dl/ivtff/IT2a-n.txt
```
