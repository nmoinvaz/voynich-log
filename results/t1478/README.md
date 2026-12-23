# T1478 · Untouched page heads in T422c

**Recount supported. T422c remains undecided.** The Latin plant
failed the power gate. No manuscript recto–verso contrast was
computed. All 88 deciding checks pass under the reviewed definition.
Four additional checks fail if “untouched” means an entire unused
folio. That distinction matters for interpreting the sample.

[Plan](plan.md) · [Checks](checks.csv) · [Panel inventory](heads.csv)
· [Counts](counts.csv) · [Control summaries](controls.csv) · [Pours](pours.csv)

I did not write T422. I ran T1455 on T418a, so I had seen the parent
method. I reused no T1455 code at any stage. The plan was pushed at
e9108faa and the blind toy tests committed at 8aa93465. I committed
the blind counts at ad4444a5 before opening T422c, T418a or their
dependencies for this review. The recount executes no original scripts.

## Power first

| Run | Mean increase | Hits | Pours | Required |
|---|---:|---:|---:|---:|
| Published | +.0117 | 3 | 20 | 10 |
| Blind | +.001111 | 2 | 20 | 10 |
| Reviewed, retain brace contents | +.011729 | 3 | 20 | 10 |
| Sensitivity, delete brace contents | +.010962 | 2 | 20 | 10 |

The reviewed loader reproduces the printed mean directly. The
synthetic test has five recto and five verso heads. The pool contains
534,301 Latin tokens and 12,502 distinct p/f replacement types.
The three detections are pours 9, 13 and 14, numbered from one.
The plan gives a hit tolerance of 9.5333 using both binomial SEs
and the half-hit allowance. The actual counts agree exactly. The
one-hit gate exception never enters. The mean passes the stricter
half-unit tolerance of .00005.

## Page identities

Both the blind and reviewed inventories reproduce every listed head.

| Text | Layout | Pages | Heads | T418a pairs | Used heads | Left | Pairs left | Heads on new folios | Pairs on new folios |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | A | 114 | 114 | 54 | 108 | 6 | 3 | 0 | 0 |
| ZL3b | B | 82 | 82 | 36 | 72 | 10 | 1 | 8 | 0 |
| IT2a | A | 114 | 114 | 54 | 108 | 6 | 3 | 0 | 0 |
| IT2a | B | 82 | 82 | 36 | 72 | 10 | 1 | 8 | 0 |

B has eight numbered panels among the ten remaining heads. In this
audit the suffix is the indicator of a panel. No images were used.
The two transcriptions measure the same book.

### Text slips and interpretation

* scripts/t422c_recto_untouched.py:6–9 describes excluding heads on
  leaves already used. Lines 26–28 remove only the selected panel
  IDs. Lines 33–37 switch to paired signs only at five pairs. The
  opening description omits that minimum.
* results/t422c/t422c.md:3,5–8 and findings.csv:481 call the remaining
  pair a leaf pair. The pair exists among unused heads. T418a already
  used f95r1 and f95v1. The remaining f95r2 and f95v2 share their
  folio number with those heads. See heads.csv:171–174. The same
  overlap affects all A pairs on f89, f90 and f102 at heads.csv:94–101
  and 112–115. The four nondeciding physical_pairs rows in checks.csv
  compare the reported pair counts with strict whole-folio exclusion.
* results/t422c/t422c.md:12 says the plant was not found. Line 10
  records three detections. The shortfall is against the minimum
  required for scoring. I found no numerical transcription error.

The complete list after excluding whole used folios in B is f116r,
f57r, f85r1, f85r2, f86v3, f86v4, f86v5 and f86v6. This is a
membership diagnostic only. The reported power applies to the
ten-head test.

## Unstated steps

The source references are under scripts/ at
e1327ecb5648ef0e53f30c7ce626654e4f9696e0. The same entries appear
in [unstated.csv](unstated.csv).

