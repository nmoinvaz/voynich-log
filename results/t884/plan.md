# T884 plan: parse the Bible XML and rerun the Dutch and Italian controls

Issue #487. Written and committed before any rerun.

**Hypothesis:** parsing the Bible XML, instead of reading markup as words in the Dutch and Italian files, moves no control call or published median in T848, T859, T865 or T879.

**Rule (from the issue):** refuted if no call and no published median at the stated precision moves; supported if any does; list each moved number.

## Fix

`scripts/t884_reader.py` parses each file with ElementTree and takes the text of every `seg` whose id is `b.book.chapter.verse`, child text included. The word pattern, lowercasing and Latin j/i, v/u mapping are unchanged. No original file changes: the fixed reader replaces `bible_words` and `bible_tokens` in the imported modules, in memory.

The only child elements inside verses are Dutch `<sup>`, which hold digits, so they add no words.

## Fixture

`fixture.csv` runs each original reader and its parsed counterpart on raw verse text copied from the file, for all 19 languages, and counts the differing words over each whole Bible.

| reader | language | verses | words as read / parsed on them | markup words, whole Bible |
|---|---|---|---:|---:|
| both | Dutch | b.GEN.21.1 | 36 / 32 | 376 |
| both | Italian | b.MAT.23.14, 23.15 | 36 / 30 | 72 |
| both | other 17 | b.GEN.1.1 | equal | 0 |

For the other 17 languages the two readers give the same word list over the whole Bible.

Importers of the two readers:

| script | imports | rerun |
|---|---|---|
| `t865_alternation.py` | `t859_surprisal.stretch_list` | yes |
| `t864_curves.py` | `t859_surprisal.stretch_list` | no: exploratory, no control step, not named in the rule |
| `t864_pilot_h.py` | `t859_surprisal.stretch_list` | no: pilot |
| `t866_gate.py` | loads `t848_brevity`, calls only its manuscript parser | no: reads no Bible |

No script imports `t864_curves` or `t865_alternation`. T879 (#482) has no script or controls on any pushed branch, so it is not rerun.

## Rerun

`scripts/t884_rerun.py` calls the original `cmd_controls` of T848, T859 and T865 for one stretch at a time (`k/190`), so sizes, offsets, seed labels and plant copy indices are the originals'. Stretches: Dutch and Italian, sizes A and B, five each (20 per task).

1. `as_read`: original reader. The rows must equal the stored rows.
2. `parsed`: fixed reader.
3. `merge`: replace the stored Dutch and Italian rows with the parsed rows and run the original `merge_controls`.

At most 2 processes at nice 10. The `parsed` rows are computed twice (`python -I`, then without `-I` under another hash seed) and must be byte-identical.

## What is compared

- **Call:** each count and each pass/FAIL in `controls.csv`, T859's per-size called-reversed counts, T865's not-supported count by language, and the call of each Dutch and Italian natural stretch.
- **Published median:** T859 rho_c -.090 (A -.106, B -.072); T865 delta -.155 (A -.136, B -.164). T848 publishes no Bible median.
- **Moved:** the value at the README's precision (three decimals) differs, or a count or call differs. Scramble and plant counts are draws on changed text, so a change in them counts under this rule even if no conclusion changes.
- **Beside, not deciding:** T848's Bible rho min, mean and max (means recomputed with its `rho_pair`), T859's ranges, positive counts and language means, T865's largest delta and Finnish range. Each moved one is listed.

**Verdict:** control-failed if a check fails (`checks.csv`); else supported if a call or median moved; else refuted.

## Out of scope, to report

- 31 other scripts carry their own copy of the regex reader.
- Albanian holds 64 escaped annotations (`&lt;aaa see&gt;`). They are text, not XML, and both readers keep them as words.

## Caveats file

`caveats.csv` (id, text): proposals for the coordinator.
