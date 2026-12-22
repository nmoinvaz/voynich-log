# T677 · Do the opening pairs appear in poured text or in a copying generator? (#280)

**Verdict by the rule: Voynich-specific against the panel.** None of the 15 panel texts that
passed the power gate has a single excess pair. The Voynich has 10 in ZL, 7 in GC and 8 in IT
through the same code.

**The generator half of the hypothesis is not tested.** Timm in its own lines failed the gate
(13 pairs powered, 16 needed), so it was set aside and not scored. The rule's second row
cannot be read. F455's echo and m say nothing about its opening pairs either way.

## What the zeros can carry

- The gate certifies planted pairs at 1.70 times the mean. The Voynich's seven run at 1.25
  to 1.73. Weaker texts (Tranchedino 17 powered pairs, Timm re-cut 23) could miss a tie of
  that size. The 4,023-line poured texts share the Voynich's layout.
- Regimen (397 lines), Hymns (391), Apicius (1,088) and Timm in own lines (1,200) are too
  short for this test.
- Only two own-line texts were scored: Dante and Gibberish. Neither has an excess pair.
- Dante avoids repeating an opening (O/E .75) without any directed pair. Apicius B's .53
  rests on 198 lines.

## Run

| Step | Command | Exit |
|---|---|---:|
| Openings | `t677_prep.py` | 0 |
| Gate, committed in b1b87bb before any score | `t677_gate.py` | 0 |
| Scores | `t677_score.py` | 0 |

Each script takes `REPO BIBLES WORK DL`, run with numpy 2.3.5 at nice 10, 6 processes. Plan:
`plan.md` (72283ad). Full tables with every eligible pair: `tables.md`, `scores.json`,
`gate.json`.

The Regimen pages (T387's source) and the Gaskell and Bowern samples (T458's source) were
fetched again, since neither was on this machine. Loaded sizes match T389's logs. The sample
archive matches T458's SHA-256. The Regimen pages have no stored hash to compare.

## Power gate, no observed count

| Text | Stage | Paragraphs | Lines | Eligible pairs | Found 16/20 or more | Gate | Clean shuffles with no call | Calls in 20 shuffles |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| Latin Bible | 1 | 712 | 4023 | 130 | 72 | pass | 20/20 | 0 |
| Italian Bible | 1 | 712 | 4023 | 131 | 87 | pass | 20/20 | 0 |
| German Bible | 1 | 712 | 4023 | 123 | 85 | pass | 20/20 | 0 |
| Hebrew Bible | 1 | 712 | 4023 | 116 | 77 | pass | 20/20 | 0 |
| Greek Bible | 1 | 712 | 4023 | 117 | 75 | pass | 20/20 | 0 |
| Pliny | 1 | 712 | 4023 | 126 | 87 | pass | 20/20 | 0 |
| Dioscorides | 1 | 712 | 4023 | 117 | 79 | pass | 19/20 | 1 |
| Apicius | 1 | 173 | 1088 | 76 | 14 | set aside | 20/20 | 0 |
| Sworn Book | 1 | 712 | 4023 | 115 | 68 | pass | 19/20 | 1 |
| Chant | 1 | 712 | 4023 | 81 | 55 | pass | 20/20 | 0 |
| Timm (re-cut) | 1 | 222 | 1463 | 52 | 23 | pass | 20/20 | 0 |
| Naibbe | 1 | 712 | 4023 | 120 | 55 | pass | 19/20 | 1 |
| Mantua 1401 | 1 | 712 | 4023 | 112 | 35 | pass | 20/20 | 0 |
| Tranchedino | 1 | 712 | 4023 | 53 | 17 | pass | 20/20 | 0 |
| Dante | 2 | 476 | 14260 | 132 | 123 | pass | 20/20 | 0 |
| Regimen | 2 | 14 | 397 | 18 | 1 | set aside | 19/20 | 1 |
| Hymns | 2 | 14 | 391 | 12 | 0 | set aside | 20/20 | 0 |
| Timm (own lines) | 2 | 42 | 1200 | 64 | 13 | set aside | 20/20 | 0 |
| Gibberish | 2 | 93 | 1617 | 73 | 22 | pass | 19/20 | 1 |
| Voynich ZL3b | — | 712 | 4023 | 89 | 51 | pass | 19/20 | 1 |
| Voynich ZL3b, panel classes | — | 712 | 4023 | 86 | 51 | pass | 20/20 | 0 |

