"""T630: T612's alternation test with the plant at 20% of pages and Random(630) seeds. Plan: results/t630/plan.md.
Usage: python3 -I -B t630_alternation.py REPO BIBLES WORK DL OUTDIR STAGE [A|B]
STAGE: repro | ctl L | ctlreport | run L | report | power L  (T612's stages; run refuses unless controls.json passed)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t612_alternation as T  # noqa: E402

FRAC = .20
T.FRAC_PLANT = FRAC
T.SEED_SHUF, T.SEED_CHAIN, T.SEED_CTL = 630, 6301, 6300
_planted = T.planted_fg
T.planted_fg = lambda D, rng, base_fg, top6, frac=FRAC: _planted(D, rng, base_fg, top6, frac)


def relabel(src, dst):
    s = (T.OUT / src).read_text()
    for a, b in (("T612", "T630"), ("seed 612", "seed 630"), ("10% of pages", "20% of pages"), ("`plan.md`", "`plan.md` (T630)")):
        s = s.replace(a, b)
    (T.OUT / dst).write_text(s)


if __name__ == "__main__":
    T.OUT.mkdir(parents=True, exist_ok=True)
    st = sys.argv[6]
    if st == "ctlreport": T.ctlreport(); relabel("controls.md", "controls.md")
    elif st == "report":
        T.report(); relabel("t612.md", "t630.md"); (T.OUT / "t612.md").unlink()
        for L in "AB": (T.OUT / f"t612_{L}.json").rename(T.OUT / f"t630_{L}.json")
    elif st == "run": T.run(sys.argv[7])
    else: {"repro": T.O.repro, "ctl": lambda: T.ctl(sys.argv[7]), "power": lambda: T.power(sys.argv[7])}[st]()
