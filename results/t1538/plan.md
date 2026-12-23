# T1538 plan: independent recount of T560

Written and pushed before any check. Data: `dl/ivtff/ZL3b-n.txt`
(sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc). Python 3.10 standard
library, one process, below-normal priority.

## Read before this plan
T560 report, plan, counts, screen, full, confirm and run logs; T542 and T527 report, plan and
controls; the T560, T542, T527 rows; F633; issue #1141. No t560, t542 or t527 script or import.

## Exposure
- Earlier sessions read coords.py, fold.py, the T405, T119 and T056 code, and `vx.lines`/`vx.py`.
- My memory note from the T1027 recount, read before this plan, states the ring definition (same-type
  run of clocked L*/R* loci, 4 or more, per page) and names the reviewed helper chain. The ring parse
  is therefore not blind.

## Order
1. Push this plan.
2. Count from the text above only, push the counts.
3. Only then read the reviewed scripts, adopt conventions the text leaves unstated, run the power rows.

## Tolerances
- Counts: exact.
- Power, false-alarm share, p > .2 share: |own - logged| <= 4 sqrt(SE_t^2 + SE_o^2) + .0005,
  SE = sqrt(p(1-p)/N), N = synthetic files (150 screen, 400 full and confirm, or what the code ran).
  Where either share is 0 or 1, pbar = (hits_t + hits_o + 1)/(N_t + N_o + 2) in both SEs.
- Null sd in counts.md (0.0878, 0.0865; 4000 draws): 4 sqrt(2) sd/sqrt(8000) + .00005.
- Draws are my own stream (stdlib), so no draw-based value is expected to be bit-equal.

## Deciding rows
- D1 label loci 1028, in rings 298, outside 730, 32 rings.
- D2 the 54-arm table (runs, labels, unreadable, pages, longest) and the 20 arms with 150+ labels.
- D3 R1-ALL: full +0.5 .438, +1 .978, false alarm .010; confirm +0.5 .390, unplanted .005.
- D4 no arm of the 20 reaches power .90 at +0.5 total with false alarms <= .02.
- D5 under +0.5 per position step every one of the 20 arms reaches power .90. The report ran this on
  6 arms only, so the other 14 are a new check of the claim.
- D6 R1-ALL is the best arm: my best arm's +0.5 power does not exceed my R1-ALL's by more than
  4 sqrt(SE^2 + SE^2) at 400 files.
- D7 the call: untestable, ledger verdict control-failed.
Other cells of screen.md and full.md are compared and reported; they do not decide.

## Plant size
The task row fixes "+0.5 glyph per position step". T560 used +0.5 in total over the run. I report both
and check from git history whether that choice preceded any power result.

## Verdict
supported if D1-D7 hold; refuted if one fails, with a concrete case; undecided if a check cannot run.
