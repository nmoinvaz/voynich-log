# T1537 · Independent recount of T681 (#1140)

**Supported.** T681's counts, odds ratios, p values and controls follow from its rule, and the call
is undecided. All 270 checks pass, 39 of them deciding. The call rests on line rules that T681's
report does not restate: a different split-word rule would call it crowding, and keeping lines before
an unreadable opener would call it none.

| Deciding value | T681 | Recount |
|---|---:|---:|
| T667 lines, A / B | 829 / 1432 | 829 / 1432 |
| Same-glyph lines against GC2a, A / B | 470 / 781 | 470 / 781 |
| Lines scored / variable | 1206 / 54 | 1206 / 54 |
| Disagreements, last gap / other | 18 / 89 | 18 / 89 |
| Other gaps | 8181 | 8181 |
| OR | 1.4844 | 1.4844 |
| p, 10,000 draws | .04970 | .04970 |
| p, exact | .0479683 | .0479683 |
| OR, A / B / one word earlier | 1.7046 / .4967 / 1.4132 | 1.7046 / .4967 / 1.4132 |
| Self comparison, disagreements | 0 | 0 |
| Planted found / unplanted p < .01 | 20/20 / 0/20 | 20/20 / 0/20 |

The beside rows (plain-only, GC as base, ZL against IT2a, class cells, all 20 trial rows) match
too. [checks.csv](checks.csv) lists each comparison with the file and line of its target. It has no
failing case.

The sampled p sits about one standard error under the .05 line that would call "none". The exact p
is also under it.

## Unstated steps

None of these is stated in T681's report or task row. Each takes the reviewed code's convention.
"Otherwise" is the primary result with that one step changed ([toggles.csv](toggles.csv)).

| Step | Convention taken | Where stated | Otherwise |
|---|---|---|---|
| Split fragment | Join of last and first word is more frequent than the first word, or the first word is unseen inside lines of that section | T663 plan, by way of T641 | Join merely attested: OR 1.90, p .0005, crowding. Unseen words kept: OR 1.94, p .0001, crowding |
| Next opener unreadable | Omit the preceding line | T663 plan | OR 1.51, p .0522, none |
| Paragraph | New at a page change, `<%>`, an `@` locator or after `<$>`; a continuing line is not the last | T663 plan, "marked starts and ends" | `@` ignored: one more B line, no other change |
| `{..}` | Letters kept | code only | Deleted: 1185 lines, OR 1.51, p .0497, undecided |
| `<~>` | Drawing break, as `<->` | code only | Word break: OR 1.4846 |
| Random stream | New `Random(681)` for each comparison, draws outermost | partly in T681 plan | One stream: primary unchanged, plain-only p .3565 |
| Words | `[a:b]` takes `a`; readable is `[a-z]+`; pages `f<n>r/v` | code only | not varied |
| Adjacent separators | A drawing break wins, else the first mark | code only | not varied |
| GC units | `@nnn;` or one character; unmapped becomes `?` | code and T442 table | not varied |

The T667 row points to T663's plan for the line filter, so the split rule was registered before
T681. It was not chosen for this test.

The loader did not need a logged-era variant. The reader and line scripts have not changed since
T681's results were committed.

## How independent

- The plan was pushed first. The first count (commit 9faab06e, [blind/](blind/)) was pushed before
  any t681, t680, t667, t637 script or import was opened.
- That count did not match: 1236 A and 1932 B lines, OR 1.90, crowding. The one difference that
  mattered was my guess at the split rule.
- It was not fully blind. A search of my memory folder had printed lines from earlier recounts
  (T1304, T1197, T1036, T1340) naming reader conventions of this chain.
- T663's plan was opened after the first count. No reviewed script was run or imported.
- T681 imports the t045, t054 and t063 scripts through a long chain from `t375_final_forms`. I had
  read their code in earlier tasks. They supply none of the steps above. It imports none of the
  other code I had seen (t184_192, t193_200, T413e, t859).

## Reproduction

Python 3.10, standard library, one process at below-normal priority. From the worktree root, with
`DL` the folder holding `ZL3b-n.txt`, `IT2a-n.txt` and `GC2a-n.txt`:

```sh
python -I -B scripts/t1537_recount.py DL results/t1537
python -I -B scripts/t1537_compare.py DL results/t1537
```

Hash seeds 0 to 4 gave byte-identical outputs and logs (run without `-I`, which ignores the seed).
The compare script also alters three of its own values and requires those checks to fail.
[lines.csv](lines.csv) lists every scored line with its ZL and GC file line.

## Recommended tasks

- **Does the split rule find split words?** What: compare how often a flagged opener joins the
  previous line's last word into an attested word with the same share after shuffling line endings
  within a section. Why: its unseen-word clause alone removes 462 scored lines and decides T681's
  call, and line openers differ from inner words anyway (F715). Accept: the rule holds if the real share exceeds the
  shuffled one at p < .01 over 10,000 shuffles, and fails otherwise. Depends on: T663, T681.
