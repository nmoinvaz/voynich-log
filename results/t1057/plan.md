# T1057: replay of T438 (written before any replay output)

Scope: the whole of T438, every table in results/t438/t438.md and the numbers in F493. No subset.

Script: `scripts/t438_vowel_length.py`, unchanged, with its own seed (4380) and no patched copy.
Its imports are unchanged since the T438 results commit fe75bfef. No multiprocessing, no third-party packages.

Command, from the worktree root:

```sh
nice -n 10 gtimeout 3600 uv run -q --no-project python -I -B scripts/t438_vowel_length.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t1057_work \
  ~/Source/voynich-log/dl results/t1057/replay/t438.md
```

Arguments are REPO BIBLES WORK DL OUT.md, as the script's usage line states. The result file and tasks row
record no command line, so the paths are the fleet's usual ones.

Inputs: research checkout 816e49d8 (ZL3b-n.txt, IT2a-n.txt); dl/bible Finnish, Estonian-PART, Czech, Slovak, Hungarian.

Timing on one small step (load and pour Finnish, one share without interval, values not printed):
1.4 s and 0.8 s for 101 mutual-information passes. The full run is about 40,000 passes, so about 5 to 15
minutes of one process on this loaded Mac. Cap: 1 hour.

Check: `cmp` of the replayed file with results/t438/t438.md. If they differ, compare number by number.
Verdict by the issue's rule.
