# T475 plan: religious and formula cribs under the word-halves model

Written and committed before any solve of the control or the manuscript. A timing smoke (4 restarts, one solve each on Voynich B and on
Naibbe) and a count of placements ran first; neither judges a value.

## Question and rule (issue #91, fixed)

Hypothesis: a book or section opens with *In nomine Domini amen* (or a sibling formula) and closes with *Deo gratias amen*.
Rule: T363's (F374) crib z >= 3.5 over 30 decoy places, with T423's mdl units at T538's settings in place of T362's square table.
Supported if any placement reaches z >= 3.5. Refuted if none does and the control passes.
Control: *In nomine Domini amen* planted at 9 opening places of Naibbe-coded Latin is found (z >= 3.5) at >= 7 of 9, and the same crib with
its letters scrambled at <= 1 of 9; otherwise control-failed and the manuscript is not scored.

Scope of a refutation (F666, F1881): it rules out only ciphers whose word splits the mdl segmenter finds.

## Inputs

| Item | Choice |
|---|---|
| Transcription loader | `T.zl_lines(repo)` over `voynich_20261028/data/ZL3b-n.txt` of the research checkout, as T423 and T538 read it. The `dl/ivtff` folder named in the task does not exist; no IVTFF file is read from it. |
| Layouts | A and B of T363 (`t362_square.layout_units`): paragraph units with page and section. |
| Units | T538's: `t423_halves_solve.segment(pages, "mdl", Random("423-seg-<layout>"))` on `t351_chunk_solve.layout_pages`. One unit is one plaintext letter. A unit type seen < 5 times has id -1 and is never pinned. |
| Stream check | The per-paragraph stream is rebuilt from the same unit map and asserted equal to T538's `C.stream` output (A 16,316 tokens, 472 types; B 30,226 tokens, 784 types). |
| Letter model | Bible text, order 5, of the crib's language (Latin, Italian or German), `O.lm_from(bible_letters(bib, lang, "tail"))`. |
| Solver | Rust `anneal` built from this worktree, `git log -1 --format=%h -- solver` = `73d38a1c`; `VOYNICH_ORDER=5`, `VOYNICH_INIT_NOISE=0.001`, 128 restarts x 1,000,000 moves, units seen 5+ times, `VOYNICH_APPROX` unset, no autokey, no groups, no sides. |
| Python | 3.14, standard library only, `-B -s`. |

## Cribs and places (as `t363_cribs.py`)

Openings: *In nomine Domini amen*, *In nomine Patris et Filii et Spiritus Sancti amen*, *Incipit liber* (Latin); *Al nome di Dio amen*,
*In nome di Dio amen* (Italian); *In gottes namen amen* (German). Closings: *Deo gratias amen*, *Explicit* (Latin).
Letters = `clean()` of each word joined. Openings are tested at the first paragraph of each layout and of each section (by section code);
closings at the end of each section's last paragraph. That is 4 places in A and 5 in B per crib: 72 places in all.

## Forcing and consistency

The crib's letters are pinned on consecutive units starting at the first unit of the paragraph (openings) or `end - n` (closings), n =
crib length. Pinned units come from the solver's own `fixed` list; the rest of the key is solved. A unit that needs a second, different
letter is a conflict. One conflict is tolerated (the first letter wins, as T363 `fix`); two or more make the placement inconsistent: no
solve, no score, counted as a miss. Counted before any solve: 62 of 72 places are consistent.

## Score and z

