"""T280: page variation and slow drift in the archive's copying scribe (S79 fabriquer3, REGLAGES3) vs Voynich B.
Usage: t280_s79_pages.py REPO"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t255_e_habit import over_all  # noqa: E402
from t275_scalefree import dcurve, SEPS  # noqa: E402

GROUPS = (("glyph", "glyph "), ("start", "starts with ", "start "), ("end", "ends with ", "ending "), ("word", "word "))

def row(name, pages):
    pg = [[tuple(vx.glyphs(w)) for l in p for w in l if w] for p in pages]; flat = [w for p in pg for w in p]
    med, _, o = over_all([p for p in pg if len(p) >= 30]); v = list(o.values()); cv = dcurve(flat)
    gm = [statistics.median([o[k] for k in o if any(k.startswith(x) for x in pre)]) for _, *pre in GROUPS]
    r = dict(style=med, share=sum(x > 2 for x in v) / len(v), rise=cv[6144][0] - cv[384][0], cv={s: cv[s][0] for s in cv}, gm=gm)
    print(f"| {name} | {med:.2f} | {r['share']:.0%} | {' / '.join(f'{x:.1f}' for x in gm)} | " + " | ".join(f"{r['cv'][s]:.2f}" if s in r['cv'] else "" for s in SEPS[:9])
          + f" | {r['rise']:+.2f} |", flush=True)
    return r

if __name__ == "__main__":
    repo = Path(sys.argv[1]).resolve(); mx.setup(str(repo), str(Path.home() / "Source/voynich-log/dl"))
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1, fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    sys.argv = argv; R = json.loads((fab / "REGLAGES3.json").read_text())
    V = F3.B.voynich("ZL", "B")
    print("## T280: S79 copying scribe (v3, REGLAGES3) vs Voynich B, page variation and drift\n")
    print("| Text | Page style | Share > 2 | Median glyph / start / end / word | " + " | ".join(str(s) for s in SEPS[:9]) + " | Rise 384 -> 6144 |\n|---|---:|---:|---|" + "---:|" * 10)
    rv = row("Voynich B (ZL, S79 loader)", V); sh = list(V); random.Random(3).shuffle(sh); rs = row("Voynich B, page order shuffled", sh)
    mep, res, _ = F2.section("B", R["reserve"]); F3.CHAINE.clear(); F3.CHAINE.update(F3.apprendre(res)); out = []
    for g in (11, 12, 13): out.append(row(f"S79 v3, seed {g}", F1.fabriquer(mep, res, R, g)))
    ok = rv["rise"] >= .15 and abs(rs["rise"]) < .07
    pv = sum(abs(r["style"] - rv["style"]) <= .25 * rv["style"] and r["share"] >= .85 for r in out); sd = sum(r["rise"] >= .5 * rv["rise"] for r in out)
    print(f"\n- Control (Voynich rise {rv['rise']:+.2f} >= 0.15; shuffled page order {rs['rise']:+.2f}, |.| < 0.07): {'PASS' if ok else 'FAIL'}")
    print(f"- Page variation reproduced: {pv}/3 seeds -> {('yes' if pv >= 2 else 'no') if ok else 'no verdict'}")
    print(f"- Slow drift reproduced: {sd}/3 seeds -> {('yes' if sd >= 2 else 'no') if ok else 'no verdict'}")
