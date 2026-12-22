# T830 plan (frozen before any run)

Question: is the page-turn echo carried by the leaf flip or by the spread? Issue #433, seed `Random(f"830:{label}")`.

## Units
Within-quire transitions of T294's page order, per reading (ZL3b V0, IT2a).
- flip: `fNr` to `fNv` of the same leaf (ZL3b 92, IT2a 91).
- spread: `fNv` to the next plain `fMr` (75 in both).
- left out: 17 quire joins and 41 foldout or multi-panel pairs (names with a panel digit).
- Counts were taken before this plan; no match has been split by kind.

## Match and statistic
- F = match(foot(p), first(p+1)) exactly as T294 and T827 (last 3 paragraph words plus labels against the first 3 paragraph words, words `[a-z]+`, 4+ letters, equal or one edit).
- Delta = rate(flip) - rate(spread).
- Null: exchange the kind labels over the units. Drawn as the matches in the flip group given the total matches (hypergeometric, identical to exchanging labels), 10,000 draws. Two-sided p = (1 + #(|null Delta| >= |Delta|)) / 10,001.
- Bootstrap interval: resample the units of each kind (binomial at its own rate), 10,000 draws, percentile 95%.

## Rule
- supported: p <= .05 in both readings with the same sign of Delta.
- refuted: p > .10 in both readings and the 95% interval of Delta inside +-.12 in both.
- otherwise undecided.
- Gates or controls failed: untestable or control-failed, and the manuscript Delta is not computed until the coordinator rules.

## Gates (per reading, 1,000 copies, before any manuscript Delta)
A plant sets F = 1 on a random set of eligible non-matching units of one kind (a 4+ letter foot word exists), count round(.12 n_kind). This is the same as copying a foot word into the first three words of the next page.
- flip-only plant detected (Delta > 0, p <= .05) in >= 800.
- spread-only plant detected (Delta < 0, p <= .05) in >= 800.
- scramble: kind labels randomly reassigned over the real units (same counts) call p <= .05 in <= 70.
- swap: exchanging the labels flips the sign of Delta exactly (checked on a planted copy).

## Controls (before any manuscript Delta)
One label draw takes 167 transitions at random from the pool and lays a kind pattern over them in order. 1,000 draws.
- T795's 20 Timm texts, 200-word pages, 2,692 transitions, the real kind sequence of the reading laid over: <= 70 called at .05.
- Latin Bible cut as T207 (40-word paragraphs, 5 per page, transitions within a book, 477), alternating kinds: <= 70 called at .05.
- Latin with a flip-only plant (+12 points on flips): >= 800 detected at .05.

## Beside, no verdict
Each kind's rate against its own chance rate: for every unit, 200 random partner pages of the role of the real next page (verso for flips, recto for spreads), same section and hand, not the unit's own pages. Reports rate, chance, difference with a bootstrap interval, and per-kind exact-match counts.

## Files
`scripts/t830_turnkind.py` (STEP: reader | gates | controls | score), `scripts/t830_graph.py`. `score` refuses if this file changed or the gate and control files are missing.
