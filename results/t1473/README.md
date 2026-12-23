# T1473 · Correction of the T1017 reader census

**Refuted under #1076.** Five filing counts exceed the allowed error
of two. Applying the shared-reader rule to the same runners recovers
five files absent from both tables. Restricting the correction to
the files in T1451's comparison would pass all six checks.

I wrote T1017. This is my correction against T1451's independent
recount. The original census understated the number of joining
readers. Its conclusion that more than ten join still holds.
No manuscript statistic, finding exposure or decoding was rerun.

[Plan](plan.md) · [Reader rulings](reconciled.csv) · [Checks](checks.csv)

## Counts

Each script counts once per column, across all its paths. Any includes
the artificial interior paragraph end. Drawing covers both arrow and
tilde. Either covers drawing or comma. Net means a nonzero change in
token count in at least one A/B cell when all joined marks are split
together. See results/t1017/README.md:18–22,68–71,84–96.

| Scope or comparison | Readers | Any | Either | Drawing | Comma | Net |
|---|---:|---:|---:|---:|---:|---:|
| T1017 filing | 101 | 100 | 69 | 60 | 21 | 62 |
| T1451 ruled filing | 120 | 119 | 86 | 77 | 22 | 78 |
| Filing, comparison files only | 119 | 118 | 86 | 77 | 22 | 78 |
| **Corrected filing 27b5db70** | **124** | **123** | **91** | **82** | **23** | **82** |
| Difference from T1451 | +4 | +4 | +5 | +5 | +1 | +4 |
| T1017 full | 105 | 104 | 70 | 60 | 22 | 63 |
| T1451 ruled full | 124 | 123 | 87 | 77 | 23 | 79 |
| Full, comparison files only | 123 | 122 | 88 | 78 | 24 | 80 |
| **Corrected full 0c2b0cd8** | **128** | **127** | **93** | **83** | **25** | **84** |

Only the corrected filing row decides. The full row includes the
later scripts through T1007. Excluding any one of the five additions
would still leave the drawing count outside tolerance.

## Why the totals change

I accept all eighteen pre-T800 additions in T1451. Each has its own
word-splitting code and a reachable in-range call. The parser and
caller spans are in reconciled.csv. The execution of staged scripts
is at t883_early.py:82–101, especially line 101. Line 99 checks the
helper location. T414's comma arm is explicit in t414_p12.py:125–128.
T793's executed parse protects both drawing marks. The expression
audit of its samples function does not run that word reader.

I also found the following shared readers by tracing the launchers.
All paths are under scripts/ at the filing revision. The last column
gives the earlier drawing probes in results/t866/fixtures.csv.
T883's paired outputs for the four later calls exist at that revision.

| Reader and word assembly | In-range call | Joined marks | Net cell | Probe line |
|---|---|---|---|---:|
| t384_ring_junction.py:16–35,79 | t999_run.sh:8–11,18–20 | tilde, end | ZL B | 25 |
| t456_replicate.py:13–22 | t883_later.py:76–81 | tilde, end | ZL B | 42 |
| t638_marks.py:41–64 | t883_later.py:102–108 | tilde, end | ZL B | 50 |
| t754_join.py:35–75,223–232 | t883_later.py:122–136 | tilde, end, optional comma | ZL A and B | 66 |
| t779_lead.py:56–82,91–121,429–433 | t883_later.py:146–153 | tilde, end | none | 75–76 |

T384 splits complete word fields before extracting edge glyphs.
T638 has a separate word list in addition to a width calculation.
T754 chooses which commas to fuse inside its parser, passing pieces
to t734_joined.py:48–51 and t711_gaps.py:25–35. Those helpers take
already split pieces. T779's own paths cover labels, rings, circles
and untagged paragraphs. The tagged paragraph tilde breaks at
f34r.4–9 do not reach these paths. The other four readers each
gain six ZL B tokens when only those breaks are split.

## Rulings on T1451

* **T914 excluded.** T1451 left this open in results/t1451/README.md:72–74
  but counted it. t914_recount.py:32–59,91–96 inspects a character
  prefix without building word fields. A leading-strip operation
  cannot establish an interior comma or end treatment. By contrast,
  t760_heads.py:32–35 and t726_labels.py:35–42 split words before
  selection. This removes one reader and one any-join, with zero
  effect on net. The nonzero change in the partial-reader discussion
  at results/t1451/README.md:121 belongs to T760 selection.
* **T960 restored in the full range.** I overrule the dismissal of
  the two settings in results/t1451/README.md:109,119. At 0c2b0cd8,
  t960_sens.py:6,10–26 passes each override to t960_recount.py:16–54.
  The blind classification was right. This adds one each to either,
  drawing, comma and net. T957's examples still use only the default.
* **T451 and T857 path details.** The call at t866_gate.py:173–175
  supplies Lz and leaves comma fusion on. I remove the native
  comma-split path from that call. The native types are at
  t451_label_names.py:20–21,166–177. The locations given at
  results/t1451/README.md:123 point to imports and a blank line.
  T857's actual tilde split occurs with V4V7V8, which joins the
  arrow, at t857_recount.py:28–44,118. Replace the standalone V8
  path with that combination. Neither detail changes the six totals.
* **Remaining cases.** I retain the other thirteen T1017-favoring
  decisions from T1451's list of fourteen, including the V3 path
  in T857. T855's rejected field is a drop. T1003 has both drawing
  settings at t1003_recount.py:31–46,232–238. The row citations
  cover the additional paths even when the joined-mark flags agree.

