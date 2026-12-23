# T1552: abbreviation signs inside words

Correction check, exploratory. No new hypothesis and no decoding. Fixed before any count or rerun.

## Question

`results/t641/plan.md:33-34` splits words at white space and punctuation and keeps alphabetic
abbreviation signs as letters. `scripts/t641_ordinary.py:28` splits at every character that is not
`isalpha()`, so private-use signs cut words. Does any logged call change with the signs kept?

## Switch

`scripts/t1552_ordinary.py` is a copy of `t641_ordinary.py` with one line changed: in `words`,
a character stays when `c.isalpha()` or its Unicode category is `Co`. Nothing else changes.
The line filter in `blocks` (a line needs an alphabetic character) stays as committed.

The T641 plan names no other abbreviation sign by code point. Other non-alphabetic break
characters are counted and reported, and stay breaks. A private-use code point may stand for a
punctuation mark in the source font; the switch keeps it too, as the task rule says.

## Sign table, committed before any rerun

`scripts/t1552_signs.py` reads every T652 candidate (all 36, the admitted 21 among them) through
`t663_lines.sources`, once with each splitter. `signs.csv` gives per witness the `Co` characters,
tokens under each splitter and the tokens the committed splitter gains. `chars.csv` lists every
break character by code point and witness.

## Tasks

Deciding values that pass through the splitter: T641, T652, T663, T665, T667, T687, T688, T694,
T698, T929, T931, T938, T953, T974.

Manuscripts read through it only beside the verdict: T704, T716, T942. Their ordinary values are
rerun if time allows; no call depends on them.

T919 reads ordinary summaries saved by T667, T688, T697 and T704. It is rerun only if one of
those summaries changes a bound that its decision reads. T1134 replays T929 and is covered by T929.

Scripts that import an affected module only for Voynich readers are not rerun.

## Method

For each task:

1. Rerun its committed scripts into a scratch copy of the tree and compare with the committed
   outputs. If a logged number does not reproduce, record it and do not score the switch run.
2. Rerun with the copy in place of `t641_ordinary` (`scripts/t1552_run.py` puts it in
   `sys.modules`). The reviewed scripts are not edited.
3. Where a script stops because its input no longer equals a committed table (inventory, screen
   or gate list), that stop is recorded. The downstream call is then taken from the task's rule
   with those equality checks lifted in the wrapper, each listed. Thresholds, seeds, admission
   rules and decision rules stay frozen. Admission and gate lists are recomputed by the frozen rule.

Python 3.14 with NumPy, `python -B -s`, one process, `nice -n 10`. Where a value depends on set or
dict order, `PYTHONHASHSEED` 0 to 4. A task whose full rerun would take more than 30 minutes on
one process is measured on one part, reported with the time, and skipped.

## Verdict

`supported` if no call changes, `refuted` if one changes (naming it), `undecided` if a needed
rerun cannot run and none changes.

## Acceptance

`checks.csv` with every failing case as file:line. `README.md` with the verdict, the per-finding
table and the unstated steps. Two runs of the sign table byte-identical.
