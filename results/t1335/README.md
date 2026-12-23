# T1335: recount of T724's restart pairs after a plant stem (#938)

**Verdict: supported.** Under T724's parse conventions, all 70 deciding values match and the call is
glance in ZL3b and IT2a. All 468 compared numbers match (`checks.csv`, no failing case). The gate was
out of scope.

**The glance call is fragile to an unstated step.** T724's code drops every word with a character
outside a-z. Keep those words, change nothing else, and the own-line partner (iii) has an exact p of
.045 in ZL3b, which the rule calls own-line. F814 already says the call rests on a p of .058. It also
rests on this parse choice. F814's three observed counts move by at most one.

## Results

| ZL3b | T724 | Recount, T724's conventions | Recount, my plan reading |
|---|---|---|---|
| Units / pages | 452 / 87 | 452 / 87 | 457 / 88 |
| (i) restart above, O / E | 49 / 31.4 | 49 / 31.4 | 49 / 31.3 |
| (i) O/E, p | 1.56, .0001 | 1.56, .0001 | 1.56, .0001 |
| (ii) line n's opener, O / E | 33 / 37.6 | 33 / 37.6 | 34 / 38.1 |
| (iii) own opener, O / E | 58 / 49.8 | 58 / 49.8 | 59 / 50.5 |
| (iii) O/E, p | 1.16, .0581 | 1.16, .0581 | 1.17, .0510 |
| (iii) exact p, no draws | not reported | .0560 | .0509 |
| Same-glyph O/E, (i) (ii) (iii) | .60 .98 1.18 | .60 .98 1.18 | .59 .96 1.16 |
| Openers O/E (interval) | 1.76 (1.55-1.98) | 1.76 (1.56-1.97) | 1.80 (1.59-2.01) |

IT2a under T724's conventions: 465 units on 90 pages, (i) 50 / 33.9, (ii) 35 / 39.2, (iii) 58 / 51.2,
p .0003, .852, .102. All as reported.

The p values under T724's conventions use its seed, row order and page order, so they replay its
draws. `exact_p.csv` is the independent check. It enumerates the exchange null and uses no draws. It
was not in the plan and does not decide.

## Independence

`plan.md` (3cee9d49) and the first counts (6207f211, `recount.json`) were pushed before any
`scripts/t724*` or parent-task file was opened. The first counts are unchanged. I hold no memory of
T724's code. My auto-memory index, loaded at session start, carries one-line parser hints from other
tasks.

The first counts did not match: 457 units against 452. I then read T724's code and the helpers it
imports, and added each difference to my script as a switch. Nothing is imported from them.

## Unstated steps

| Step | T724's code | My plan | Effect alone on the code reading if reverted (ZL3b) | (iii) exact p, ZL3b |
|---|---|---|---|---|
| language | only pages with a Currier `$L` tag | every page | units 452 to 456 | .0628 |
| letters | drop words with a non a-z character | keep | units 453, (ii) 34, (iii) 59 | .0451 |
| bench | cth ckh cph cfh are class t k p f | X | same-glyph counts only | .0560 |
| latergap | split at the first `<->` with a kept word before it | first `<->` | units 450 | .0567 |
| tilde | `<~>` joins words | separates | none | .0560 |
| atstart | locator `@` starts a paragraph | `<%>` only | none | .0560 |
| skipempty | a line with no kept word is skipped | it stays | none | .0560 |
| sortpages | pages sorted before exchanges | file order | none (draw order) | .0560 |
| bootstrap | numpy `default_rng(724)` | `random.Random(724)` | interval bounds only | unchanged |

`unstated.csv` has both readings, each step added alone and removed alone, and the source lines.

## Text slips

- `results/t724/plan.md:11` says units are split by a "ZL `<->` gap". For IT2a the code reads IT2a's
  own marks (`scripts/t724_partners.py`, `load`). The recount matches 465 units that way.
- `results/t724/plan.md` does not state the `$L` page filter or the a-z word filter.

No wrong number found in `t724.md`, `notes.md` or F814.

## Commands

Run from the repository root. Data: `~/Source/voynich-log/dl/ivtff`.

| Command | Exit |
|---|---|
| `nice -n 10 python3.14 -I -B scripts/t1335_recount.py results/t1335 > results/t1335/recount.log` | 0 |
| the same into a scratch folder | 0 |
| `cmp` of `recount.json`, `code.json`, `checks.csv`, `unstated.csv`, `exact_p.csv`, `recount.log` | 0 each |

One run takes about 22 s. Runner: Mac mini, Python 3.14.10, as the coordinator assigned (the issue names
surface-laptop-4 and Python 3.10).
