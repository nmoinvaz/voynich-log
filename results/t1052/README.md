# T1052 · Independent recount of T824's shared three-word repeats

[Issue 655](https://github.com/nmoinvaz/voynich-log/issues/655) · [Plan](plan.md) ·
[Checks](checks.csv) · [Unstated steps](unstated.csv) · [Controls](controls.csv) ·
[Unshared repeated slots](cases.csv) · [Blind pass](blind/counts.csv)

**Supported.** A standard-library recount reproduces every number the rule names: B's 120 (ZL3b) and 112 (IT2a)
repeated slots, 40 common strings, 90 common copies, 89 same-line copies with a shared partner, and A's 48, 40
and 34. It needed three parse conventions the plan leaves open, taken from T790's loader after my blind pass
missed its published ZL3b word counts. No check failed under those conventions.

## Acceptance

| Check | Published | Recount | Verdict |
|---|---:|---:|---|
| X, ZL3b B | 120 | 120 | pass |
| X, IT2a B | 112 | 112 | pass |
| Strings repeating in both, B | 40 | 40 | pass |
| Common copies by string, B | 90 | 90 | pass |
| Same key (page, P locus, triple), B | 89 | 89 | pass |
| Same key and shared partner on another page, B | 89 | 89 | pass |
| X, ZL3b A / IT2a A | 48 / 40 | 48 / 40 | pass |
| Strings, copies, same key, partner, A | 17, 34, 34, 34 | 17, 34, 34, 34 | pass |
| Shares of X, B (ZL3b, IT2a) | 74.2%, 79.5% | 74.2%, 79.5% | pass |
| Shares of X, A (ZL3b, IT2a) | 70.8%, 85.0% | 70.8%, 85.0% | pass |

Beside, also exact: pages, words and slots of T790's four cells (ZL3b A 114/11,194/8,087, B 59/12,176/9,425;
IT2a A 114/11,081/7,974, B 59/12,124/9,373); distinct repeated strings 54, 50 (B) and 24, 20 (A); occurrences
of the shared strings 92, 92 (B) and 34, 34 (A); T790's within-page repeats 9, 8 (B) and 1, 1 (A); one duplicate
key, f75r.13, with two copies in both readings; no repeated slot sits on a P locus the other reading lacks.
`checks.csv` has every row, and no row fails, so there are no failing cases to list. [cases.csv](cases.csv)
lists the 74 repeated slots (file:line) that are not shared at key level, for example B f78v.23 in ZL3b and
f84r.18 in IT2a, which hold the same string, the one copy that the string count (90) keeps and the key count (89)
drops. T824's README names the same pair.

## How independent

- Built from T824's README, plan and the rule on #427. The meaning of "T790 V0" came from the T790 plan and
  report (#393), whose published counts are the anchors above.
- Blind pass: the plan's conventions, written before any run (`blind/`). IT2a and every shared count matched.
  ZL3b's words missed T790's (B 12,282 against 12,176) and its B X was 122, so the blind recount alone would
  have failed on ZL3b X.
- After the blind pass I toggled one convention at a time against T790's published word and slot counts, then
  read `scripts/t790_phrase.py` `load()`. It keeps a chunk only if the whole chunk is `[a-z]+` and removes
  `<~>` like any other tag. Both match what the toggles found. These three are **fitted**, not independent.
- I read `t824_gate.py` imports and its P-line pattern (`[@+*=~&]?P\w?`) after the recount; nothing else of
  T824's code, and none of it was imported or run. Python 3.10 standard library, one process at below-normal
  priority, no third-party packages.

## Unstated steps

The effect columns show the change in the numbers the rule names. "-" means no change anywhere in the table.
Full effects for every toggle (words, slots, X, shared counts) are in [unstated.csv](unstated.csv).

| Step | Adopted | Source | Alternative and effect |
|---|---|---|---|
| P line | locus type is `P` at its second character (`+P0`, `*P0`, `=Pt`, `+Pb`) | blind; same set as T790's pattern | none tried |
| Page | header folio name | blind | `f67r1` and `f67r2` merged: - |
| Page filter | `$L` A or B, `$Q` not T, at least 40 words in P lines | rule | 30 words: -; 50 words: ZL3b B X 117, IT2a B X 111, B shared 88 |
| fRos | excluded | blind (T790's page pattern excludes it) | allowed, 30-word floor: only ZL3b B slots +15 |
| `[a:b]` | first reading | rule (V0) | second: ZL3b B X 122, A shared 32 |
| `<->` | word separator | blind | joined: counts collapse (IT2a B X 102, B shared 79) |
| `<~>` | removed, neighbors joined | **fitted**, T790 `load()` | split: ZL3b B words +6, X and shared -; blind default |
| Chunk with `@NNN;` | dropped whole | **fitted**, T790 `load()` | split: ZL3b words +98 and +45, X -; joined: +61 and +28 |
| Chunk with `'` | dropped whole | **fitted**, T790 `load()` | split or joined: ZL3b B X 122 |
| Chunk with `?` | dropped, no barrier | blind, matches V0 | split: ZL3b B X 122; barrier (T813 style): slots -17 B, -45 A in ZL3b, X and shared - |
| `{...}` | braces removed, letters kept | blind | content dropped: ZL3b A X 50; chunk dropped: ZL3b A X 51 |
| `,` and `.` | split words | rule | none tried |
| Duplicate keys | every copy counts, min multiplicity per key | rule | none tried |
| Partner test | at least one other page common at that triple | rule | removing it changes nothing (89 = 89, 34 = 34) |

Three conventions carry the whole ZL3b match: `@NNN;` and `'` drop the chunk (X 122 otherwise) and `<~>` joins
(word counts only). The plan text "`[a-z]+` tokens" read literally as a tokenizer gives ZL3b B X 122 and a share of
73.0%, so the verdict rests on the whole-chunk reading, which T790's loader uses.

## Controls

[controls.csv](controls.csv): all pass. A self-match recovers each reading's own X (48, 120, 40, 112). Moving one
IT2a key to another locus lowers same key by exactly one (B 88, A 33) and leaves the string copies unchanged. Dropping
one common IT2a slot lowers copies by one (B 89, A 33). A string-only matcher gives 90 where the keyed one gives 89.
A hand-counted synthetic pair (min multiplicity per key, a triple common on one page only is dropped, a triple common
on two pages kept) gives 2 strings, 4 copies, 3 keys, 2 with a partner, as counted by hand.

## Not done

T824's whole-line glyph-stream span check (38 of 90 in B, 12 of 34 in A) is a beside, not part of the rule, and
was not attempted. It needs T798's stream definition, which the plan does not state.

## Reproduce

```sh
DL=C:/Users/nathan/Source/voynich-log/dl
python3 -I -B scripts/t1052_recount.py "$DL" OUT      # counts.csv and keys_*.csv, ~1 s
python3 -I -B scripts/t1052_compare.py "$DL" OUT      # all tables, toggles and controls, ~15 s
```

Two runs of `t1052_compare.py` both exited 0 and gave byte-identical output (`diff -rq` lists only `blind/` and
`plan.md`, which the script does not write). `blind/` holds the pre-adoption pass from `t1052_recount.py` with the blind conventions
(`--set tilde=split --set codes=split --set apos=split`).
