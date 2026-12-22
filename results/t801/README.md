# T801: do the paragraph-flagged producers read IT2a's own paragraph marks?

[Plan](plan.md) · [Per-item table](items.csv) · [Line differences](line_diffs.csv) · [Counts](audit.json) · [Log](run.log) · script `scripts/t801_audit.py`

**All eight IT2a arms read IT2a's own marks. None takes ZL's boundaries, so no IT2a unit is exposed to the ZL moves T794 flagged.**

T794 flagged nine findings because ZL's paragraph units move under other editions. T784 (F877) already read IT2a's own file. The other eight (F698, F740, F788, F795, F852, F859, F865, F867) had not been traced. Each one opens `IT2a-n.txt` and builds its paragraphs from that file's `<%>`, `<$>` and `@` marks. Their IT2a agreement with ZL therefore tests IT2a's paragraph division, as T784's did.

No score, gate or solver was run. `findings.csv` is untouched. Only the producers' loaders and unit builders were called.

## Per item

Reader families, from the code:

| Family | Producers | Reader chain | Unit starts | Unit ends | T794 mode compared |
|---|---|---|---|---|---|
| S | T658, T705, T707 | `nulls_hapax_confirm.lines_from` (14-27) then `t325_oddity_screen.build` (26-33) | `<%>` or `@` (:23) | read, ignored by `build` | start-only |
| S | T625 | `t385_common.paragraphs` (25-37) | `<%>` or `@` (:30) | never read | start-only |
| E | T760, T767, T774, T775 | `t760_heads.marked` (52-63) then `t418a_recto_head.paragraphs` (33-41) | `<%>` only (:62) | `<$>` (t418a:39) | explicit |

| Item | Finding | IT2a call (file:line) | Lines read | Role differences vs T794 IT2a | Units checked against the logged IT2a value |
|---|---|---|---|---|---|
| T625 | F698 | `t625_cycle.py:80-81` `path_of(repo, "IT2a")` (`t385_common.py:51`) | 4,117 | 1, outside section S | 298 section S paragraphs = F698's 298 (`results/t625/t625.md:6`) |
| T658 | F740 | `t658_pairs.py:357` `load(folder / "IT2a-n.txt")` via `t658_screen.py:23-29`, `t644_position.py:25-35` | 4,023 | 0 | 62 q above ch = `results/t658/tables.md` IT2a table (62) |
| T705 | F788 | `t705_break.py:29-39`, gate `:166`, score `:212` | 4,023 | 0 | 550 breaks = `results/t705/gate_IT2a.json` (550) |
| T707 | F795 | `t707_position.py:33-40`, `readings()` `:45-47` | 4,023 | 0 | 717 / 648 / 1,420 / 492 = `results/t707/tables.md:30-33` |
| T760 | F852 | `t760_heads.py:239-243` `prepare` | 4,023 | 0 | 136 A and 409 B pairs = `results/t760/tables.md:11-12` |
| T767 | F859 | `t767_head.py:42-55` `heads(data("IT2a"))`, `data` `:172-173` | 4,023 | 0 | 626 gallows heads = `results/t767/gate_IT2a.json` (626) |
| T774 | F865 | `t774_jump.py:27-31` `read`, `T.data(name)` `:93,95,111` | 4,023 | 0 | 434 units = `results/t774/gate_IT2a.json` (97 A + 337 B) |
| T775 | F867 | `t775_q.py:38-40` `units` via `J.read`, `T.data(name)` `:228,275,285` | 4,023 | 0 | 3,265 lines = `results/t775/gate_IT2a.json` (3,265); 744 paragraphs = its "paragraphs" drop count |

Each loader was called on `IT2a-n.txt` with `open` and `Path.read_text` logged. The only file opened in every case was `voynich_20261028/data/IT2a-n.txt`, byte-identical to `dl/ivtff/IT2a-n.txt`. The path expression in each producer is in the `call` column of [items.csv](items.csv). Line differences are against the IT2a `role` column of `results/t794/lines.csv`, mode explicit for the E family and start-only for the S family. The audit also asserts that its replay of each loader's acceptance rule matches the loader's own output in length, page and start flag.

The same functions are shared. `build`, `lines_from` and `paragraphs` are the same objects in T658, T705 and T707 (checked by identity). T767, T774 and T775 call T760's `marked` and T418a's `paragraphs`. T767's `data(name)` is the path every later script uses.

## Role differences

| Family | IT2a lines read | Differ from T794 | Cause |
|---|---|---|---|
| S (T658, T705, T707) | 4,023 | 0 | none |
| E (T760, T767, T774, T775) | 4,023 | 0 | none |
| S, T625 | 4,117 | 1 | `f67r2.51` (`dacsa?ry?<$>`) has no `[a-z]+` word, so `t385_common.py:32` skips it and `f67r2.50` becomes last where T794 has middle. `f67r2` is section A, outside T625's section S filter |

The other 95 P lines (4,118 minus 4,023) sit on pages with no `$L=A` or `$L=B` header. T658, T705, T707 and the E family skip those pages. T625 reads 94 of them and filters to section S. Every P line on an A or B page has a readable word, so no reader drops one.

## Control

The check can tell the two sources apart. Feeding the same readers ZL3b's file and comparing with IT2a's roles gives:

| Reader | Lines compared | ZL role differs from IT2a's own marks |
|---|---|---|
| S (T658, T705, T707) | 4,022 | 133 |
| T625 | 4,116 | 133 |
| E | 4,023 | 139 |

Against IT2a's own marks the same readers give 0, 0 and 1 (outside scope). Had any IT2a arm taken ZL's boundaries, it would have shown up as about 133 or 139 lines.

## Arms that take ZL's boundaries

None. The count of IT2a units that T794 shows would change is therefore not applicable. For scale, T794's role changes for IT2a against ZL cover 133 lines in start-only mode and 139 in explicit mode (`results/t794/summary.csv`).

## Exploratory (after the audit; not part of the rule)

IT2a's units were never ZL's. Counting IT2a paragraphs whose line set equals a ZL paragraph's:

| Reader | ZL paragraphs | IT2a paragraphs | IT2a paragraphs with a ZL twin |
|---|---|---|---|
| S (T658, T705, T707) | 712 | 746 | 648 |
| T625 | 740 | 774 | 675 |
| E | 710 | 744 | 644 |

Two ZL-derived inputs reach the IT2a arm. Neither is a paragraph boundary.

* T658 tests on IT2a the 89 pairs picked from ZL's expectations (`t658_pairs.py:325-330`, pairs applied to IT2a at `:357-359`).
* T705's gate plants the effect size 1.37 taken from ZL's paragraphs (`t705_break.py:162-166`).

## Limits

* The sprite has no numpy. The audit stubs it. The loaders called here use none, but two consistency checks inside them do (`t644_position.py:33-34` and `t707_position.py:40`). For T658 and T707 the audit replays their lines 29-32 and 34-39 and checks the result against the logged counts above, not against those assertions.
* "Own marks" is a statement about where the boundaries come from. It does not say IT2a's marks are independent of ZL's. The files share IVTFF markup, as F891 notes.
* T784 was not re-audited. Its read of IT2a's own file is `scripts/t784_pairsize.py:9` and `:165`.

## Reproduce

```sh
cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w404/scripts/t801_audit.py . ~/w404/dl/bible ~/w404/scripts ~/w404/dl ~/w404/results/t801
```

Runs in seconds on one process.
