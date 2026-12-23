# T1164 · Replay of T638

**Supported.** T638's two scripts, unchanged, write all six of its output files byte for byte.
Every number in results/t638/README.md and F717 that a committed script can give matches.
One background count in results/t638/plan.md does not: it says ZL and IT2a agree on 729 marks,
and the files give 724. It enters no test.

## Files

| Replayed (replay/) | results/t638 | cmp |
|---|---|---|
| facts.md | facts.md | identical |
| controls.md | controls.md | identical |
| controls.json | controls.json | identical |
| marks.md | marks.md | identical |
| posthoc.md | posthoc.md | identical |
| recompute.md | recompute.md | identical |

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| ZL3b under full, under short | 96/103, 319/372 | 96/103, 319/372 | yes |
| ZL3b D, 95%, p, call | +.075, +.007 to +.140, .079, undecided | same | yes |
| IT2a under full, under short | 105/136, 319/373 | 105/136, 319/373 | yes |
| IT2a D, 95%, p, call | -.083, -.172 to +.001, .966, not leaning | same | yes |
| Controls: short lines only; plus 20% | 0/20; 20/20 | 0/20; 20/20 | yes |
| By eye; plus 20% (leaning, not leaning) | 0, 15; 20, 0 | 0, 15; 20, 0 | yes |
| ZL marks redealt; plus 20%; plus 50% (leaning, not leaning) | 0, 8; 0, 2; 7, 1 | 0, 8; 0, 2; 7, 1 | yes |
| IT2a centered or right-set marks, of them gallows | 25, 2 | 25, 2 | yes |
| IT2a without them: D, p | +.041, .26 | +.041, .255 | yes |
| T635 across paragraphs, A ZL (published, short, worst) | .186, .314, .205 | same | yes |
| T635 across, A IT2a | .130, .192, .149 | same | yes |
| T635 across, B ZL | .305, .329, .262 | same | yes |
| T635 across, B IT2a | .310, .324, .253 | same | yes |
| T635 inside, A ZL, IT2a (published, worst) | .446, .401; .495, .423 | same | yes |
| T635 inside, B ZL, IT2a | 1.070, .921; 1.063, .917 | same | yes |
| Unequal-initial MI z, largest move | at most .2 | .19 | yes |
| T611 first-line y, A and B (three views) | 3/89, 3/30, 3/79; 6/128, 4/51, 5/106 | same | yes |
| T611 first-line t, A and B | 53/88, 20/33, 45/72; 106/188, 66/119, 86/144 | same | yes |
| T611 later-line y, A and B | 228/615, 228/625; 349/844, 350/866 | same | yes |
| Later lines, largest move of any initial | at most 2.5 points | 2.5 | yes |
| y under short lines against shuffled, A; B | 10.0/11.0; 7.8/9.3 | same | yes |
| y at page and block tops, ZL A, B | 0/49, 1/55 | 0/49, 1/55 (by subtraction) | yes |
| y at page and block tops, IT2a A, B | 0/48, 0/54 | 0/48, 0/54 (by subtraction) | yes |
| Gallows lines under full lines marked; other lines | 96/389; 7/2831 | 96/389; 7/2831 | yes |
| Permutation p against exact tail | within .02 | at most .0191 | yes |
| Quick count, unmarked; marked | 302/3390; 619/740 and 12 benches | same (check.txt) | yes |
| Marks ZL and IT2a share (plan.md) | 729 | 724 (check.txt) | **no** |

The T611 counts and T635 rows that the recompute script asserts before changing anything
also passed, as did its parse check against the repo's loader.

## The one disagreement

results/t638/plan.md, "Limits known in advance": "ZL and IT2a agree on 729 marks."
results/t1164/replay/check.txt: 724 loci carry `<%>` in both, of 740 (736 in the loader's lines) in
ZL3b and 772 in IT2a. No T638 script prints the count, so its source is unknown.

## Not replayed

The README's "separate short script" that gave the same eight counts is not committed.

## Commands

```sh
timeout 3600 sh scripts/t1164_run.sh /private/tmp/claude-501/t1164_tree
```

| Stage | Exit | Seconds |
|---|---:|---:|
| t638_marks.py facts | 0 | 1 |
| t638_marks.py controls | 0 | 36 |
| t638_marks.py score | 0 | 6 |
| t638_marks.py posthoc | 0 | 2 |
| t638_recompute.py | 0 | 13 |

check.txt comes from scripts/t1164_check.py, run in the same scratch tree (exit 0):

```sh
cp scripts/t1164_check.py /private/tmp/claude-501/t1164_tree/scripts/
cd /private/tmp/claude-501/t1164_tree && nice -n 10 uv run -q --no-project --with numpy python -I -B \
    scripts/t1164_check.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

The scratch tree is a copy of scripts/ plus results/t583, t586, t611 and t635, so nothing in
results/t638 is read or written. scripts/t1164_serial.py replaces the two-worker pool with a
serial one. No old script is patched. numpy is the only added package. No solver.
Inputs: voynich-research at 816e49d8, ~/Source/voynich-log/dl. No script, stored result or
loader the run uses has changed since T638 was committed (4972588c).
