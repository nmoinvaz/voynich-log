**No. Every deciding arm stays under .20 on T580 B (.111 to .149, against .132 for plain mdl blind).** Solving on sure words and blanking doubtful units do nothing for T580. T535 edges up from .073 to .093-.119, still far from reading.

- **The sure words are still dirty.** Under 6 mdl runs, 89% of T580's word tokens are sure, but the words an arm fits on are split right only .73 to .75 of the time. Runs that differ only by segmenter seed share most mistakes.
- **A clean subset can read, but the search does not find it reliably.** The oracle arm fits on rightly split words only (.69 to .72 of tokens). Of its 6 seeds on T580 and T535, 3 reach the ceiling (.585, .604, .583, or .96 to .99 of the fitting words), 1 is partial (.279) and 2 fail (.129, .080). The 3 good keys score -1.8 to -1.9 and the 3 others -3.0 to -3.1. That points to the search rather than the letter model, but it was not tested.
- **Favored (.60) was out of reach as set.** With mdl splits and one key lookup, the best possible key in the deciding arms reads .54 to .58 of T580. Partial (.30) was reachable.
- **Naibbe** is split .94 right by mdl and reads .912 already. The arms cost about a point (medians .898 to .900).

Departures from the issue:

- Sure means identical under the 6 mdl runs, without `closer` (plan.md, amendment 1).
- The oracle arm is added and decides nothing.
- The solver already treats any negative id as an unknown letter, so its only change is a header comment. The byte-identical control therefore shows a faithful rebuild, not a tested code change.
- The first arms run exited 1 after 50 rows (`arms_failed.log`). The runner's reference jobs crashed on an empty arm name before calling the solver. No solve exited non-zero. The fix is 30529d4 and only the 16 missing rows were run again.