### Classes

| Text | Eleven named opening symbols, commonest first |
|---|---|
| Latin Bible | e a i s p d m t c v f |
| Italian Bible | d a s e c p i l m f t |
| German Bible | u d s i a e g h m b v |
| Hebrew Bible | ו א ה ל ב מ י ע כ ש נ |
| Greek Bible | ε τ κ α ο π δ σ η μ θ |
| Pliny | e a c s i u p m d f t |
| Dioscorides | κ τ ε δ π α σ ο μ λ η |
| Apicius | c a p e i s m f u t l |
| Sworn Book | t a s o i m c h e p b |
| Chant | g f h k d l e j c m n |
| Timm (re-cut) | ch a o d y sh q k e s p |
| Naibbe | o q ch sh d l a y k s t |
| Mantua 1401 | L4 L24 L21 L16 L8 L5 L7 L6 L1 L2 L9 |
| Tranchedino | N0 N1 L25 Y11 N3 N2 L11 N4 L19 L2 L28 |
| Dante | c e d p s l m q n a t |
| Regimen | s p e a c i h n q v m |
| Hymns | q c i p e d v s t a n |
| Timm (own lines) | ch o a d k p y q t sh f |
| Gibberish | s c a m t h e i l o f |
| Voynich ZL3b | q ch sh o d y s t k p f |
| Voynich ZL3b, panel classes | d y o q s t p sh ch k l |

## Scores

| Text | Stage | Eligible | Excess pairs | Shortages kept | Shortages displaced |
|---|---:|---:|---:|---:|---:|
| Voynich ZL3b | — | 89 | 10 | 0 | 4 |
| Voynich GC2a | — | 89 | 7 | 0 | 3 |
| Voynich IT2a | — | 89 | 8 | 0 | 3 |
| Voynich ZL3b, panel classes | — | 86 | 10 | 0 | 4 |
| Latin Bible | 1 | 130 | 0 | 0 | 0 |
| Italian Bible | 1 | 131 | 0 | 0 | 0 |
| German Bible | 1 | 123 | 0 | 0 | 0 |
| Hebrew Bible | 1 | 116 | 0 | 0 | 0 |
| Greek Bible | 1 | 117 | 0 | 0 | 0 |
| Pliny | 1 | 126 | 0 | 0 | 0 |
| Dioscorides | 1 | 117 | 0 | 0 | 0 |
| Sworn Book | 1 | 115 | 0 | 0 | 0 |
| Chant | 1 | 81 | 0 | 1 | 0 |
| Timm (re-cut) | 1 | 52 | 0 | 0 | 0 |
| Naibbe | 1 | 120 | 0 | 0 | 0 |
| Mantua 1401 | 1 | 112 | 0 | 0 | 0 |
| Tranchedino | 1 | 53 | 0 | 0 | 0 |
| Dante | 2 | 132 | 0 | 0 | 0 |
| Gibberish | 2 | 73 | 0 | 0 | 0 |
| Apicius | 1 | — | set aside | — | — |
| Regimen | 2 | — | set aside | — | — |
| Hymns | 2 | — | set aside | — | — |
| Timm (own lines) | 2 | — | set aside | — | — |

### Excess pairs

