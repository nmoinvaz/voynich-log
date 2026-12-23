# T1393: recount of T197 (F200)

## Verdict: supported

Every number in F200 and in the T197 table reproduces under the reviewed code's conventions.

| Value | T197 | Recount | Tolerance |
|---|---:|---:|---:|
| Label words | 1,010 | 1,010 | exact |
| Paragraph words | 34,737 | 34,737 | exact |
| Label share starting with o | 52.5% | 52.5% | exact |
| Text share starting with o | 20.6% | 20.6% | exact |
| Label range | 49.5-55.4 | 49.4-55.5 | 1.25 pp |
| Text range | 20.2-21.0 | 20.1-21.0 | 0.22 pp |
| Ratio of shares | 2.5 | 2.55 | 2.25 to 2.75 |

The ranges are disjoint, so the call follows. checks.csv has every row. None fails.

A replay of T197's own 200-draw bootstrap gives 49.505-55.446 and 20.169-20.981 (replay.csv).
All four bounds round to the printed values. It never decides.

The committed loader, which keeps `{...}` letters, reproduces the logged counts. A loader that
deletes them gives 1,013 label words and 34,820 text words.

## Blind pass

The blind counts (commit 677a7996) used every page and every token:

| Words | Count | Start with o | 95% range |
|---|---:|---:|---|
| Labels | 1,199 | 53.5% | 50.6%-56.2% |
| Paragraph text | 35,075 | 20.5% | 20.1%-20.9% |

These counts do not match the report's. The difference comes from the steps in unstated.csv,
mainly the skipped Rosettes page and the a-z filter. With all of them applied, the blind parser
gives 1,010 and 34,737. The call holds under every variant in counts.csv.

## Unstated steps

The report section states no parse or bootstrap step.

| Step | Reviewed code | Effect alone, against my blind reading |
|---|---|---|
| Label definition | L loci, every subtype | none |
| Pages | only numbered folios, so no Rosettes page | -157 label words, -39 text words |
| Words | a-z only | -40 label words, -295 text words |
| `<~>` | joins words | -6 text words |
| Bootstrap | 200 draws, seed 1, `s[5]` and `s[194]` | bounds within 0.15 pp |

## Notes for the reader

- F200 does not say that the Rosettes page is left out. With it in, the label share is 53.8%,
  1.3 points higher, and the call is unchanged (`reviewed_plus_rosettes` in counts.csv).
- My blind parser left the two `<@H=n>` hand tags inside their words. The fix came after the blind
  push and changes no blind count.
- After the blind push the `<->` joining variant was narrowed to `<->` alone, as plan.md states.
  It had also joined `<~>`. Its rows in counts.csv moved slightly.

## Text slips

- tasks.csv:199 (row T198) holds the question and rule of the report's T197 section. Its
  finding_ids says F201, which is the zodiac label finding. F200 is the right one.
- tasks.csv:198 (row T197) holds the question of the report's T200 section.
- findings.csv:201 (F200) already records the rotation.

## Exposure

Earlier tasks had this runner read t201_205.py, t156_161.py, t162_169.py, t184_192.py,
t177_183.py, vx.py and the T142 and T146 scripts. vx.py, t156_161.py and t184_192.py are imports
of T197's script. None of that code was in context during this task, and none was opened before
the blind push. Carried-over notes mention some loader habits, such as `<->` joining words.

## Commands

Python 3.14.10, standard library only. The issue names 3.10; the coordinator's brief names 3.14.

    nice -n 10 python3.14 -I -B scripts/t1393_recount.py    exit 0
    nice -n 10 python3.14 -I -B scripts/t1393_recount.py    exit 0

The two runs give byte-identical counts.csv, checks.csv, replay.csv and output.
The solver built cleanly at 73d38a1c. This recount does not use it.
