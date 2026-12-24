# T1707 · Independent recount of T1286 (conjugate herbal leaves sharing vocabulary)

Runner: sprite agent, Python 3 standard library, one process under `nice -n 10`.
Question: were the two leaves of one sheet written together by one scribe, so that they
share more words than leaves of other sheets at the same reading distance?
Nothing is committed or pushed from this runner.

## Inputs read before any count

`results/t1286/README.md`, `results/t1286/plan.md`, the T1286 and T1707 rows of `tasks.csv`.
Not read before counting: any `scripts/t1286*`, `scripts/t442_ivtff.py`, `results/t1286/control/*`.
Disclosure: the first rows of `results/t1286/contrasts.csv` and `results/t1286/audit.csv` were
displayed by mistake (4 and 2 lines). They are not used as targets; targets below come from the
README only.

Data: `dl/ivtff/ZL3b-n.txt` sha256 bf5b6d4a...ccafc and `IT2a-n.txt` sha256 7f27a8b0...fb5
(both match the T1286 plan).

## Rule (as I rebuild it from the T1286 plan)

1. Leaf = (`$Q`,`$F`) from ZL3b page headers (headers without a dot). Sheet = (`$Q`,`$B`).
   `fRos` omitted. Leaves of a quire are ranked by numeric folio over every leaf that has
   a header, whatever its illustration code; F-letter order is checked against it.
   Distance = absolute rank difference.
2. Eligible leaf: has an r and a v page, every page `$I=H`, a single `$L` in {A,B} and a single
   numeric `$H` over all its pages, and a nonempty vector in that reading.
3. Pairs: unordered pairs of eligible leaves within (quire, H, L). Conjugate = same `$B`.
   Comparator pool of a conjugate = pairs of the same stratum, same distance, different `$B`.
   A comparator may share a leaf with the target. Empty pool = unmatched, omitted from D.
4. Text, per reading: P loci (locus type starting with `P`) on the ZL pages of the leaf, recto
   then verso, file order; labels and other loci omitted. Tokens: delete `<...>` tags that are
   not `<->`/`<~>`; `<->` and `<~>` become separators; split on `.` and `,`; `[a:b]` takes `a`;
   `{..}` keeps its contents; keep only tokens that fully match `[a-z]+`.
5. Cosine of word-type count vectors, dot via `math.fsum` over sorted keys.
   D = mean over matched conjugates of (cosine - arithmetic mean of its pool cosines).
6. Null: 20,000 draws; each draw picks one uniform comparator per matched conjugate and
   replaces its cosine, pool means fixed; D* = mean of (picked cosine - pool mean). Upper tail
   counts D* >= D, lower D* <= D; p = (1 + hits)/20,001. `random.Random`, seed 1286100 (ZL3b)
   and 1287100 (IT2a), as the T1286 plan states.
7. Gate: 20 trials per reading. Per eligible conjugate pair (matched or not) a fair coin picks
   the receiving leaf; floor(0.05 n + 0.5) positions replaced, sampled without replacement,
   donors drawn uniformly with replacement from the partner's original tokens. Rebuild vectors
   and pools; eligibility fixed; same test with 20,000 fresh draws. Seeds base+trial for the plant
   (base 1286000, 1287000) and base+100+trial for the null. Pass = upper p < .01 in >= 16/20.
   Call: if the gate passes in both readings, supported if D > 0 and upper p < .01 in both.

## Unstated steps (my convention, fixed before counting)

| Step | Convention |
|---|---|
| Inline `<!...>` comments, `<%>`, `<$>`, `<@H=n>` | removed without splitting |
| Capital letters, digits, `?`, `'`, `@nnn;`, `-` inside a token | token fails `[a-z]+`, dropped |
| `{c'y}` | braces dropped, apostrophe stays, token dropped |
| `[a:b]` | first alternative |
| Leaf rank | counts any leaf with a header, even one side only |
| Known L/H | L in {A,B}; H all digits |
| Ties in tails | inclusive, float values compared unrounded |
| Order of draws | one `randrange(len(pool))` per matched conjugate, in sorted-pair order |
| Hash order | all dict/set iteration sorted; run under hash seeds 0 to 4 |

Contingency (labeled before counting): if the logged values do not reproduce, rerun with the
pre-T796 loader (letters inside `{...}` deleted) and report both. The observed counts are always
computed under both loaders; the gate runs under the primary loader, and under the alternative only
if the primary fails to reproduce.

## Targets (T1286 README) and tolerances

Exact-match rows need identical printed digits. Draw rows use the T1286 draw count, 20,000
per test and 20 trials per gate, and the task's pooled rule:
pbar = (h_t + h_o + 1)/(n_t + n_o + 2), SE = sqrt(pbar(1-pbar)/n) per run, tolerance
4 sqrt(SE_t^2 + SE_o^2) + half the last printed digit.

| Id | Value | Target | Rule | Decides |
|---|---|---|---|---|
| C1 | eligible conjugates per quire, both readings | A3 B3 C4 D4 E4 F4 G4 H0 O1 Q2, total 29 | exact | yes |
| C2 | other eligible pairs per quire | A18 B18 C24 D12 E8 F4 G12 H0 O0 Q0, total 96 | exact | yes |
| C3 | matched conjugates per quire | A3 B2 C3 D2 E1 F0 G2, total 13 | exact | yes |
| C4 | pairs in matched pools | 37 | exact | yes |
| C5 | eligible leaves | 60 | exact | yes |
| C6 | unmatched conjugates | 16 | exact | yes |
| C7 | matched conjugates all hand 1, Currier A | yes | exact | yes |
| D1 | D, ZL3b | 0.0678697697 | abs diff <= 5e-11 | yes |
| D2 | D, IT2a | 0.0686256004 | abs diff <= 5e-11 | yes |
| P1 | upper tail hits, ZL3b, IT2a | 0 of 20,000 each | pooled rule on hit share | yes |
| P2 | lower tail hits | 20,000 of 20,000 each | pooled rule on hit share | yes |
| P3 | upper p 1/20,001, lower p 1 | as stated | follows from P1, P2 | yes |
| G1 | gate detections, ZL3b | 20/20 | pooled rule, n = 20 trials | yes |
| G2 | gate detections, IT2a | 20/20 | pooled rule, n = 20 trials | yes |
| G3 | gate outcome pass (>= 16/20) both readings | pass | exact | yes |
| V | call supported | D > 0 and upper p < .01 both | follows | yes |
| A1 | positive contrasts | ZL3b 9/13, IT2a 10/13 | exact | no, corroboration |
| A2 | max possible pseudo-D | 0.0499026001, 0.0454500237 | abs diff <= 5e-11 | no, corroboration |

The max pseudo-D (mean over targets of the largest comparator cosine minus pool mean) bounds
every draw, so P1 and P2 follow exactly when D exceeds it; the draws only confirm this.
Verdict: supported if every deciding row passes; refuted if one fails, with its case;
undecided if a check cannot run. Anything run after seeing results is exploratory.
Line and token counts: the T1286 README prints none, so no such row exists; my counts are
reported as context.

## Addendum before any count

C4 "pairs in matched pools": I count distinct non-conjugate pairs in the union of matched pools
and also the sum of pool sizes. C4 passes if the distinct union is 37. If only the sum is 37 the
wording is ambiguous; I list it as an unstated step, not a failing check. The same conjugate-pool
rule applies to C2 ("other eligible pairs" = all non-conjugate pairs in a stratum, matched or not).
