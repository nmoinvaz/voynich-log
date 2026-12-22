# T982 plan: replay T328

Written and pushed before any replay run.

## Scope

Full replay, both transcriptions, no subset. One `z` call on the 732 ZL gap pairs
took 0.10 s (its value was not printed). A run holds about 400 such calls, so
under 2 minutes each, far below 1 hour.

## Commands

From the worktree root (origin/main at 7226a2f8), one process, `nice -n 10`,
time cap 1800 s each. The script and its imports are unchanged since 4026892.
Its arguments are REPO BIBLES WORK DL TRANSCRIPTION OUT; its own seed is 328.

    R=~/Source/voynich-research; DL=~/Source/voynich-log/dl
    W=/private/tmp/claude-501/t982_work; O=results/t982
    python -I -B scripts/t328_gap_junction.py $R $DL/bible $W $DL \
        voynich_20261028/data/ZL3b-n.txt $O/t328.md > $O/t328.log 2>&1
    python -I -B scripts/t328_gap_junction.py $R $DL/bible $W $DL \
        voynich_20261028/data/IT2a-n.txt $O/t328_it2a.md > $O/t328_it2a.log 2>&1

`python` is `uv run -q --no-project --with numpy python` (3.14.7). Exit codes go
to `$O/t328_done.txt`.

## Inputs (research checkout 816e49d8, files last changed 57be53be)

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## Comparison

`cmp` of the two `.md` and two `.log` files and `done.txt` against
`results/t328*`, then every number in F337 against the replayed values. Verdict
by the issue's rule.
