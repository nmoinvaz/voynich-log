# T795 plan: does Timm's generator repeat three-word strings across pages like the Voynich? (exploratory)

Issue #398, branch runs/i398-t795 from origin/main. Runner dh170. Control for T790 (#393). Frozen before the gates and before any observed X on generated text. Script: `scripts/t795_timm.py` (selftest, gen, gate, score), which imports T790's `scripts/t790_phrase.py` for the statistic, null, bar and plant, unchanged.

## Rule (issue body, with the fills below; the coordinator approved the fills on #398)

* Text: Timm's self-citation generator through T458's port (`scripts/t458_selfcite.py`, default settings), reading `Glyph.java` at `dl/timm_gen/repo/source` (sha256 130222af0e736a79dbfa507b24d0a2d182169ece6899ea64ac9147fc11c5169e, the file T686 used). The source tree has no javac or mvn here, so the build is the port. Port check, in `logs/build.log`: seed 19, 1,200 lines equal `voynich-research/voynich_phase6/data/timm_generated_text.txt` line for line.
* 20 texts. Seeds `random.Random(795).sample(range(1, 10**6), 20)`. Each is one run of 3,000 lines (26,072 to 28,506 words, above the 23,370 words of the pooled layout). Stored gzipped in `texts/`, with sha256 in `texts.json`.
* Primary cut: the text's words in order, its own line and paragraph breaks dropped, poured from word 0 into T790's page layout (words per line, page order), one pour per reading (ZL3b, IT2a) and cell (pooled, A, B), no wrap.
* Statistic, null, bar, plant: T790's. X counts three-word slots whose string occurs on another page of the cell. Null is a random Eulerian trail per page. Bar is the 95th percentile of 20 bases, strictly above is present. Plant at .005 by 15 strings drawn from the cell's slots. `random.Random(795)` fresh per text, reading and cell (T790's functions with their seed set to 795).
* Gate: per text, reading and cell (120 gates), planted X above the text's own bar in 16 of 20. A text-cell that fails is excluded from that cell's share and median and listed. A cell with fewer than 10 passing texts is untestable.
* Verdict cell: B in the ZL3b layout, since the threshold is T790's ZL B value. Self-citation matches if the median relative excess over the null mean, (X - null mean) / null mean, of the passing texts is at least T790's ZL B value, 120 against 96.15, +24.8% (the issue's +25% rounded), and at least half the passing texts are above their bars. Else it does not match. Untestable if fewer than 10 texts pass the gate. No new verdict on T790.
* Reported beside with no verdict: every other cell and IT2a, per text and as share above, median X, median null mean and median relative excess, against T790's Voynich values.
* Beside (the coordinator's addition): the B cell in the ZL3b layout with Timm's own lines kept whole. The 59 B pages take whole lines of the text in order. Each page takes lines until its word count is nearest the T790 page's (it takes the next line only if that brings the count strictly closer, and at least one line). Same gate, bar, plant and statistic, labeled `B_own`. It shows whether the layout choice moves the excess. No verdict, and it does not enter the call or the gate counts.

## Call

matches, does not match or untestable, from the verdict cell as above.

## Disclosure

Seen before the rule: T790's values (Voynich and Latin) and T686's and T458's line and word counts of Timm text. A 1,200-line run of seed 1 had 11,395 words, 2,000 lines 18,833 and 3,000 lines 28,124 (to size the runs). No three-word repeat count of any generated text has been computed.

## Order of work

1. Commit the script, this plan, `plan.sha256`, `texts/`, `texts.json` and `logs/build.log`. `selftest` passes and five mutants fail it.
2. Run `gate` for both readings (writes the 40 gate files, each holding its cells, and never counts X). Commit them.
3. Run `score` (refuses unless the hash matches and every file exists). Then the report with every table and one SVG.
