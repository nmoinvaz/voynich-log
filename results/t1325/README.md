# T1325: recount of T377 (paragraph-end letter forms)

**Verdict: supported.** All 23 deciding rows pass, under both tolerances. So do the other 90
compared numbers from T377's two reports (113 in all, checks.csv). The call follows: `m` is the
only paragraph-end form, and it is a line-end form, in ZL3b and IT2a.

**Caveat:** this holds under T377's smoothing, which the report does not state. Without it `m`
stays (+.084, z 13.4), but `y` +.177 falls to +.036. The line-end correlation z falls to 2.5,
below the rule's 3, so T377's own call would read "own forms", not "same as line ends".

| ZL3b A+B | F385 | First pass | Under T377's conventions | Without smoothing |
|---|---:|---:|---:|---:|
| paragraph-final tokens | 559 | 733 | 559 | 559 |
| `m` excess | +.077 | +.081 | +.077 | +.084 |
| `m` z | 14.4 | 12.8 | 14.7 | 13.4 |
| `y` excess | +.177 | +.125 | +.177 | +.036 |
| r with line ends | +.89 | +.87 | +.89 | +.95 |
| z of r | 8.0 | 6.7 | 8.3 | 2.5 |

## Order and independence

1. plan.md committed (11c398f2) before any count.
2. First-pass counts from the report, task row and F385 alone (08247f28): first_pass.txt and
   first_pass.json. It misses the token count and most values, but `m` is its only form too.
3. Then read scripts/t377_paragraph_end_forms.py, `model`, `excess`, `shuffled` and `corr` in
   scripts/t375_final_forms.py, `lines` in scripts/t328_gap_junction.py and `glyphs` in
   scripts/vx.py. scripts/t1325_judged.py imports none of them. T377's logs were printed only
   as a line count and their title line, after step 2. results/t377/done.txt (two exit codes) was
   read before the plan.

I do not remember T377's code. The handover notes on this machine do list a "T377 outcome" entry,
so an earlier runner here may have written or run T377. I did not open it.

The data are `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`. Their sha256 equals that of the files in
`~/Source/voynich-research/voynich_20261028/data/`, the path T377's reports name.

## Unstated steps

Each is judged under T377's code. The effect column reverts that one step to my first-pass
choice; full figures are in unstated.csv.

| Step the report leaves open | T377's code | Tokens | Deciding rows failing | Call changes |
|---|---|---:|---:|---|
| expected share | smoothed by .5 per glyph (t375:32) | 559 | 12 | yes, to own forms |
| head with no in-line use | token left out (t375:30) | 704 | 10 | no |
| one-glyph words | left out (t377:24) | 564 | 6 | no |
| line-first word | counts as in-line (t377:25) | 554 | 5 | no |
| word before a drawing gap | not in-line (t377:25) | 559 | 4 | no |
| pages | `$L` A or B and an `fNr` id only (t328:16-18) | 584 | 4 | no |
| unreadable words | dropped before positions are set (t328:26) | 553 | 4 | no |

Taken as I had them already: glyph units, splitting at `.` `,` `<->`, first reading of `[a:b]`,
line-final as the last word of a line that does not end a paragraph, one model per A or B subset,
a fixed line-end vector, and shuffling paragraph-final with in-line labels only.

My plan guessed two of these wrong: that A+B held unlabelled pages, and that the report's z
values came from unseen heads rather than smoothing.

## Text slips in T377's files

1. scripts/t377_paragraph_end_forms.py:83 excludes `m` from the test that each form is also in
   line-end excess, which the fixed rule requires of every form. No effect: `m` line-end excess
   is +.152 (ZL3b) and +.161 (IT2a).
2. findings.csv:386 says "mid-line words". The reference set includes line-first words and
   leaves out words before a drawing gap.
3. results/t377/t377_ZL3b-n.md:3 and t377_IT2a-n.md:3 say "Line-end vector as T375". It uses
   T375's excess function uncentered, while T375's tables are centered on the shuffle mean
   (scripts/t375_final_forms.py:9).

## Not checked

The undo and pairing numbers (out of scope by the issue) and the Latin controls (not in its
rebuild list). The call is checked for the manuscript only.

## Tolerances

The issue's rule (4 standard errors of the difference) decides. The coordinator's message asked
for 3 standard errors from my own draws. Every draw-based row passes both, so the difference does
not matter here. My z values use 5000 draws; T377 used 500.

The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini with python3.14, as
the coordinator directed.

## Commands

From the worktree root, `IVTFF=~/Source/voynich-log/dl/ivtff`, each under `nice -n 10`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1325_parse_step.py $IVTFF` | 0 |
| `python3.14 -I -B scripts/t1325_recount.py $IVTFF <dir>` (first pass, twice, identical) | 0 |
| `python3.14 -I -B scripts/t1325_judged.py $IVTFF results/t1325 > results/t1325/run.txt` | 0 |
| the same into a scratch folder, then `cmp` of values.json, checks.csv, unstated.csv, stdout | 0 |

first_pass.json is the first pass's `values.json`, renamed.
