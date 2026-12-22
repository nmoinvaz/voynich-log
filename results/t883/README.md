# T883 · Admitting the rosettes page changes two calls

**Supported.** Two rules give a different answer when the page filter admits fRos.
One changes a layout interpretation. The other is a failure of an inventory check.

| Finding | Measure | Original | With fRos | Original call | New call |
|---|---|---:|---:|---|---|
| F877, T784 | Equal adjacent paragraph lengths, ZL | 43/251 | 44/254 | page scale | untestable |
| F950, T856 | Rejected short paragraphs, ZL | 452 | 456 | supported | refuted |

### F877 crosses the stored bar by one pair

The four fRos paragraphs have 2, 2, 3 and 4 lines. This adds three adjacent pairs and one
equal pair. ZL now exceeds the stored page-held cutoff of 43.45. The two deciding hand
subsets remain below their page-held cutoffs because fRos is hand 4. T784's own rule
returns untestable in that case. IT2a stays at page scale. **F877 remains exploratory**
in the ledger. The stored cutoffs describe the original sample. This sensitivity check
cannot tell us how a new set of controls including fRos would behave.

### F950 fails an inventory check only

T856 C1 compares both the retained paragraphs and the count rejected as short.
The ZL row of [T841's gate](../t841/gate.csv) records 452 short paragraphs. All four starts
on fRos, at loci 39, 137, 139 and 142, produce too few interior lines. The corrected count
is 456. T856 requires every check to pass. Its [recount](t856_paired.csv) still matches
all 258 retained paragraphs, their interiors and summaries. **T841 and T850 scores stay
unchanged.** T850 draws its units from the same retained paragraphs.

## Hard sample guards

| Finding | Stored sample | With fRos | Registered outcome | Descriptive rerun |
|---|---:|---:|---|---|
| F821, T726 | 643 label pairs | 759 label pairs | Stop, pair count differs from gate | O/E 1.229 to 1.213, p .0242 to .0214 |

The [label comparison](t726_paired.csv) preserves the sample guard. The direct statistic and
verdict function would still say that labels carry the tie using the old gate flag. The extra
rows never passed that gate. This is descriptive only and does not count as a verdict change.
The plan also writes the locator as a numeric folio. The expanded comparison tests the broader L unit.

## Scope and evidence

The [plan](plan.md) and [fixtures](fixtures.csv) were committed before scores, at 8ef7bb57
and a25c4e58. The scan used the scripts at 82052b76. It includes T877's literal pattern,
other digit classes and the lowercase-only pattern in T784. The fixture compares the header,
paragraph and label expressions with a numeric control. It tests admission before downstream
filters. Header-only and bare page tests cannot establish that a whole loader retains a locus.
The two named page constants in [remainder.csv](remainder.csv) are exercised at their use sites.
The deliberate misclassification of T865 failed. Static searches can miss dynamically generated patterns.

| ZL fRos loci | Count |
|---|---:|
| Pb paragraph | 11 |
| L0 label | 137 |
| Cc circle | 11 |
| Ca circle | 1 |

IT2a has no matching page. No P0, P1 or zodiac Lz unit is added. The three drawing marks
on fRos are outside Pb. The page adds 37 readable paragraph words to common loaders,
below T790's 40-word minimum. The original drawing-gap handling, including known joins,
was kept throughout. Combining T866 corrections with this audit would change two inputs.

[Comparison](comparison.csv) gives the two numbers, the call under each rule and the
local evidence file. [Caveats](caveats.csv) proposes ledger notes only. No original files,
controls or ledger entries were changed. [Coverage](coverage.csv) gives the disposition of
every finding, [parsers](parsers.csv) maps page expressions to candidates, and
[imports](imports.csv) records direct and transitive consumer paths. The links use T866's
source and ledger crosswalk. A helper import can serve another function. An indirect
consumer needs its own review before an effect can be claimed.

The fixtures cover 236 expressions in 134 modules. Of these expressions, 180 drop fRos,
52 admit it and 4 apply another filter. The inventory traces 106 candidate modules.

| Disposition in the frozen ledger | Findings |
|---|---:|
| Direct manuscript reruns | 37 |
| T726 guard stop with descriptive comparison | 1 |
| T456 manuscript reference | 1 |
| T762 written-head inventory | 1 |
| Deferred for a specific reason | 120 |
| Indirect imports only | 768 |
| No linked parser that drops the page | 38 |
| Total | 966 |

## Reading the comparisons

The old column is the unexpanded manuscript step at this checkout or its stored score file.
It isolates the effect of admitting one page. Earlier logged numbers sometimes reflect another
reader version. For example F091 quotes 60.8% while the current unexpanded label step gives
60.6%. F128 quotes .64 for B while the unexpanded script gives .66. F130 and F131 report
B ratios of .72 and 2.38, compared with .62 and 2.55 here. These differences predate the
page change in this comparison.

| Additional finding | Original | With fRos | Result |
|---|---:|---:|---|
| F091 label words recurring off page | 60.6% | 60.3% | exploratory |
| F296 exact next-page matches | 5/225 | 6/226 | exploratory |
| F916 page-turn D | 7 | 8 | refuted |
| F919 within-word Q | .29251 | .29280 | undecided |
| F931 paragraph size rho | −.3176 | −.3094 | supported |
| F936 ZL B frequency rho | −.2453 | −.2476 | supported |
| F959 ZL B delta | .0506 | .0504 | refuted |

T865 now counts 23,039 tokens and 20,562 pairs in ZL B, as T877 did. T877's independent
delta of .0505 differs from the restored score by .0001 at displayed precision. F949, F951
and F966 review the original omissions. Their review comparators deliberately exclude the page.

## Controls and limits

* T338 and T339 share one random stream. The initial scratch run included the interleaved
  synthetic score. The final replay retains the stored pass and advances the stream by the
  required within-page shuffles alone. T413e advances past its synthetic shuffles using
  paragraph lengths. T434n uses the archived control page counts to advance its bootstrap.
  The new P words affect the background one-off counts even though the targets are P0.
* T754 assigns jackknife blocks across both readings. T442 leaves GC2a's fRos loci in
  native notation. A preliminary expansion of both readers admitted unconverted GC material.
  The reported replay expands ZL only, recomputes both sets of blocks and checks that the
  full GC scores remain equal to the archive in both spacing variants. Only the shared
  blocks change for GC2a. Its [jackknife errors](t754_paired.csv) change in both rows.
  The verdict stays mixed.
* T762's [written inventory](t762_paired.csv) grows from 712 to 716 head lines with
  6,740 to 6,753 words. The explicit-start comparison grows from 709 to 713 heads.
  The 28 words lost at the head stay lost. This does not rerun the downstream studies.
* The first T338 scratch attempt failed the agreement check between its flagged and plain
  readers. Binding both helpers to their scratch copies restored that check. The same fix
  corrected T167's hand assignment for fRos from unknown to hand 4. A truncated T621
  score wrapper initially printed nothing. The final wrapper explicitly runs the score
  and refuses an empty output. The paired tables contain the corrected runs only.
* Control-only rows, fixed samples and excluded units are listed separately in coverage.
  T456's manuscript reference is reported without recalibrating any external controls.
  The T386 periodicity study F417 was deferred under the decoding exclusion after automatic
  approval review declined the replay. Its C filter could include fRos. No claim of invariance
  is made for deferred studies.

## Replay

Use the audit branch with the frozen scripts and ledgers. Set REPO to the local
voynich-research checkout and DATA to the local dl folder. Use the project Python.
The last argument checks the committed files byte for byte. Omit it to regenerate.
The scripts run only local study code and read the input files as data. The individual
step numbers may be run separately.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 10 python3 -I -B scripts/t883_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t883_score.py "$REPO" "$DATA/bible" scripts "$DATA" 865 848 843 831 828 294 --verify
nice -n 10 python3 -I -B scripts/t883_early.py "$REPO" "$DATA/bible" scripts "$DATA" 1 43 65 72 86 88 92 130 164 205 328 338 621 760 --verify
nice -n 10 python3 -I -B scripts/t883_later.py "$REPO" "$DATA/bible" scripts "$DATA" 386 413 434 456 638 672 726 754 762 779 784 790 856 --verify
nice -n 10 python3 -I -B scripts/t883_comparison.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
nice -n 10 python3 -I -B scripts/t883_inventory.py "$REPO" "$DATA/bible" scripts "$DATA" --verify
```

This separate intentional mutation must exit nonzero.

```sh
nice -n 10 python3 -I -B scripts/t883_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=page
```
