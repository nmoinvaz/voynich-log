# T1577 plan: independent recount of T452 (written before any count)

## Hypothesis
T452's logged values follow from T452's stated rule when recomputed by a runner who did not write T452
or T448. Question behind it: could Currier A and B be one text written as two mixes of Latin and a
vernacular (Italian or German)?

## Inputs read before the plan
results/t452/REPORT.md, results/t448/t448.md, the T452 and T448 rows of tasks.csv, F548.
Seen by accident while locating F548 (grep over findings.csv): F1205 (T1123 replay of T452). It says drift
depends on the hash seed and that results/t452/t452.md:57 shows one mix reproducing R. Neither is used to
choose a definition below. Disclosed in README.md. results/t452/ other files (plan.md, controls.md,
t452.md, scores, caches) and every script of T452/T448, vx.py and scorecard imports are not opened before
the counts are saved.

## Fixed rule (from the report)
- Texts: Latin Bible (first 60,010 words, whole verses) aligned by verse id with Italian and German.
  A share f of Latin content words (outside a fixed 190-word Latin function list) is replaced by a
  content word of the same verse. f in {0,.25,.5,.75,1}. Nine texts: Latin plus 4 f for each vernacular.
- Pour each text into the Voynich A and B line layouts; score 12 traits (six decide).
- Target: the 6 largest Voynich B-A trait differences. Pair (X in A, Y in B) scores a trait if the sign
  matches and |diff| is at least the trait floor.
- 48 ordered pairs: same vernacular, two f (f=0 included); or same f, two vernaculars.
- Baseline: Bible vs Pliny, better of the two orders. Favored if a pair scores >= 4 and more than the
  baseline; refuted if none does; else undecided.
- Voynich A-B glyph-bigram JSD, mix-pair JSD range, Timm one text in both layouts.

## Unstated steps (expected; each is listed in README.md)
Glyph units, apostrophes, [a:b] and {..} markup, commas, gap marks, which loci count as text lines,
Currier A/B assignment, tokenizing the Bibles and Pliny, the 190-word function list, the vernacular pick
rule ("proportional position"), the pour offset for B, the definitions of the six traits (edge MI excess
null, R, halves MI / entropy, word-pair MI excess null, R_last, types per 10k), the floors and bands, the
glyph-bigram JSD definition. Since T452's code is closed, each is chosen by me before scoring, and
calibrated only on numbers printed in the T448 table and the T452 report (Voynich A and B, Bible plain,
Pliny plain, Timm in layouts A and B). Candidate definitions are tried in the order I list in
`scripts/t1577_calib.py`; the first that reproduces the Voynich A and B printed value of that trait to
its last digit is kept. A trait that no candidate reproduces is reported as "definition not
recoverable" and the pair scoring that uses it is judged on the printed target values instead (labeled).
Ranking by |diff| / band needs the band, which is not printed: the 6-trait set is checked as a set.
Loader: if the logged Voynich values reproduce only with letters inside {...} deleted (the loader before
T796), that is the judging loader and the committed (letters kept) values go beside it.

## Tolerances
Deterministic values (token and type counts, Voynich A/B trait values, plain-text layout values, JSD of
Voynich A vs B, control counts, function-token count 23,245, 60,010 tokens): match to the last printed
digit.
Draw-based values (realized replacement shares, pair scores under random replacement, number of pairs
scoring 4, the JSD range of mix pairs): I run 12 seeds (452..463). Seeds cannot reproduce the target's
random stream, so a value matches if |own_mean - target| <= 4*sqrt(SE_t^2 + SE_own^2) + half the last
printed digit, with SE_own = sd/sqrt(12) of my seeds and SE_t from the target's own seeds where it logs
more than one (452, 453, 454); where the target has one draw, SE_t is taken as my own seed sd. A
discrete score (best pair score, baseline score) must equal my modal value across seeds and the
target's. Where a share or score sits at 0 or 1 or at the floor, SE comes from the pooled value.
Hash-order dependence: no step of mine iterates a set; I check by running with PYTHONHASHSEED 0..4.

## Deciding rows
1. Voynich A and B values of the six target traits and the glyph-bigram JSD (.094).
2. The six-trait target set.
3. Baseline scores: Pliny(A)/Bible(B) = 4, Bible(A)/Pliny(B) = 0.
4. Timm in both layouts = 0.
5. Best mix pair of 48 = 4; pairs scoring 4 = 3.
6. Mix-pair JSD range .025-.054.
7. Controls: f=0 equals plain Latin (60,010 tokens); f=1 leaves 23,245 function tokens; replaced content
   shares 99.6% (Italian), 100% (German); realized shares .248/.496/.745 and .248/.498/.748.
8. The call: refuted (no pair beats the better baseline order).
Non-deciding: layout floor 2, JSD-band exploratory 3, seed agreement text, the drift trait.

## Verdict
supported if every deciding value matches and the gate outcomes and the call follow; refuted if one
fails, with a concrete case (file:line in checks.csv); undecided if a check cannot run (including a
definition that cannot be recovered without the reviewed code).

## Addendum A (written after the phase-1 counts were saved in results/t1577/run1, before phase 2)
Phase 1 (scripts/t1577_texts.py, _voy.py, _traits.py, _mix.py, _score.py, _calib.py; outputs run1/, run2/,
hash/, calib.json) used only my own definitions. It could not reproduce the printed trait values, because
the report leaves the trait definitions, loader, layout and function list unstated (see README).
The task note says to take the reviewed code's convention for unstated steps and judge under it. Phase 2
therefore reads scripts/t448_abbreviated_latin.py, scorecard.py, t452_mix.py, t452_score.py, vx.py,
t130_133.py (read only, nothing imported or run) and re-implements their conventions in
scripts/t1577_rev.py and t1577_revcheck.py. Phase 2 is a re-implementation, not an independent reading;
its function lists were copied from t452_mix.py. Tolerances for phase 2 are those above:
- deterministic values: last printed digit;
- draws: t452_mix.py draws one random.Random(seed).random() per Latin token, which I can replay, so seeds
  452, 453, 454 are compared exactly; seeds 455 to 463 are extra and only show spread;
- R_last uses a fresh random.Random(448) in my code, while the reviewed code shares one generator with the
  end-lock windows; so R_last is judged within 4*sqrt(2)*SE + half the last printed digit = .0025, with SE = .0003 (sd of my
  R_last over 20 reseeded runs, measured after the first phase-2 pass; I first used .0015 and every row
  matched under both);
- hash seeds 0..4 are run for phase 2 and phase 1.
Deciding rows are the same as above. For the verdict the phase-2 rows decide; the phase-1 rows are listed
as unstated-step defects (not failures).