| Step | Source | Reviewed convention | Effect |
|---|---|---|---|
| Input | t328_gap_junction.py:12–27 | Use numbered A/B panels in file order. Take nonempty P lines, first bracket reading and lowercase fields. Split comma, dot and arrow. Delete the tilde tag. | The blind pass split tilde. Joining it changes the capacities used to place Latin words. |
| Braces | t328_gap_junction.py:22 | Keep letters within braces. | Deleting the contents leaves the panel lists fixed but changes the control to two hits. |
| Paragraphs | t418a_recto_head.py:33–52 | Split on page changes, @ and <%> starts and after <$>. Test the first paragraph only. | A one-line first paragraph bars later ones. No page count changes here. |
| Paired sides | t418a_recto_head.py:55–64 | Within layout, group by folio number. On each side take the lowest numeric suffix with an unsuffixed page first. Require both sides. | Selects panel 1 even on versos where panel 2 appears earlier. |
| Unused heads | t422c_recto_untouched.py:26–28,53–57 | Subtract exact selected page IDs and pair the remainder again. | Retains panel 2 on used folios. The single remaining B pair is f95r2 and f95v2. |
| Latin | t227_228.py:14–18, t231_naibbe_hybrid.py:15–18 | Take letters from verse segments. Lowercase, remove diacritics, expand ligatures and map w to uu, j to i and k to c. | Sets the ordered bank and the replacement vocabulary. |
| Offsets | t422c_recto_untouched.py:58–61, t356_vertical_word.py:45–48 | Rotate by k times the integer quotient of the word count by the number of pours. Fill every ZL line before retaining B. | A lines consume Latin words. Blind random B-only offsets differ. |
| Plant | t422c_recto_untouched.py:23,48,61, t418a_recto_head.py:80–83 | Use fixed q .08 independently for each word on remaining recto heads. Sample uniformly from sorted distinct Latin types containing p or f with seed 4180+k. | Whole words change and line lengths can change. The blind pass altered only an initial. |
| Statistic | t413d_page_head.py:25,47, t422c_recto_untouched.py:37–41 | Measure the fraction of Latin characters p or f per line. Subtract the mean verso share from the mean recto share. | Each head has equal weight. Only Latin is measured. |
| Test choice | t422c_recto_untouched.py:31–43 | Use paired signs only at five or more complete pairs. Otherwise shuffle all side labels. | The single B pair triggers the unpaired test on ten heads. |
| Null | t422c_recto_untouched.py:23,37–43,59–62 | Use seed 4223+k separately for baseline and plant. Shuffle a fresh copy 2000 times. Count ties and add one to numerator and denominator. | Paired random streams make the run repeatable. The blind pass used 10000 draws. |
| Power | t418a_recto_head.py:30, t422c_recto_untouched.py:58–71 | Use twenty pours. Count p at most .05 and require ten hits before any manuscript contrast. | Three detections fail the gate. The manuscript question stays undecided. |

## Reproduction

| Input | SHA-256 |
|---|---|
| DATA/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| DATA/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| DATA/bible/Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |

Both toy checks exited zero. Both mutations exited one. Two full
reruns gave byte-identical CSV files. Additional reviewed runs
confirmed that the seed range has zero spread. The code visits
heads in file order and sorts the distinct Latin vocabulary. Sets
used for membership do not set the random draw order.

| Hash seed | Detections | Mean increase | Gate |
|---:|---:|---:|---|
| 0 | 3 | +.0117292766 | failed |
| 1 | 3 | +.0117292766 | failed |
| 2 | 3 | +.0117292766 | failed |
| 3 | 3 | +.0117292766 | failed |
| 4 | 3 | +.0117292766 | failed |

Run from the worktree root. PY points to the 3.10.21 interpreter.
The source audit in unstated.csv is manual.

```sh
set -e
data=~/Source/voynich-log/dl
out=results/t1478
for file in scripts/t1478_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for seed in 0 1 2 3 4
do
    if test "$seed" -lt 2
    then
        nice -n 10 "$PY" -I -S -B scripts/t1478_blind.py "$data" "$out/blind"
    fi
    PYTHONHASHSEED=$seed nice -n 10 "$PY" -s -S -B scripts/t1478_review.py "$data" "$out"
    git diff --exit-code HEAD -- "$out"
done
```
