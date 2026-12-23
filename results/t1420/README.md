# T1420: recount of T203 (label o- as a prefix)

## Verdict: supported, under the reviewed code's conventions

Every deciding value of F205 reproduces and the call stays refuted. Two conventions that the
report and task row do not spell out carry the numbers:

- Glyph length is counted in EVA letters. With ch, sh and benched gallows as one glyph each, the
  text share is 46.1% and the difference -2.4%, so 47.8% and -4.1% do not reproduce.
- The Rosettes page (fRos) is left out. With it there are 435 label o- types, not 380.

The call is refuted under every reading run here (difference -2.4% to -4.8%, p .82 to .96).

If "glyph" must mean the joined units, this recount reads as refuted on the printed values. It is
judged the other way because the task row does not define the unit and the issue assigns unstated
steps to the code's convention.

## Numbers

| Value | T203 | Recount | Blind pass |
|---|---:|---:|---:|
| label o- types | 380 | 380 | 437 |
| known after dropping o, labels | 43.7% | 43.7% | 42.8% |
| known after dropping o, text length-matched | 47.8% | 47.8% | 45.9% |
| difference | -4.1% | -4.1% | -3.1% |
| p | .9240 | .9425 | .8746 |

The blind pass read fRos and the `/` locus and counted joined glyphs. It is in counts.json,
with its old-brace reader beside it (difference -3.2%, p .8966).

p is within tolerance (.0295 for .9240, .0344 for .92). With 100,000 draws under the code's
conventions it is .9326 (pcheck.json). T203's .9240 and this run's .9425 sit on either side.

The Latin control rows (+43.0%, p .0005, +0.2%, p .40) were out of scope and taken as printed.

The values reproduce with the current brace reader, which keeps the letters. The old reader,
which deletes them, gives 44.2% and 48.6%.

## Unstated steps

One step is flipped at a time from the code's convention. Full rows are in unstated.csv.

| Step | T203 code | Other reading | Types | Labels | Text | Difference | p |
|---|---|---|---:|---:|---:|---:|---:|
| Pages | numbered folios | every page | 435 | 43.0% | 47.8% | -4.8% | .9605 |
| Glyph unit | EVA letter | joined units | 380 | 43.7% | 46.1% | -2.4% | .8246 |
| `{...}` | kept | deleted | 380 | 44.2% | 48.6% | -4.4% | .9495 |
| Apostrophe | word dropped | sign removed | 381 | 43.6% | 47.7% | -4.1% | .9325 |
| Other tags | removed | word break | 380 | 43.7% | 47.9% | -4.2% | .9485 |
| `/` loci | skipped | read | 380 | 43.7% | 47.8% | -4.1% | .9425 |

Three more have no measured effect on the shares:

- A length bin with labels but no text type would stay in the label share. No such bin occurs.
- The code shuffles text types in set order, so its p moves with the hash seed (F205 caveat).
- The code counts ties with `>=` and no float slack. Not varied.

## Text slips in T203's files

1. tasks.csv:204 says "stratified by glyph length". scripts/t201_205.py:111-112 bins by
   `len(w)`, which counts EVA letters.
2. tasks.csv:204 gives the Latin controls "words 40k-80k". The loader stops near 60,000 words
   (scripts/slot_types.py:28, 43-44), so the slice `la[40000:80000]` holds about 20,000.
3. results/t201_205.md:25-31 does not say that fRos is left out
   (scripts/t093_094_145_146_148.py:64, scripts/vx.py:33).

## Commands

From results/t1420/, on the Mac mini with Python 3.14, one process at nice 10. The issue names a
Windows laptop with Python 3.10; the coordinator moved the task.

| Command | Exit | Output |
|---|---:|---|
| `python3.14 -I -B ../../scripts/t1420_recount.py counts.json` | 0 | blind pass |
| `python3.14 -I -B ../../scripts/t1420_code.py .` | 0 | code.json, checks.csv, unstated.csv |
| `python3.14 -I -B ../../scripts/t1420_pcheck.py .` | 0 | pcheck.json |
| all three again into a fresh folder, then `cmp` on five files | 0 | identical |

## Independence

Before the blind counts were pushed (dc0431de), only the issue, the T203 section of
results/t201_205.md, T203's task row, F205 and the raw format of ZL3b were read. F205's caveat
mentions the native replay's p of .9220.

Earlier tasks had shown this runner t156_161.py, zl_lines, vx.py, t170_176.py, t162_169.py,
t130_133.py, t184_192.py, t193_200.py, t082_herbal_ab.py and t083_ab_bimodal.py. vx.py is one of
T203's imports. The blind pass did not follow it: it read every page and counted joined glyphs.
The runner's handover notes, checked at the end, add t252_joins.py, scorecard.py, mx.py,
t796_rerun.py lines and the t052_respell overlap. mx.py is also imported by T203.

Read afterwards: t201_205.py, vx.py, the label reader in t093_094_145_146_148.py, setup in mx.py,
the Bible loader in slot_types.py, and the READMEs of T904 and earlier recounts. Nothing was
imported from them.
