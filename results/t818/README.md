# T818 · Do six questioned verdicts follow their own rules?

[Plan](plan.md) · [Items](items.csv) · [Checks](checks.csv) · script `scripts/t818_audit.py`

Records audit. Nothing was rerun. `findings.csv` and `tasks.csv` were read, not edited. Each literal
verdict below is recomputed by the script from numbers parsed out of the result files. 53 checks
ran (parsed numbers against logged ones, recomputed k* and medians, control rows, run stamps); none
failed on the final run. Earlier runs of the script failed on parsing mistakes of mine, which shows
the checks can fail.

The GitHub issues are not visible on this sprite. Amendments are therefore only those in each
`plan.md`. For F741 the verdict section of the plan (plan.md:117-121) is treated as the rule, since
the plan says it was written before scoring and T803 treats it that way.

## Results

| Finding | Task | Logged | Rule's literal output | Class | Recommended | 
|---|---|---|---|---|---|
| F709 | T633 | undecided | refuted (p 1.0 in both readings; control 20/20, 0/20) | differs | undecided |
| F793 | T494 | undecided | rerun allowed at line and paragraph restart, not at page | differs | supported |
| F860 | T768 | undecided | call "neither" (gate 19/20; interval -.009 to +.113) | rule silent | undecided |
| F741 | T458 | refuted | undecided (signature half untestable, classifier half undecided) | differs | undecided |
| F759 | T618 | refuted | refuted (medians .116 and .106 against .199) | matches | undecided |
| F791 | T634 | refuted | refuted (arm (a) medians -.80 to +.32 against -5.12) | matches | undecided |

## Per item

1. **F709, differs.** Rule (tasks.csv:634, plan.md:22-23): refuted if p > .2 in both readings. Upper
   p is 1.0000 in ZL and IT2a (`results/t633/t633.md:12,14`); the script prints "refuted"
   (`t633.md:17`). The control passed (20/20 and 0/20, `t633.md:8`). The logged undecided follows
   README.md:8-11: IT2a has one possible pair, so its lowest p is .0505 and the favored side cannot
   be reached. The rule has no clause for that. A rule that cannot favor cannot meaningfully refute
   (AGENTS.md:39), so keep undecided and state that it departs from the rule.
2. **F793, differs.** The rule is "report only; rerun allowed only if the error is under the tolerance
   in both" (tasks.csv:495; plan.md:107-109). Recomputed k*(mix): line 20, paragraph 10, page 2.
   Naibbe e is 5.6% (A) and 8.1% (B), Timm floor 5.7%. Allowed at line and paragraph, not at page
   (`t494.md:165-170`). "Undecided" comes from a branch the script adds when an exploratory check
   mismatches (`scripts/t494_split_tolerance.py:296`, `t494.md:172`). The rule has no clause that
   merges three levels into one word, and its Timm figure is a lower bound on error, not an
   estimate (plan.md:93-95).
3. **F860, rule silent.** The call is "neither" with the gate passed: ZL3b B gate 19 of 20 against 16,
   interval [-.0085, +.1126] (`results/t768/README.md:3,18,36`; `score_ZL3b.json`). Gate stamp 05:23:15
   precedes score stamp 05:24:28. Matches the call table (plan.md:37-42). The rule gives no
   findings verdict for "neither". Undecided is the usual mapping (F840 also), so T804's "differs"
   is a difference of word only.
4. **F741, differs.** The plan's verdict section: refuted only if both halves run with controls
   passed and neither tells the texts apart (plan.md:120). The Bible power check makes the
   signature half untestable at 200 and 1,000 words in both dialects (plan.md:110; `signatures.md:19-21,27-29,35-37,43-45`).
   The classifier's C4 (.740) and C6 (.732) missed the .75 floor (`t458.md:46,48`), so W abstains and
   P does not decide (plan.md:79-80). Literal: undecided. The issue's bare clause (generator 3 of 4,
   not 2 or fewer; plan.md:24-25) reads as "cannot discriminate", which is the logged wording.
5. **F759, matches; gate absent.** Medians on T580 B: L .116, L+a .106 (recounted from `t618.md:23-28`).
   Bar .199 in the plan (plan.md:9), .149 in the issue's form (T610 best arm, `results/t610/t610.md:39`);
   both give refuted. All controls passed (`results/t618/control.json`). No control shows the search
   can reach right splits: true splits through the lattice (.990) test scoring only. In the post-hoc
   table the blind state splits no whole word where the pinned state splits 4,045-4,382 (`t618.md:59-64`).
6. **F791, matches; gate fails.** No m has an arm (a) median below -5.12 (-.80 to +.32,
   `t634.md:26-29`), so refuted (plan.md:73). All five controls held (`t634.md:13-17`). Poured Latin
   for arm (a), every word identical, reaches -3.39 (`t634.md:25`), above both the refuting line and
   -7.72. The plan stated this before any text (plan.md:18-19), yet also says the evidence can go
   both ways (plan.md:15). Arm (d) reaches -8.16 at m 1 on 3 of 5 seeds (`t634.md:34`), at a cost of
   30% of types in B.

## Verdict on the hypothesis

Favored. Three of the six logged verdicts differ from the rule's literal output (F709, F793, F741),
one rule is silent on its verdict word (F860), and both refutations that match their rule (F759,
F791) lack a gate able to see the size they rule out.

## Exploratory

Recommendations are the auditor's, chosen after reading the results. The coordinator decides.
For F759 and F791 the literal rule is met, so changing the verdict is a policy call under AGENTS.md:39.
The alternative for each is to keep `refuted` and narrow the caveat to "this search" (F759) or
"arm (a)" (F791).