## Unstated steps and sensitivity

The two right columns give all six counts in the order used above.
Each row changes the primary rule in isolation unless marked combined.
The first row supplies the primary side for every comparison.

| Choice | Reading | Filing | Full |
|---|---|---|---|
| Primary | Active shared readers, named paths, tokenization, called frames | 124 / 123 / 91 / 82 / 23 / 82 | 128 / 127 / 93 / 83 / 25 / 84 |
| Shared readers | Retain only T1017's shared list | 101 / 100 / 69 / 60 / 21 / 62 | 105 / 104 / 71 / 61 / 23 / 64 |
| Shared readers | Numbered range alone | 82 / 81 / 51 / 42 / 20 / 49 | 86 / 85 / 53 / 43 / 22 / 51 |
| Unset switches | Allow T957's unused comma switch too | 124 / 123 / 91 / 82 / 23 / 82 | 128 / 127 / 94 / 83 / 26 / 85 |
| Later rejection | Count before any filter, including T855 | 124 / 123 / 91 / 82 / 24 / 82 | 128 / 127 / 93 / 83 / 26 / 84 |
| Later rejection | Require acceptance after the caller filter in T924 | 124 / 123 / 90 / 82 / 22 / 81 | 128 / 127 / 92 / 83 / 24 / 83 |
| Partial readers | Include T914's prefix as T1451 did | 125 / 124 / 91 / 82 / 23 / 82 | 129 / 128 / 93 / 83 / 25 / 84 |
| Partial readers | Exclude T760 as well as T914 | 123 / 122 / 90 / 81 / 23 / 81 | 127 / 126 / 92 / 82 / 25 / 83 |
| Partial net | Count only the selected first word for T760 | 124 / 123 / 91 / 82 / 23 / 81 | 128 / 127 / 93 / 83 / 25 / 83 |
| Shared frame | Native T451 plant and star labels | 124 / 123 / 91 / 82 / 23 / 83 | 128 / 127 / 93 / 83 / 25 / 85 |
| Exclusion | Include the disputed T815 parser | 125 / 124 / 92 / 83 / 23 / 83 | 129 / 128 / 94 / 84 / 25 / 85 |
| Whole files | Use T1451 per-layout net flags with called frames fixed | 124 / 123 / 91 / 82 / 23 / 82 | 128 / 127 / 93 / 83 / 25 / 84 |
| Whole files combined | Also take T1451's raw T451 and T760 flags | 124 / 123 / 91 / 82 / 23 / 82 | 128 / 127 / 93 / 83 / 25 / 84 |
| Page floor | Omit T790 as unobserved on the short fixture | 123 / 122 / 90 / 81 / 23 / 81 | 127 / 126 / 92 / 82 / 25 / 83 |
| Page floor | Keep T790 with no visible fixture joins and its real net | 124 / 122 / 90 / 81 / 23 / 82 | 128 / 126 / 92 / 82 / 25 / 84 |

The primary rejection rule uses what the tokenizer returns.
t855_recount.py:28–29 rejects comma-bearing fields inside the tokenizer.
t924_recount.py:46–47 returns them, then lines 77–82 discard them.
T790 uses the adapted fixture and restores the real floor of forty
words at t790_phrase.py:9,26–27. The T815 exclusion follows
t1017_census.py:789–790 and t866_gate.py:17–21.

For whole files I used the archived layout-specific classifications
for matching paths and retained the new measurements for added files.
T451 gains a nonzero flag in its native frame while T760 loses one
after selection. They cancel in the combined row. T960's ZL B comma
delta is 1,631 on numbered pages and 1,634 in the wider check.
The extra splits are at fRos.39 and fRos.141. Compare
t1451_specs.py:6,20–30,383–385 with t960_recount.py:10–37.

## Reproduction and limits

The original inputs are results/t1017 at d38d6bac and results/t1451
at 3c519b5f28068afdcb36954f7b6cd5395a0df2e5. Keep the latter object
locally along with both snapshots. The plan was pushed at 16490bc2
and toys committed at b6e3155c before scoring.

| Input | SHA-256 |
|---|---|
| DATA/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| DATA/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

The correction reuses agreed path classifications and net flags.
It checks the original and ruled totals, comparison marks, source
spans, earlier drawing probes and paired outputs. The script measures
the newly found readers and disputed frame effects from the two
transcriptions. It uses source readings for the rulings. It does
not execute the historical jobs or prove completeness of all possible
dynamic calls.

In reconciled.csv each distinct four-letter code is ordered arrow,
tilde, comma, end. Letters s, j and d indicate space, join and drop.
The post column is T1451's supplement alone. Blank net means absent.
Net flags are Boolean. Measured deltas are in ZL A, ZL B, IT A, IT B
order. Excluded candidates stay visible. In checks.csv only rows
with deciding set to one judge #1076. The other checks show exact
classification differences, changes from T1017 and distances from
T1451 under alternate readings.

Run from the worktree root with PY set to the 3.10 interpreter.
Verification exited zero, mutation exited one and both reruns matched
the committed tables byte for byte.

```sh
set -e
script=scripts/t1473_reconcile.py
data=~/Source/voynich-log/dl
nice -n 10 "$PY" -I -S -B "$script" --verify
code=0
nice -n 10 "$PY" -I -S -B "$script" --mutate || code=$?
test "$code" -eq 1
for pass in one two
do
    nice -n 10 "$PY" -I -S -B "$script" "$data"
    git diff --exit-code HEAD -- results/t1473
done
```
