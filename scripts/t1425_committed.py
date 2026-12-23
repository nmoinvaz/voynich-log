"""T124's committed length_info and reader, run after the recount. Usage: t1425_committed.py REPO DL"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
repo, dl = Path(sys.argv[1]), Path(sys.argv[2])
sys.argv = ["", str(repo), str(dl / "bible"), "unused-work", str(dl)]
import mx  # noqa: E402
import t123_126 as t  # noqa: E402

mx.setup(repo, dl)
print("lang,lines,share_pct")
for lang in "AB":
    lines = mx.lines(mx.voynich_text(lang))
    print(f"{lang},{len(lines)},{100 * t.length_info(lines):.4f}")
