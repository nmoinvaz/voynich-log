"""T290: near-the-pen scribe (L 60, v 0.8) with S79 swaps weighted by how many Voynich B type pairs they link, retuned as T287, B.
Usage: t290_favorites.py REPO BIBLES WORK DL"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t280_s79_pages import row  # noqa: E402
from t286_near_pen import fabriquer  # noqa: E402

L, VV, TRIALS = 60, 0.8, 40
KEY = (24, 384, 6144)

def drift_miss(r, rv):
    m = []
    if abs(r["style"] - rv["style"]) > .25 * rv["style"]: m.append("page style")
    if abs(r["rise"] - rv["rise"]) > .10: m.append("rise")
    if any(abs(r["cv"][k] - rv["cv"][k]) > .10 for k in KEY): m.append("curve")
    return m, abs(r["style"] - rv["style"]) / rv["style"] + abs(r["rise"] - rv["rise"]) + sum(abs(r["cv"][k] - rv["cv"][k]) for k in KEY)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve()
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv; F3.B.N_MEL = 8
    base = json.loads((fab / "REGLAGES.json").read_text()); INT = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
    V = F3.B.voynich("ZL", "B"); TY = {w for p in V for l in p for w in l if w}; WT = []
    for a, b in F1.RETOUCHES:
        n = 0
        for w in TY:
            t = "^" + w + "$"
            for i in range(len(t)):
                if t.startswith(a, i):
                    x = (t[:i] + b + t[i + len(a):]).replace("^", "").replace("$", "")
                    if x != w and x in TY: n += 1
        WT.append(1 + n)
    print("Swap weights: " + ", ".join(f"{a}>{b} {n}" for (a, b), n in sorted(zip(F1.RETOUCHES, WT), key=lambda x: -x[1])) + "\n")
    def fav(w, rr):
        for _ in range(8):
            a, b = rr.choices(F1.RETOUCHES, WT)[0]; t = "^" + w + "$"; pos = [i for i in range(len(t)) if t.startswith(a, i)]
            if not pos: continue
            i = rr.choice(pos); n = (t[:i] + b + t[i + len(a):]).replace("^", "").replace("$", "")
            if 1 <= len(n) <= 12 and n != w: return n
        return w
    F1.retoucher = fav
    print("| Text | Page style | Share > 2 | Median glyph / start / end / word | 24 | 48 | 96 | 192 | 384 | 768 | 1536 | 3072 | 6144 | Rise |\n|---|---:|---:|---|" + "---:|" * 10)
    rv = row("Voynich B", V)
    def evaluate(R, g, name):
        mep, res, VOC = F2.section("B", R["reserve"]); p = fabriquer(F1, mep, res, R, g, VV, L); r = row(name, p)
        m = F3.B.mesurer(p); fl = [w for pg in p for l in pg for w in l]
        m["mots_existants"] = round(sum(w in VOC for w in fl) / len(fl), 4); m["formes_existantes"] = round(sum(w in VOC for w in set(fl)) / len(set(fl)), 4)
        sm, sd = F2.note(m, INT); dm, dd = drift_miss(r, rv); return dict(R=R, s79=sm, drift=dm, score=(len(sm) + len(dm), sd + dd), r=r)
    rnd = random.Random(20261222); trials = []
    for t in range(TRIALS):
        R = dict(base) if t == 0 else F2.varier(base if not trials else min(trials, key=lambda e: e["score"])["R"], rnd)
        e = evaluate(R, 1, f"trial {t}"); trials.append(e)
        print(f"<!-- trial {t}: S79 misses {len(e['s79'])} {e['s79']}, drift misses {e['drift']} -->", flush=True)
    best = min(trials, key=lambda e: e["score"])
    print("\nBest settings: " + json.dumps(best["R"]))
    test = [evaluate(best["R"], g, f"test seed {g}") for g in (21, 22, 23)]
    sm = statistics.mean(len(e["s79"]) for e in test); dh = {k: sum(k not in e["drift"] for e in test) for k in ("page style", "rise", "curve")}
    print(f"\n- Search: best trial S79 misses {len(best['s79'])} ({', '.join(best['s79']) or '-'}), drift misses {best['drift'] or '-'}")
    print(f"- Test seeds 21-23: S79 misses {', '.join(str(len(e['s79'])) for e in test)} (mean {sm:.1f}; {', '.join(sorted(set(k for e in test for k in e['s79']))) or '-'}); "
          f"drift bars held: page style {dh['page style']}/3, rise {dh['rise']}/3, curve {dh['curve']}/3")
    dr = all(v >= 2 for v in dh.values())
    print(f"- Verdict: {'supported' if dr and sm <= 2 else 'partial' if dr and sm < 5.0 else 'not supported'}")
