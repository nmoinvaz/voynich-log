"""T1597: compare my alignment and pairs with the reviewed T123 functions, chant by chant.
Run after the blind pass. Usage: t1597_cross.py DL_DIR OUT_DIR REPO WORK"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DL, OUT = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(HERE))
sys.argv = [sys.argv[0], sys.argv[3], str(DL / "bible"), sys.argv[4], str(DL)]  # read at import by vx
import t1597_recount as mine  # noqa: E402
import t123_126 as reviewed  # noqa: E402

mine.below_normal()
rows = mine.read_rows(DL / "cantus/csv/chant.csv")
ours = {g: [] for g in mine.GENRES}
for genre, text, vol, _ in rows:
    if genre in ours:
        words, _ = mine.text_words(text, "delete", "join")
        marks = mine.melody_marks(vol)
        if len(words) >= 8 and len(words) == len(marks):
            ours[genre].append([(m, tuple(w)) for w, m in zip(words, marks)])
theirs = reviewed.aligned(DL, mine.GENRES)
result = {}
for g in mine.GENRES:
    kept, pairs = reviewed.mx.retention(theirs[g], {"bar"})
    result[g] = {"chants": len(theirs[g]), "pairs": pairs, "kept": None if kept is None else f"{kept:.0%}",
                 "same_chants_words_and_marks": ours[g] == theirs[g]}
(OUT / "cross.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n",
                                encoding="utf-8", newline="\n")
print(json.dumps(result, indent=1))
