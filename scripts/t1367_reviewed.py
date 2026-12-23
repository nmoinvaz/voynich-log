"""Run the reviewed T168 code after the recount, and compare its paragraphs with the recount's.

Usage: t1367_reviewed.py RESEARCH_DIR DATA_DIR OUT_DIR   (DATA_DIR holds ivtff/ and bible/)
"""
import contextlib
import io
import sys
from pathlib import Path

repo, data, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1367_recount as mine  # noqa: E402

mine.low_priority()
sys.argv = ["t162_169.py", str(repo), str(data / "bible"), str(out), str(data)]
import vx  # noqa: E402
vx.setup(repo, data)
import t162_169  # noqa: E402
from t156_161 import voy_paras  # noqa: E402

out.mkdir(parents=True, exist_ok=True)
printed = io.StringIO()
with contextlib.redirect_stdout(printed):
    raw = t162_169.t168_169()

lines = []
for lang in "AB":
    theirs = [[list(line) for line in p] for p in voy_paras(lang)]
    ours = [[[tuple(mine.UNITS.findall(w)) for w in line["words"]] for line in p]
            for p in mine.paragraphs(data / "ivtff" / "ZL3b-n.txt", lang, mine.CODE)]
    differ = sum(a != b for a, b in zip(theirs, ours)) + abs(len(theirs) - len(ours))
    lines.append(f"{lang}: reviewed paragraphs {len(theirs)}, recount {len(ours)}, differing {differ}")

table = printed.getvalue().split("\n## T169")[0].rstrip()
text = table + "\n\n" + "\n".join(f"T168 {lang} raw: {raw[('T168', lang)]!r}" for lang in "AB")
text += "\n\n" + "\n".join(lines) + "\n"
(out / "reviewed.txt").write_text(text, encoding="utf-8", newline="\n")
print(text)
