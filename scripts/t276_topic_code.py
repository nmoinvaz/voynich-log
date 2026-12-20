"""T276: topic drift through a rank-matched whole-word code (Pliny, Latin Bible), vs shuffled controls.
Usage: t276_topic_code.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from scorecard import structure, words  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t253_pages import cut  # noqa: E402
from t255_e_habit import over_all  # noqa: E402
from t268_crosspage import page_streams  # noqa: E402
from t275_scalefree import dcurve, SEPS  # noqa: E402

def code(plain, vtypes, rare, rnd):
    order = [w for w, _ in Counter(plain).most_common()]; mp = {}
    for i, w in enumerate(order): mp[w] = vtypes[i] if i < len(vtypes) else rnd.choice(rare)
    return [mp[w] for w in plain]

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); dl = Path(sys.argv[4]); V = structure("B"); VW = words(V); vc = Counter(VW)
    vtypes = [w for w, _ in vc.most_common()]; rare = [w for w, n in vc.items() if n == 1]; sizes = [len(p) for p in (
        [w for para in pg for ln in para for w in ln] for pg in V)]; n = sum(sizes)
    texts = {"Pliny 20-27": [w.lower() for w in pliny(dl, set(range(20, 28)))][:n], "Latin Bible (from Genesis)": [w.lower() for w in vx.bible("Latin")][:n]}
    vs = [w for p in page_streams(V) for w in p]; vcur = dcurve(vs); vpages = [p for p in ([w for para in pg for ln in para for w in ln] for pg in V) if len(p) >= 30]
    print("## T276: topic drift through a whole-word code (B layout)\n\n| Text | " + " | ".join(str(s) for s in SEPS) + " | D(6144) - D(24) | Page style |\n|---|" + "---:|" * (len(SEPS) + 2))
    print(f"| **Voynich B** | " + " | ".join(f"{vcur[s][0]:.2f}" if s in vcur else "" for s in SEPS) + f" | {vcur[6144][0] - vcur[24][0]:+.2f} | {over_all(vpages)[0]:.2f} |", flush=True)
    res = {}
    for name, plain in texts.items():
        for lab, p in ((name, plain), (name + ", shuffled", random.Random(5).sample(plain, len(plain)))):
            cw = code(p, vtypes, rare, random.Random(9)); pages = [q for q in cut(cw, sizes) if len(q) >= 30]; cv = dcurve(cw); st = over_all(pages)[0]
            res[lab] = (cv[6144][0] - cv[24][0], st, cv[6144][0])
            print(f"| {lab}, coded | " + " | ".join(f"{cv[s][0]:.2f}" if s in cv else "" for s in SEPS) + f" | {res[lab][0]:+.2f} | {st:.2f} |", flush=True)
    neg = all(res[k][0] < .05 and res[k][1] < 1.5 for k in res if k.endswith("shuffled"))
    print(f"\n- Negative controls (shuffled, coded): {'PASS' if neg else 'FAIL'}")
    for name in texts:
        g, st, d = res[name]; v = "Voynich scale" if abs(st - 5.69) <= .25 * 5.69 and abs(d - vcur[6144][0]) <= .15 else "part" if st >= 2.5 else "no"
        print(f"- {name}: page style {st:.2f}, D(6144) {d:.2f} -> {v if neg else 'no verdict'}")
