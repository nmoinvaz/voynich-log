## T469 plan: positional forms, backwards and mirrored text under the word-halves segmenter

Written and pushed before any value it judges. Issue #85. New test, not a recount.

### Question

Did the scribe change letter shapes by position, or write backwards, after a verbose table? If so, taking the transform off the Voynich should let T538's blind word-halves pipeline (F772) read it.

### Code and data

- Base: main `eaeadf527`. Solver: `git log -1 -- solver` = `73d38a1cb`, `cargo build --release`. `VOYNICH_APPROX` unset.
- Scripts: `scripts/t469_decode.py`, `scripts/t469_run.sh`. They call T423's jobs unchanged and swap only the text handed to them.
- Voynich: ZL3b, sha256 `bf5b6d4ac1e3a51b...`. The loader reads voynich-research's copy, byte-identical to `dl/ivtff/ZL3b-n.txt`.
- Naibbe: voynich-research `816e49d`, `naibbe_ciphertext.txt` sha256 `0a513353388ab77a...`, first 23,000 words.
- Bibles: `dl/bible`, the 16 languages of `t347_design_sweep.LANGS`.

### Settings (T538's)

mdl segmenter only, order-5 letter model, 128 restarts x 1,000,000 moves, start noise 1e-3, units seen 5+ times, 4 workers at nice 10. The closer segmenter is dropped: it failed T423 and T538 (.006).

### Units and loader

Glyph units are `cth ckh cph cfh ch sh` or one letter. Words and lines come from T423's loader (`t130_133.zl_lines`): paragraph loci, first alternate reading, words with anything but a-z dropped. It drops fRos and joins words across `<~>`. Layouts are Currier A and B, grouped by page.

The design phase checks that, with no transform, the pages equal T538's on A and B. It passed (A 11,194 words, B 22,996).

### Variants

Each is applied to the Voynich to take the hypothesized transform off, line by line.

| Variant | Undo | ZL A / B words changed |
|---|---|---|
| (c) `rev` | glyph order reversed inside each word, word order kept | 10,531 / 22,080 |
| (d) `mirror` | word order in the line and glyph order in each word reversed | 10,531 / 22,080 |
| (a) `mr` | T381 `clean`: line-final m written as r (words of 2+ glyphs) | 170 / 437 |
| (b) `kt` | T381 `kt`: `clean`, plus t -> k, cth -> ckh, and on paragraph first lines p, f -> k and cph, cfh -> ckh | 2,661 / 5,105 |

(b) is T381's whole `kt` variant, so it includes (a) and the first-line gallows, not only k/t. "Changed" counts are multiset counts of word types lost.

### Positive control

Naibbe has no lines, so its words are cut into lines with ZL B's line lengths and paragraph starts, cycled. Each unit keeps its plaintext letter through every transform.

- **Cipher:** Naibbe for `rev` and `mirror`. For `mr` and `kt`, Naibbe with the variant's undo applied first, because a scribe's free forms cannot carry a distinction the cipher makes. The script asserts that undoing the plant restores the cipher exactly.
- **Plant:**
  - `rev`, `mirror`: the same reversal.
  - `mr`: every line-final r of a 2+ glyph word written as m.
  - `kt`: each k written as k or t (first lines: k, t, p, f) and each ckh as ckh or cth (first lines: also cph, cfh), drawn at ZL B's shares on that kind of line, seed `469-plant-kt`; then line-final r as m.
- **Arms:** `undone` and `raw` (not undone). For `rev` and `mirror` the undone text is the untouched Naibbe cipher, so one `original` arm serves both.
- **Statistic:** T423's `naibbe_job`: share of letters recovered, counted only where the blind split matches the true one. Bible-Latin model. Seeds `423-mdl-0..2`. The median of 3 decides.
- **Pass:** undone median >= .60 **and** raw median < .60. Otherwise the variant is control-failed and its Voynich phase is not run.
- **Harness check:** the `original` arm is T538's Naibbe run (.903, .907, .909). T538 ran on x86, so the last digits of floats may differ. An accuracy off by more than .01 is a bug: stop and report.

### Plant size, known before any solve

| Variant | Naibbe words the plant changes |
|---|---:|
| `rev` | 99.6% |
| `mirror` | 99.6% |
| `kt` | 19.7% |
| `mr` | 2.0% |

**The `mr` control is all but certain to fail.** A 2% change cannot plausibly take Naibbe from .907 to below .60. The issue's bar is kept as written: `mr` will almost surely end control-failed, and its Voynich text will not be scored. This says nothing about the hypothesis, only that the control cannot show the pipeline needs the undo. `kt` may fail the same way, since the solver takes free variants as extra homophones.

### Voynich phase (variants that pass)

- **Controls:** T423's `control` job on the transformed layout-B units, 16 languages. Solvable: >= .60 of letters.
- **Scores:** T423's `voynich` job on layouts A and B, each solvable language, real order against words shuffled within page. Share = Voynich gain / control gain.
- **Seeds:** T423's, `423-seg-{layout}` and `423-{kind}-mdl-{language}-{layout}`.

### Decision rule

Per variant, T423's rule:

- **candidate:** a non-Arabic share >= .5 with a .2 lead over the next non-Arabic language in that layout.
- **refuted:** no candidate and >= 8 of 16 controls solvable.
- **undecided** (abstain): no candidate and fewer than 8 solvable.
- **control-failed:** the positive control fails.

A candidate is a lead, not a decode, until independent starts agree (T360's method).

Verdict for the task: **supported** if any variant is a candidate. **refuted** if all four are refuted. **control-failed** if all four are control-failed. **mixed** if some are refuted and others are not. **undecided** otherwise.

### Timm (false-alarm check)

Run only for a variant with a candidate: T423's `timm` job on Timm's text with the same undo applied line by line.

### Order

1. `naibbe` for `rev` and `mirror`; commit.
2. `control` and `voynich` for those that pass; commit.
3. The same for `mr` and `kt`.

### Determinism

The run uses `PYTHONHASHSEED=0`. No value should depend on set order. The `inputs` phase hashes everything handed to the solver under seeds 0-4; the hashes must agree. Every solve phase then runs a second time under `PYTHONHASHSEED=1` into a scratch folder, and each output file must be byte-identical.

### Limits known in advance

- A refuted variant rules out only ciphers whose word splits the mdl segmenter finds. With blind splits the letter objective can prefer wrong readings (F666, F1881).
- At this budget T538 solved 10 of 16 language controls. Latin was not one of them (.46), so a Latin reading would be missed.
- One transcription. Bible language models only.
- `mirror` reverses lines, not paragraphs or pages, so line order is kept.
