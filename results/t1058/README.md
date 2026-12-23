supported

T443 reproduces: the replayed t443.md is byte-identical to results/t443/t443.md (sha256 45c35541...03ae), and every number in F519 agrees with it at the logged rounding. F519's own verdict (refuted) is unchanged.

Full replay of all 18 rows, one process, no subset. The script was not changed or copied, and no wrapper was needed (it starts no pool).

## Command

From the worktree root; `<scratch>` is an empty folder under /private/tmp.

    nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t443_duration_budget.py \
      ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch> ~/Source/voynich-log/dl results/t1058/replay/t443.md

| Command | Exit code |
|---|---:|
| replay (26 s wall, 30 min cap) | 0 |
| `cmp results/t443/t443.md results/t1058/replay/t443.md` | 0 |

## Rows of t443.md

| Row | Words | Units | CV signs/word | R (two directions) | Replayed CV, R | Match |
|---|---:|---:|---:|---|---|---|
| Latin | 35,000 | 23 | 0.491 | 0.953 (0.953, 0.953) | 0.491, 0.953 (0.953, 0.953) | yes |
| Italian | 35,000 | 22 | 0.563 | 0.917 (0.915, 0.918) | 0.563, 0.917 (0.915, 0.918) | yes |
| German | 35,000 | 25 | 0.452 | 0.873 (0.871, 0.875) | 0.452, 0.873 (0.871, 0.875) | yes |
| French | 35,000 | 25 | 0.558 | 0.918 (0.918, 0.917) | 0.558, 0.918 (0.918, 0.917) | yes |
| English | 35,000 | 25 | 0.449 | 0.898 (0.898, 0.899) | 0.449, 0.898 (0.898, 0.899) | yes |
| Czech | 35,000 | 23 | 0.544 | 0.961 (0.961, 0.960) | 0.544, 0.961 (0.961, 0.960) | yes |
| Hungarian | 35,000 | 23 | 0.596 | 0.949 (0.949, 0.949) | 0.596, 0.949 (0.949, 0.949) | yes |
| Finnish | 35,000 | 21 | 0.469 | 0.925 (0.922, 0.927) | 0.469, 0.925 (0.922, 0.927) | yes |
| Greek | 35,000 | 25 | 0.502 | 0.912 (0.913, 0.912) | 0.502, 0.912 (0.913, 0.912) | yes |
| Hebrew | 35,000 | 27 | 0.318 | 0.930 (0.927, 0.933) | 0.318, 0.930 (0.927, 0.933) | yes |
| Arabic | 35,000 | 31 | 0.357 | 0.953 (0.951, 0.954) | 0.357, 0.953 (0.951, 0.954) | yes |
| Turkish | 35,000 | 23 | 0.448 | 0.942 (0.943, 0.941) | 0.448, 0.942 (0.943, 0.941) | yes |
| Naibbe | 23,000 | 22 | 0.314 | 0.871 (0.871, 0.872) | 0.314, 0.871 (0.871, 0.872) | yes |
| Timm | 10,832 | 22 | 0.327 | 0.964 (0.972, 0.955) | 0.327, 0.964 (0.972, 0.955) | yes |
| Latin, planted budget s = 1 | 35,000 | 23 | 0.160 | 0.741 (0.742, 0.740) | 0.160, 0.741 (0.742, 0.740) | yes |
| Latin, planted budget s = 2 | 35,000 | 23 | 0.201 | 0.938 (0.938, 0.938) | 0.201, 0.938 (0.938, 0.938) | yes |
| ZL | 34,190 | 25 | 0.368 | 0.873 (0.872, 0.875) | 0.368, 0.873 (0.872, 0.875) | yes |
| IT2a | 33,878 | 25 | 0.348 | 0.864 (0.862, 0.866) | 0.348, 0.864 (0.862, 0.866) | yes |

The lowest natural R (0.873), the strong plant (0.741), the control pass, both Voynich readings (refuted) and the final verdict also match. The long-sign lists are covered by the byte comparison.

## Findings row F519

| F519 number | Logged | Replayed | Match |
|---|---|---|---|
| R Voynich ZL / IT2a | .873 / .864 | 0.873 / 0.864 | yes |
| R German | .873 | 0.873 | yes |
| R other languages | .90-.96 | 0.898-0.961 | yes |
| R natural range | .873-.961 | 0.873-0.961 | yes |
| R Naibbe | .871 | 0.871 | yes |
| R Timm | .964 | 0.964 | yes |
| R planted s=1 / s=2 | .741 / .938 | 0.741 / 0.938 | yes |
| CV Voynich ZL / IT2a | .368 / .348 (.35-.37) | 0.368 / 0.348 | yes |
| CV Hebrew / Arabic | .318 / .357 (.32 / .36) | 0.318 / 0.357 | yes |
| CV Naibbe / Timm | .314 / .327 (.31 / .33) | 0.314 / 0.327 | yes |
| CV European | .45-.60 | 0.449-0.596 (nine European Bibles) | yes |

## Disagreements with the text

No number differs. One wording note: F519 says the Voynich's other half is "no more even" than German's, while IT2a (0.864) is 0.009 below German (0.873). This is inside the rule's .02 margin, so the logged verdict holds.

## Inputs

Python 3.14.7. Research checkout 816e49d8 (clean). Bibles from dl/bible at commit 44e5fca1.

| File | sha256 (first 16) |
|---|---|
| voynich_20261028/data/ZL3b-n.txt | bf5b6d4ac1e3a51b |
| voynich_20261028/data/IT2a-n.txt | 7f27a8b0feed8f6d |
| voynich_20261028/controls/generated/naibbe_ciphertext.txt | 0a513353388ab77a |
| voynich_phase6/data/timm_generated_text.txt | 75e3bab72b7b9104 |
