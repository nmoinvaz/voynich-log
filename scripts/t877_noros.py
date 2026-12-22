"""T877, after the comparison: the ZL3b cells without the fRos page. No verdict.
Usage: t877_noros.py DL OUT"""
import sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t877_recount as R

dl, out = Path(sys.argv[1]), Path(sys.argv[2])
text = (dl / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8")
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "noros.txt"
    path.write_text("\n".join(l for l in text.splitlines() if not l.startswith("<fRos")), encoding="utf-8")
    pages, _ = R.read_cells(path)
rows = []
for language in "AB":
    cell = R.Cell(pages[language])
    delta = float(cell.rho(cell.z)) - cell.null(f"cell:ZL3b-{language}", R.SHUFFLES).mean()
    rows.append([f"ZL3b-{language}", cell.tokens, cell.pairs, cell.pages, cell.types, f"{delta:.6f}"])
    print(*rows[-1])
R.write(out / "noros.csv", ["cell", "tokens", "pairs", "pages", "types", "delta"], rows)