| Text | Above→below (observed / expected) |
|---|---|
| Voynich ZL3b | ch→t 13/6.7, s→p 14/8.0, q→ch 63/37.1, q→sh 52/31.8, o→q 130/93.4, o→t 37/27.0, d→q 119/87.4, y→d 114/89.1, y→o 94/73.9, s→q 75/59.5 |
| Voynich GC2a | q→ch 62/38.7, q→sh 50/32.4, o→q 128/93.0, d→q 115/87.5, y→o 93/71.1, s→q 74/57.0, y→d 107/85.8 |
| Voynich IT2a | ch→t 12/5.7, q→ch 62/35.8, q→sh 53/32.8, o→q 134/95.7, d→q 123/90.3, y→o 90/69.5, s→q 76/59.0, y→d 110/85.5 |
| Voynich ZL3b, panel classes | ch→t 13/6.7, s→p 14/8.0, q→ch 63/37.1, q→sh 52/31.8, o→q 130/93.4, o→t 37/27.0, d→q 119/87.4, y→d 114/89.1, y→o 94/73.9, s→q 75/59.5 |
| Latin Bible | none |
| Italian Bible | none |
| German Bible | none |
| Hebrew Bible | none |
| Greek Bible | none |
| Pliny | none |
| Dioscorides | none |
| Sworn Book | none |
| Chant | none |
| Timm (re-cut) | none |
| Naibbe | none |
| Mantua 1401 | none |
| Tranchedino | none |
| Dante | none |
| Gibberish | none |

### T658's seven, in the texts written in EVA

Observed/expected. `*` passes as an excess. `—` is not eligible.

| Text | y→o | y→d | o→q | d→q | s→q | q→ch | q→sh |
|---|---:|---:|---:|---:|---:|---:|---:|
| Voynich ZL3b | 1.27* | 1.28* | 1.39* | 1.36* | 1.26* | 1.70* | 1.63* |
| Voynich GC2a | 1.31* | 1.25* | 1.38* | 1.31* | 1.30* | 1.60* | 1.54* |
| Voynich IT2a | 1.29* | 1.29* | 1.40* | 1.36* | 1.29* | 1.73* | 1.62* |
| Voynich ZL3b, panel classes | 1.27* | 1.28* | 1.39* | 1.36* | 1.26* | 1.70* | 1.63* |
| Timm (re-cut) | 1.33 | 1.25 | 1.01 | — | — | 1.23 | — |
| Naibbe | 1.19 | 1.21 | 0.96 | 1.11 | 1.02 | 0.99 | 0.97 |

### Same-opening O/E, lag one

| Text | A | B | Own lines |
|---|---:|---:|---:|
| Voynich | 0.387 | 0.579 | — |
| Latin Bible | 1.163 | 1.055 | — |
| Italian Bible | 1.071 | 1.062 | — |
| German Bible | 0.945 | 1.019 | — |
| Hebrew Bible | 1.024 | 1.176 | — |
| Greek Bible | 0.920 | 1.051 | — |
| Pliny | 0.901 | 1.006 | — |
| Dioscorides | 1.018 | 1.018 | — |
| Apicius | 1.114 | 0.533 | — |
| Sworn Book | 1.051 | 1.189 | — |
| Chant | 1.271 | 1.273 | — |
| Timm (re-cut) | 1.056 | 0.936 | — |
| Naibbe | 0.928 | 0.987 | — |
| Mantua 1401 | 0.903 | 1.029 | — |
| Tranchedino | 1.188 | 1.012 | — |
| Dante | — | — | 0.752 |
| Regimen | — | — | 0.901 |
| Hymns | — | — | 1.053 |
| Timm (own lines) | — | — | 1.036 |
| Gibberish | — | — | 1.002 |

### Control: T658's tables

| Reading | Rows | T658 rows | Rows that differ |
|---|---:|---:|---:|
| Voynich ZL3b | 89 | 89 | 0 |
| Voynich GC2a | 89 | 89 | 0 |
| Voynich IT2a | 89 | 89 | 0 |
