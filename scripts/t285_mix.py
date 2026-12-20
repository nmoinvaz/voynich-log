"""T285: fallback from the previous page with probability v, else the fixed list (local edits); fit v on page style, test rise and curve.
Usage: t285_mix.py REPO BIBLES WORK DL"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t275_scalefree import SEPS  # noqa: E402
from t280_s79_pages import row  # noqa: E402
from t283_in_view import fabriquer  # noqa: E402

VS = (0.3, 0.5, 0.7, 0.8, 0.9, 0.95)
KEY = (24, 384, 6144)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv
    R = json.loads((fab / "REGLAGES3.json").read_text()); INT = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
    V = F3.B.voynich("ZL", "B")
    print("## T285: previous page with probability v, else the fixed list (local edits), B\n")
    print("| Text | Page style | Share > 2 | Median glyph / start / end / word | " + " | ".join(str(s) for s in SEPS[:9]) + " | Rise 384 -> 6144 |\n|---|---:|---:|---|" + "---:|" * 10)
    rv = row("Voynich B (ZL, S79 loader)", V); sh = list(V); random.Random(3).shuffle(sh); rs = row("Voynich B, page order shuffled", sh)
    mep, res, VOC = F2.section("B", R["reserve"])
    def misses(p):
        m = F3.B.mesurer(p); fl = [w for pg in p for l in pg for w in l]
        m["mots_existants"] = round(sum(w in VOC for w in fl) / len(fl), 4); m["formes_existantes"] = round(sum(w in VOC for w in set(fl)) / len(set(fl)), 4)
        return F2.note(m, INT)[0]
    fit = {v: row(f"fit seed 11, v {v}", fabriquer(F1, mep, res, R, 11, v)) for v in VS}
    vs = min(VS, key=lambda v: abs(fit[v]["style"] - rv["style"]))
    test = []
    for g in (12, 13, 14):
        p = fabriquer(F1, mep, res, R, g, vs); r = row(f"test seed {g}, v* {vs}", p); r["miss"] = misses(p); test.append(r)
    ok = rv["rise"] >= .15 and abs(rs["rise"]) < .07
    rise = sum(abs(r["rise"] - rv["rise"]) <= .10 for r in test); cur = sum(all(abs(r["cv"][k] - rv["cv"][k]) <= .10 for k in KEY) for r in test)
    print(f"\n- Control: {'PASS' if ok else 'FAIL'}; v* = {vs} (seed 11 style {fit[vs]['style']:.2f})")
    print(f"- Test seeds: page style {', '.join(f'{r['style']:.2f}' for r in test)}; rise {', '.join(f'{r['rise']:+.2f}' for r in test)} (within 0.10: {rise}/3); "
          f"curve within 0.10: {cur}/3; S79 misses {', '.join(str(len(r['miss'])) for r in test)} ({', '.join(sorted(set(k for r in test for k in r['miss'])))})")
    print(f"- Verdict: {('supported' if rise >= 2 and cur >= 2 else 'not supported') if ok else 'no verdict'}")
