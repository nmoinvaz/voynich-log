# T1333 · Independent recount of T737

**Supported.** All deciding values agree under the reviewed conventions.
Both ZL3b p values exceed .05. Given the reported gate, T737's **refuted**
call follows. The seven opening pairs show no detectable excess among
consecutive ring and circle starts in transcription order. This says
nothing about their physical order. The gate and power were outside scope.

| [Checks](checks.csv) | Deciding | Diagnostic | Failed |
|---:|---:|---:|---:|
| 790 | 377 | 413 | 0 |

## Primary results

| Reading | Pairs | Pages with pairs | Observed | Exact E | O/E | Recount 95% interval | Exchange p | Pooled chain p |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| ZL3b | 177 | 26 | 18 | 17.0845 | 1.0536 | 0.888–1.248 | .43296 | .44016 |
| IT2a | 184 | 27 | 19 | 17.9131 | 1.0607 | 0.909–1.224 | .40296 | .39936 |

See [scores](review/scores.csv) rows 2–4 and 15–17. IT2a checks the
recount on the same manuscript. Only ZL3b decides the original claim.
The blind pass already recovered both primary pair counts, observations
and exact expectations.

| Reading | Loci | Cc | Ri | Ro | Ring pages | Unreadable starts | Runs | Singletons |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 5225 | 72 | 75 | 67 | 28 | 5 | 32 | 4 |
| IT2a | 5214 | 72 | 75 | 67 | 28 | 2 | 28 | 1 |

Four ZL3b pages supply 83 of 177 pairs. Only 3 of 209 readable starts
begin with q. The o>o ratio is .99 against .22 for all-page line
openers. See [units](review/units.csv), [edges](review/edges.csv),
[page counts](review/pages.csv) and [components](review/components.csv).

## Independence

I did not write T737 or T721. An earlier session displayed
`scripts/t721_post.py:16–52,140–147` and related loader and exchange
code. I found no earlier display of T737's implementation in the session
commands I checked. The first pass was blind to the implementations
during this assignment, with that prior exposure to the parent.

The base was `903e707a8c6d405db68c3c79fcc6f59a62581b48`. Sources for
the [plan](plan.md) were issue #936, T737's plan, notes and report,
`tasks.csv:738` and `findings.csv:826`. The plan was pushed at
`ebefb286`, toys at `2e110d1d` and [blind counts](blind/) at
`2bf29525`. Only then did I inspect the scripts and score summaries.
I neither imported nor ran T737 or its dependencies. The reviewed
implementation reuses the independent counter with two added callbacks
for the summary and bootstrap. The blind outputs still reproduce exactly.

## Unstated steps and effects

The [full table](unstated.csv) gives code lines and effects. Paired
figures below give ZL3b first and IT2a second.

| Step | Reviewed convention | Effect |
|---|---|---|
| Locus grammar | Exclude marker ! | One fewer IT2a label at f89v2.26 |
| Compound gallows | Class by central glyph | No ring class changes |
| Starts and adjacency | Skip + before testing readability in starts-only. Any nonring breaks adjacent-only. | Both variants agree with the blind counts |
| Same type | Split on every subtype change | Pairs fall from 167 to 159 and 174 to 165 |
| Pooling | Exclude singleton runs | With other steps fixed, ZL3b p rises from .42266 to .44016. IT2a stays at .39936 |
| Chain simulation | Fresh copies in file order, population SD | Removes dependence on previous shuffle order and changes SD divisor |
| Exchange | Fresh copies in sorted page order, including constant strata | Both p values reproduce at stored precision |
| Bootstrap | Sorted pages, omit zero E | All primary draws retained |
| Same class | Omit ratios below one expected occurrence | Agrees with blind display rule |
| Opener sample | A/B, readable starts, paragraph break rules | Ring-page pairs fall from 58 to 22 and 56 to 20 |
| Post-stem sample | First qualifying restart on both lines | Resolves the deferred comparison |
| Labels | Adjacent matching subtype | Pairs fall from 777 to 643 and 796 to 663 |

## Text qualifications

- `results/t737/plan.md:56` says other types are skipped. The code
  breaks the chain. ZL3b f67v2.11 and .13 are Ro with Ri at .12
  between them. The blind variant joins them. The reviewed variant
  drops that edge. The primary analysis keeps both consecutive edges.
- `results/t737/notes.md:5` and `results/t737/t737.md:177` describe
  each unit as participating on both sides. Only interior units do.
  ZL3b has 149 interiors, 56 endpoints used once and 4 singletons
  used zero times.
- `results/t737/notes.md:8`, `results/t737/t737.md:180` and
  `findings.csv:826` need a denominator for “mostly” short. It holds
  for Ri and Ro combined. It fails for Ro alone or with circles included.

| ZL3b type | One or two tokens | Total |
|---|---:|---:|
| Ri | 55 | 75 |
| Ro | 30 | 67 |
| Ri and Ro | 85 | 142 |
| Cc | 1 | 72 |
| All | 86 | 214 |

## Comparison and reproduction

Each check includes a source line and both SE components. Counts and
categories must agree exactly. Deterministic decimals allow half the
last printed unit. Draw estimates also allow four times the root sum
of squared SEs per the plan. The comparison uses T737's stored p and
chain SD where available. The original score summaries lack the raw
draws needed for fourth moments and endpoint errors. For these the
recount distribution estimates both SEs at the respective draw counts.
The two null simulations reproduce T737's p values with the same seed.
The independent page bootstrap uses Python Random in place of NumPy
default_rng. Interval endpoints differ within tolerance.

| Calculation | Draws | Seed |
|---|---:|---:|
| Each null | 10000 | 737 |
| Page bootstrap | 2000 | 737 |
| Endpoint SE | 2000 | 1333 |

I used Python 3.10.21, standard library only, serial at nice 10.
Inputs were `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` and
`~/Source/voynich-log/dl/ivtff/IT2a-n.txt` with [hashes](review/inputs.csv).
The shell uses jq only to extract non-gate summary fields after counting.
From the repository root, use a fresh output directory. The shared toy
checks passed with --verify and exited 1 on deliberate mutation for each
entry point. Two runs gave byte-identical blind files, reviewed files
and checks.

```sh
data=~/Source/voynich-log/dl/ivtff
out=$(mktemp -d)
for script in scripts/t1333_*.py; do
    nice -n 10 python3 -I -B "$script" --verify || exit 1
    nice -n 10 python3 -I -B "$script" --mutate && exit 1
    test "$?" -eq 1 || exit 1
done
nice -n 10 python3 -I -B scripts/t1333_count.py "$data" "$out/blind"
nice -n 10 python3 -I -B scripts/t1333_review.py "$data" "$out/review"
jq -r '.reading as $r | [.ring,.ref,.ref_all,.post,.label,.adjacent,.same_type,.starts_only,.chain,.chain_strict,.chain_variants.adjacent,.chain_variants.same_type,.chain_variants.starts_only][] | [$r,.p,(.null_sd // "")] | @tsv' results/t737/score_{ZL3b,IT2a}.json |
    nice -n 10 python3 -I -B scripts/t1333_checks.py "$data" "$out"
diff -r results/t1333/blind "$out/blind"
diff -r results/t1333/review "$out/review"
cmp results/t1333/checks.csv "$out/checks.csv"
```
