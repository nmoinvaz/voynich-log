"""T233: is the Voynich's drift a shifting window of glyphs (usage) or of words (topic)?
Usage: t233_window.py REPO BIBLES WORK DL"""
import random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t177_183 import voy_pages, drift, gens  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

def cut80(ws, rnd): return rnd.sample(ws, 80)

def both(pages):
    wd = drift([list(p) for p in pages]); gd = drift([[g for w in p for g in w] for p in pages]); return wd, gd

def folio_key(p): return (int(re.match(r"f(\d+)", p)[1]), p)

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl = Path(sys.argv[1]), Path(sys.argv[4]); H = headers(repo); rnd = random.Random(233)
    groups = {}
    for L, h, s, name in (("A", "1", "H", "Voynich A, hand 1, herbal"), ("B", "2", "B", "Voynich B, hand 2, biological"),
                          ("B", "2", "H", "Voynich B, hand 2, herbal"), ("B", "3", "S", "Voynich B, hand 3, stars")):
        by = voy_pages(L); ps = sorted([p for p in by if len(by[p]) >= 80 and H[p].get("H") == h and H[p].get("I") == s], key=folio_key)
        groups[name] = [cut80(by[p], rnd) for p in ps]
    pl = [tuple(w.replace("j", "i").replace("v", "u")) for w in pliny(dl, set(range(20, 28)))]; step = (len(pl) - 80) // 59
    plp = [pl[i:i + 80] for i in range(0, 60 * step, step)][:60]
    n = sum(len(p) for p in plp); k = 0; win = []
    for p in plp:
        q = []
        for w in p:
            nw = []
            for c in w:
                nw.append(c.upper() if rnd.random() < k / n else c); k += 1 / len(w)
            q.append(tuple(nw))
        win.append(q)
    _, nb = gens(repo); nbp = [nb[i:i + 80] for i in range(0, 60 * 80 * 3, 80 * 3)][:60]
    cases = [("Control: Pliny, topic only (word drift, weak glyph drift)", plp), ("Control: Pliny with a sliding spelling window (glyph drift)", win),
             ("Control: Naibbe (neither)", nbp)] + list(groups.items())
    print("## T233: shifting glyph window or topic? Drift within hand and section\n")
    print("| Text | Pages | Word drift rho (p) | Glyph drift rho (p) | Glyph / word rho |\n|---|---:|---:|---:|---:|")
    for name, P in cases:
        (wr, wp), (gr, gp) = both(P)
        print(f"| {name} | {len(P)} | {wr:+.2f} ({wp:.3f}) | {gr:+.2f} ({gp:.3f}) | {gr / wr if abs(wr) > .02 else float('nan'):.2f} |", flush=True)
    print()
