"""Runs-of-4 median with B pages sorted by folio number instead of ZL file order.

usage: t1493_order.py DL_DIR OUT_DIR
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1493_second import CODE, DRAWS, load, medians, write  # noqa: E402


def folio(page):
    return int(re.match(r"f(\d+)", page["name"])[1]), page["name"]


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    pages = load(dl / "ivtff" / "ZL3b-n.txt", CODE)
    rows = []
    for order, p in (("file", pages), ("folio number", sorted(pages, key=folio))):
        _, r = medians(p, CODE, DRAWS, lambda n: f"t1493-code-{n}")
        moved = sum(a["name"] != b["name"] for a, b in zip(pages, p))
        rows.append([order, moved, f"{r['runs4'][0]:.4f}"])
    write(out / "order.csv", ["page_order", "pages_moved", "runs4_median"], rows)


if __name__ == "__main__":
    main()
