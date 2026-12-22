"""Load twelve opening classes and construct the null without reading observed runs."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t637_openings as gc
import t644_position as pos

ROOT = Path(__file__).resolve().parents[1] / "results/t661"
CODES = dict(zip("q ch sh o d y s t k p f".split(), "qCHodystkpf", strict=True))


def read(path):
    def code(g):
        return CODES.get(g[1] if g in ("ckh", "cth", "cph", "cfh") else g, "X")
    return ["".join(map(code, glyphs)) for glyphs, _, _ in pos.load(path)]


def load(repo, dl):
    gc.shares.old.vx.setup(repo, dl)
    folder = repo / "voynich_20261028/data"
    data = {name: read(folder / f"{name}-n.txt") for name in ("ZL3b", "IT2a")}
    with TemporaryDirectory(dir=ROOT) as tmp:
        path = Path(tmp) / "GC-eva.txt"
        gc.iv.render(dl / "ivtff/GC2a-n.txt", gc.mapping.tables()["GC"], path)
        data["GC2a"] = read(path)
    return data
