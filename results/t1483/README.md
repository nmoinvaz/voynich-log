## T1483: recount of T431

**Verdict: supported.** 83 checks, 46 deciding, none failing. The call is control-failed: the planted padding is flagged
in 0 of 10 seeds (bar 9).

| Value | ZL T431 | ZL recount | IT2a T431 | IT2a recount |
|---|---:|---:|---:|---:|
| Tokens | 28,902 | 28,902 | 29,373 | 29,373 |
| r, font widths | -.5158 | -.5158 | -.5240 | -.5240 |
| Null median | -.4861 | -.4859 | -.4935 | -.4934 |
| p | .113 | .109 | .101 | .104 |
| r, glyph counts | -.4937 | -.4937 | -.5016 | -.5016 |
| D | -.2783 | -.2783 | -.2848 | -.2848 |

| Planted control, 10 seeds | T431 | Recount |
|---|---:|---:|
| r, lowest | -.5464 | -.5475 |
| r, highest | -.5361 | -.5370 |
| Null median, lowest | -.5113 | -.5144 |
| Null median, highest | -.5009 | -.5025 |
| p, lowest | .016 | .015 |
| p, highest | .032 | .031 |
| Seeds flagged | 0 | 0 |

Naibbe and Timm are taken as printed (p .130 and .108), as the rule says.

The font's 25 letter widths equal the table hard-coded in the reviewed script. qokeedy is 3983, and 18 of the 25 letters
are 520 to 610 wide.

### Order of work

1. plan.md was committed before any count. The report and row do not state the split, strata, plant or p, so the script's
   docstring (not its code) was read. results/t419b/t419b.md does not state the split either.
2. blind.tsv was committed and pushed before the code was read. It reads all paragraph pages: ZL 29,381 tokens, r -.5157,
   p .106; IT2a 29,828, r -.5238, p .102; plant p .014 to .029, flagged 0 of 10.
3. checks.csv judges under the reviewed code's conventions (unstated.csv), with own seeds.

### Runs

All under nice -n 10 from the worktree root, Python standard library only. Every command exited 0.

    python3 -I -B scripts/t1483_recount.py ~/Source/voynich-log/dl results/t1483/blind.tsv
    python3 -I -B scripts/t1483_check.py ~/Source/voynich-log/dl results/t1483
    python3 -I -B scripts/t1483_check.py ~/Source/voynich-log/dl <scratch>
    env PYTHONHASHSEED=K python3.14 -B -s scripts/t1483_check.py ~/Source/voynich-log/dl <scratch>   (K = 0 to 4)

The second run and all five hash seeds gave byte-identical checks.csv and counts.tsv. A rerun of the blind pass gave a
byte-identical blind.tsv. Nothing depends on set order.

### Exploratory, after the results

With Random(431) and the reviewed call order, the recount code prints all 68 ZL, IT2a and plant table values exactly.

### Text slips

- scripts/t431_width_budget.py:9-10: p is given as the share of tables with r <= the real r. Lines 69-70 compute
  (1 + hits) / 1001.
- scripts/t431_width_budget.py:14: says the closers are shuffled within the stratum before the two candidates are taken.
  Lines 80-83 only draw with replacement. The two have the same distribution.
- results/t431/t431.md, the T431 row and F486 do not say that ZL and IT2a are paragraph lines of Currier A and B pages
  only.

### Limit on the reading

The counts support "this planted padding is not flagged at p < .01". The plant's p is .016 to .032, a near miss, at one
plant strength. That near-even widths are the cause, or that no padding could be detected with this font (F486), is not
tested by these runs.

The control failure also holds under the tolerance rule: 0 flagged seeds carries a tolerance of 3.7, short of the 9 needed.