Score = the solver's returned best score for the real-order stream (not a gain over shuffled order). One solve per placement.
z = (score - mean of the group's decoys) / sample sd of them. A group is (layout, crib) for the manuscript and (variant) for the control.

Decoys (open step, chosen here): paragraphs that are not test places, have at least max(10, n) units, and whose pins are consistent; 30
are drawn with `Random("475-decoys-<group>").sample` from that pool, or all of them if fewer. Closings are pinned at `end - n` like the
tests. T363 drew 30 and dropped the inconsistent ones; this keeps the issue's "30 decoy places" true.
A group with fewer than 8 consistent decoys abstains: its places get no z. Counted before any solve: A, *In nomine Patris et Filii et
Spiritus Sancti amen* has 7 and abstains; B's has 24; the other 14 groups have 30.
Solves: 78 control and 523 manuscript specs, of which about 590 need a solve (each placement and decoy once).

## Seeds

Python `random.Random` seeded by strings `475-...`; the solver seed is `rnd.getrandbits(63)` from `Random("475-<phase>-<group>-<variant>-<at>")`.
Plant pages: `Random("475-plantpages").sample(range(92), 9)`, sorted. Scrambled crib: `Random("475-scramble-0")` shuffle of the letters
(never equal to the crib). One scramble is used at all 9 places and its decoys.

## Positive control (first)

Text: T538's Naibbe stream (first 23,000 words of the Naibbe ciphertext, 250-word pages, 92 pages, true parse chosen to match the plaintext
as in T420). *In nomine Domini amen* (18 letters) is written over the first 18 units of 9 pages: each unit keeps its role (unigram, prefix,
suffix) and its word; its glyphs are drawn uniformly from that role's table spellings of the new letter. One text holds all 9 plants (a 9-text
design needs about 9x the solves). The text is split blindly by the mdl segmenter at T538's seed 0; plant tokens are the first 18 blind units of
each plant page. Solved with the Latin model.
Variants: true crib and scrambled crib, each pinned at the 9 plant pages (tests) and at 30 decoy pages (non-plant pages with consistent pins).
Pass: true found (z >= 3.5, consistent) at >= 7 of 9 AND scrambled found at <= 1 of 9. A true crib whose placement is inconsistent or whose
group abstains is a miss. If the control fails the verdict is control-failed and the manuscript is not scored.
The Naibbe text holds the plant's own words: an honest limit is that the 9 pages share one blind segmentation and one key.

## Decision rule

| Verdict | Condition |
|---|---|
| control-failed | the control above fails; the manuscript is not scored |
| supported | at least one scored place reaches z >= 3.5 (the issue's rule) and the same place reaches z >= 3.5 again in the replication below |
| mixed | a place reaches z >= 3.5 in the main run and none does in the replication |
| refuted | no scored place reaches z >= 3.5 and the control passed |
| undecided | no hit, but 5 or more of the 8 cribs have no scored place in either layout |

Replication (open step): every group with a hit is solved again, tests and decoys, with fresh seeds (`-rep` suffix). It does not change the
bar. It is added because under a normal null z >= 3.5 at 62 places happens in about 4% of runs (Monte Carlo: P = .00067 per place at 30
decoys, .0067 at 8). Abstained and inconsistent places are listed as unscored; they limit the scope of "refuted", not the verdict word.
No bar is changed after a value is seen. Anything the plan gets wrong is reported with both readings.

## Reproducibility checks

- `prepare` (places, consistency, decoy picks, unit-stream hashes; no solves) runs under `PYTHONHASHSEED=0..4`; `specs.json` must be identical.
  Done before the commit: all five files have md5 `25f200fa2c30b9dddfe0b1122644a101`.
- The main runs use `PYTHONHASHSEED=0`. The rerun repeats a seeded sample (8 control, 16 manuscript solves, `Random("475-rerun")`) under
  `PYTHONHASHSEED=1` and compares each result row byte for byte with the first.

## Output

`results/t475/`: `plan.md`, `specs.json`, `control.jsonl`, `voynich.jsonl`, `rerun.jsonl`, `replicate.jsonl`, logs, `values.md`,
`README.md` (verdict, deciding values against their bars, commands with exit codes), one z graph (SVG). The decoded 60-unit window is kept
only for test places. Decoding is lifted for this task by the user; only z and the decoded window at a place are recorded.

## Commands

```sh
W=<worktree>; D=~/Source/voynich-log/dl; R=$W/results/t475
export VOYNICH_ANNEAL=$W/solver/target/release/anneal VOYNICH_ORDER=5 VOYNICH_INIT_NOISE=0.001 PYTHONHASHSEED=0
cd ~/Source/voynich-research
nice -n 10 python3.14 -B -s $W/scripts/t475_cribs.py . $D/bible $W/scripts $D $R 4 prepare
nice -n 10 python3.14 -B -s $W/scripts/t475_cribs.py . $D/bible $W/scripts $D $R 4 control
nice -n 10 python3.14 -B -s $W/scripts/t475_cribs.py . $D/bible $W/scripts $D $R 4 voynich    # only if the control passed
nice -n 10 python3.14 -B -s $W/scripts/t475_cribs.py . $D/bible $W/scripts $D $R 4 replicate  # only groups with a hit
PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s $W/scripts/t475_cribs.py . $D/bible $W/scripts $D $R 4 rerun
```

Up to 4 worker processes at `nice -n 10`; the machine is shared. Smoke timing: 4 restarts take 12 to 24 s per solve under load, so about 7 to
13 minutes at 128 restarts; about 590 solves is 17 to 30 hours on 4 workers.
