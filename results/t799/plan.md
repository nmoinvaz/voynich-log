# T799 plan: does B's three-word excess sit within quires or across them? (exploratory)

Issue #402, branch runs/i402-t799 from origin/main. Runner dh170. Frozen before calibration, the gate and any observed class count. Script: `scripts/t799_quire.py` (selftest, time, calibrate, gate, score). It reuses T790's loader, page filter, stream, Eulerian trail, plant and percentile from `scripts/t790_phrase.py` unedited.

## Rule (issue body, with the fills below)

Exploratory. Hypothesis, units, statistic, null, gate and calls as in the issue. Restated:

* Readings: ZL3b-n and IT2a-n. Units: T790's B cell (59 pages; 9,425 slots in ZL3b). Slots are T790's three-word windows without a line break.
* Class of a slot whose exact string occurs on another B page: **same** if any such page is in the slot's quire (`$Q`), else **other**. X_same + X_other is T790's B X; `score` asserts it.
* E_class = X_class minus the null mean of that class.
* Null: T790's, each page a random Eulerian trail of its own word-pair graph, same line breaks. 1,000 bases per reading from `random.Random(799)` (the issue said 200; changed to 1,000 on the coordinator's word before anything was observed) started fresh per reading. Bar per class: 95th percentile (linear) of the 1,000. Present means strictly above.
* Local plant: per quire, 3 strings drawn from the slots of that quire's own pages, then written into that quire's pages only, each free slot overwritten with the plant rate, non-overlapping, left to right. Book-wide plant: T790's, 15 strings from the whole cell's slots.
* Gate (20 planted bases each, drawn after the 1,000 bases from the same stream, fresh trails per planted base): the local plant passes if X_same is above its bar in 16 of 20. The book-wide plant passes if X_other is above its bar and X_same is not, jointly in 16 of 20. A failed gate in either reading makes the call untestable.
* Calls, both readings agreeing (else mixed): X_same above and X_other not, same-quire; X_other above and X_same not, other-quire; both above, both; neither, unplaced. Copying, session, topic and phrase memory stay in the report, not the call.
* Beside, no gate and no verdict: same sheet alone; other quire with the same hand; other quire within the same section. Each is reported with X, null mean and bar.

## Fills made while writing the script (the rule left them open)

1. Page codes come from the page header: quire `$Q`, sheet the pair (`$Q`, `$B`), hand `$H`, section `$I` (H herbal, B balneological, C and T the others). All 59 B pages carry all four in both readings. T787's four-page completeness test is not applied: a sheet is whatever pages share (`$Q`, `$B`).
2. A slot with partners on several pages takes the nearest class: same quire if any partner is in its quire. The beside classes partition nothing new: same sheet is the same-quire slots with a partner on the slot's sheet; other quire same hand and other quire same section are the other-quire slots with a partner of the slot's hand, or section.
3. Plant rate: the rate at which the plant adds on average the issue's observed excess to the cross-page slot total (ZL3b +24, IT2a +15), found by 10 bisection steps on [0, .02], ten paired bases from `random.Random(7990)` (not the run seed), the plant seeded `7990 + base index`. The `calibrate` phase writes `calib_READING.json` and is committed before the gate. The realized added slots per class are reported with the gate.
4. Local plant quires with one B page are left unplanted; every B quire has at least 3 pages.
5. The time check ran 200 null bases once per reading with nothing written: 12.3 s ZL3b, 12.6 s IT2a.
6. Bases: 1,000 instead of the issue's 200 (fixed before any class count).
7. Quire M holds all 19 B pages of section B (and one T page), so on M's pages same quire also means same section. The report says so; it does not change the call.
8. If the book-wide gate fails in either reading the call is untestable and the detection counts are reported as they are.

## Order of work

1. Commit this plan, `plan.sha256` and the script. `selftest` passes and mutants fail it.
2. Run `calibrate`, commit `calib_*.json`.
3. Run `gate` for both readings (1,000 null bases, 20 local and 20 book-wide planted). Commit the gate files (null bases per class, planted counts, detections).
4. Run `score` (refuses unless the hash matches and every file exists), then the report with every table and one SVG, reruns checked byte-identical.
