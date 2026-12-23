"""T1535 diagnostic, run after the counts were pushed: diff my syllables against the reviewed
syllabifier (t042_syllables.syllabify, read only after the blind pass) for the first 40,000 words.
Use: python3 -X utf8 -I -B scripts/t1535_compare.py DL RUN_DIR OUT_CSV
"""
import csv
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DL, RUN, OUTCSV = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.argv = [sys.argv[0], str(REPO), str(DL / "bible"), str(RUN), str(DL)]
sys.path.insert(0, str(HERE))
import compare8 as c8  # noqa: E402
import slot_types as st  # noqa: E402
from t042_syllables import VOW, syllabify  # noqa: E402

c8.setup(REPO, DL)
rows, summary = [], []
for L in ("Latin", "Italian", "German"):
    words = st.bible(L)[:40000]
    mine = (RUN / f"syllables_{L.lower()}.txt").read_text(encoding="utf-8").split("\n")[:40000]
    differ = 0
    kinds = Counter()
    for i, (w, m) in enumerate(zip(words, mine), 1):
        r = "-".join(syllabify(w, VOW[L]))
        if r != m:
            differ += 1
            kinds[(m, r) if False else "".join(w)] += 0
            if len([x for x in rows if x[0] == L]) < 12:
                rows.append([L, f"{RUN.as_posix()}/syllables_{L.lower()}.txt:{i}", "".join(w), m, r])
    ru = []
    for w in words:
        s = syllabify(w, VOW[L])
        ru += ["".join(s[i:i + 2]) for i in range(0, len(s), 2)]
    mu = (RUN / f"units_{L.lower()}.txt").read_text(encoding="utf-8").split("\n")[:-1]
    ru = ru[:len(mu)]
    ud = sum(a != b for a, b in zip(mu, ru))
    first = next((i for i, (a, b) in enumerate(zip(mu, ru), 1) if a != b), 0)
    summary.append([L, "ALL", f"words differing {differ} of {len(words)}; unit lines differing {ud} of {len(mu)}; "
                    f"first unit line {first or 'none'}", "", ""])
with open(OUTCSV, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["language", "case", "word", "mine", "reviewed"])
    w.writerows(summary + rows)
for r in summary:
    print(r[0], r[2])
