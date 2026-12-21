T373 tests the premise of a plant-name crib. A herbal opens each entry with the plant's name and repeats it (Pliny: *cucurbita quoque silvestris* ...). If the Voynich herbal pages do the same, a page's first word recurs on its page as a page word more often than the first words of its later paragraphs; those first words would then be crib positions for plant names. Words are cut to 5 letters (inflection); a page word occurs >= 2 times on the page and on <= 10% of the other pages. Controls are poured into the Voynich herbal layout: Pliny NH 20–27, Dioscorides (Greek), Macer (the archive's corpus), and Latin Bible chunks as the name-free control. Script `scripts/t373_herbal_names.py` at 3830fe4; the rule is in `tasks.csv` (T373) and printed by the report.

**Earlier results that bear on this**
- Archive S31 (`research/2026-11-18-noms-dans-les-notices/RAPPORT.md`): Macer titles find their own chapter 17/20; none of 10 comparable Voynich labels finds its page. That tested labels on other folios; this tests the page's own opening.
- Archive P45/P46, S19: repeated plants do not share their labels exactly.
- #13 (T363, F371/F374): no fixed word heads the pages; religious cribs do not place.
- Design check on the controls only (local; the Voynich not scored): a first-line design had no power (herbals z 0.2–1.4; Bible −2.4, a paragraph-length bias). The first-word design gives Pliny z 4.1, Dioscorides 3.5, Macer 1.3, Bible −0.8.

**Checkout and files**
- New worktree `~/Source/voynich-log-i18` on branch `runs/i18-t373` (already created from main at 3830fe4). Write only `results/t373/` (`t373.md`, `run.log`, `done.txt`).
- Data: `~/Source/voynich-log/dl` (read-only). `~/Source/voynich-research` at 816e49d is read-only input (the Macer corpus is read from it).
- Never edit scripts, `tasks.csv`, `findings.csv`, `README.md` or `STRUCTURE.md`. Two other runners use `~/Source/voynich-log` and `~/Source/voynich-log-i16`: do not touch them.

**Budget:** 1 process at `nice -n 10`.

**Commands** (macmini: `python3.14`)
```sh
cd ~/Source/voynich-research
W=~/Source/voynich-log-i18; D=~/Source/voynich-log/dl; R=$W/results/t373; mkdir -p $R
nice -n 10 python3.14 -I -B $W/scripts/t373_herbal_names.py . $D/bible $W/scripts $D $R/t373.md > $R/run.log 2>&1; echo "exit $?" >> $R/done.txt
```

**Stop conditions:** if `done.txt` is not `exit 0`, stop and post the last 30 lines of `run.log`; do not edit the script or rerun on your own.

**Acceptance (each can fail)**
- `done.txt` holds `exit 0`.
- `t373.md`'s first table has 8 rows (4 controls, Voynich A+B, A, B, gallows dropped) and a line containing `Verdict:`.
- The Pliny row shows z >= 3 (the local design check gave 4.1); if not, say so.
- The page table lists 127 herbal pages.

**Push:** commit `results/t373/` on `runs/i18-t373` as `Add T373 results`, push, post a closing comment with the first table and the verdict pasted (not the page table) and the commit hash. Leave the issue open.

**Graph:** none needed.

**Estimate:** under 1 min.

**Depends on:** #13.

**Follow-on:** report to the coordinator and wait for the next task.
