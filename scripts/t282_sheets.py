"""T282: were pages written on flat sheets, one side at a time? Same-side vs opposite-side style distance within sheets.
Usage: t282_sheets.py REPO BIBLES WORK DL"""
import random, re, statistics, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t253_pages import features  # noqa: E402

MINW = 30
FIRST, SECOND = "abcdef", "uvwxyz"

def load(repo):
    H = headers(repo); words, order = defaultdict(list), []
    for lang, pg, w, *_ in zl_lines(repo):
        m = re.match(r"f(\d+)([rv])", pg); key = (int(m[1]), m[2])
        if key not in words: order.append(key)
        words[key] += [tuple(x) for x in w]
    info = {}
    for pg, h in H.items():
        m = re.match(r"f(\d+)([rv])", pg); key = (int(m[1]), m[2])
        if key not in info: info[key] = h
    qorder = []
    for k in order:
        if info[k]["Q"] not in qorder: qorder.append(info[k]["Q"])
    pos = {k: (qorder.index(info[k]["Q"]), ord(info[k]["P"])) for k in order}
    return words, info, order, pos

def sheets(words, info, pos, langs):
    g = defaultdict(dict)
    for k, h in info.items():
        if k not in words or "B" not in h: continue
        half = 0 if h["F"] in FIRST else 1 if h["F"] in SECOND else None
        if half is not None: g[(h["Q"], h["B"])][(half, k[1])] = k
    out = []
    for sid, d in g.items():
        if len(d) != 4: continue
        fr, fv, sr, sv = d[(0, "r")], d[(0, "v")], d[(1, "r")], d[(1, "v")]
        if len({langs[k] for k in (fr, fv, sr, sv)}) != 1 or langs[fr] not in ("A", "B") or min(len(words[k]) for k in (fr, fv, sr, sv)) < MINW: continue
        if pos[sr][1] - pos[fv][1] == 1: continue
        out.append((sid, langs[fr], fr, fv, sr, sv))
    return out

class Dist:
    def __init__(self, pages_by_lang):
        self.F = {L: list(features([w for p in ps for w in p]).values()) for L, ps in pages_by_lang.items()}

    def __call__(self, L, a, b):
        tot, n = 0.0, 0
        for f in self.F[L]:
            xa = [f(w) for w in a]; xb = [f(w) for w in b]; allx = xa + xb; v = statistics.pvariance(allx)
            if v <= 1e-12: continue
            tot += (sum(xa) / len(xa) - sum(xb) / len(xb)) ** 2 / (v * (1 / len(xa) + 1 / len(xb))); n += 1
        return tot / n

def analyse(words, langs, pos, sh, dist):
    cache = {}
    def D(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache: cache[k] = dist(langs[a], words[a], words[b])
        return cache[k]
    on_sheet = {frozenset((x, y)) for _, _, *ks in sh for x in ks for y in ks}
    curve = defaultdict(lambda: defaultdict(list))
    quires = defaultdict(list)
    for k in words:
        if len(words[k]) >= MINW and k in pos and langs[k] in ("A", "B"): quires[(pos[k][0], langs[k])].append(k)
    for (q, L), ks in quires.items():
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                if frozenset((a, b)) in on_sheet: continue
                curve[(q, L)][abs(pos[a][1] - pos[b][1])].append(D(a, b))
    def dhat(q, L, d):
        c = curve[(q, L)]
        if not c: return None
        near = min(c, key=lambda x: (abs(x - d), x)); return statistics.mean(c[near])
    rows = []
    for sid, L, fr, fv, sr, sv in sh:
        same = (D(fr, sv) + D(fv, sr)) / 2; opp = (D(fr, sr) + D(fv, sv)) / 2; q = pos[fr][0]
        dd = lambda a, b: abs(pos[a][1] - pos[b][1])
        hs = [dhat(q, L, dd(fr, sv)), dhat(q, L, dd(fv, sr)), dhat(q, L, dd(fr, sr)), dhat(q, L, dd(fv, sv))]
        pred = (hs[0] + hs[1]) / 2 - (hs[2] + hs[3]) / 2 if None not in hs else 0.0
        rows.append(dict(sid=sid, L=L, same=same, opp=opp, raw=same - opp, pred=pred, x=same - opp - pred, leaf=(D(fr, fv) + D(sr, sv)) / 2))
    return rows

def boot(xs, reps=2000, seed=3):
    rnd = random.Random(seed); ms = sorted(statistics.mean(rnd.choices(xs, k=len(xs))) for _ in range(reps))
    return statistics.mean(xs), ms[int(.025 * reps)], ms[int(.975 * reps) - 1]

def fill(order_keys, sizes, stream):
    out, i = {}, 0
    for k in order_keys: out[k] = stream[i:i + sizes[k]]; i += sizes[k]
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    words, info, order, pos = load(repo); langs = {k: info[k].get("L", "?") for k in words}
    sh = sheets(words, info, pos, langs)
    keep = [k for k in order if len(words[k]) >= MINW and langs[k] in "AB"]
    by_lang = {L: [words[k] for k in keep if langs[k] == L] for L in "AB"}; dist = Dist(by_lang)
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    sizes = {k: len(words[k]) for k in keep}; need = sum(sizes.values()); tm = (tm * (need // len(tm) + 1))[:need]
    wpos = {}
    for sid, L, fr, fv, sr, sv in sh:
        for side, ks in ((0, (fr, sv)), (1, (fv, sr))):
            for j, k in enumerate(ks): wpos[k] = (pos[k][0], int(sid[1]), side, j)
    flat_order = sorted(keep, key=lambda k: wpos.get(k, (pos[k][0], 0, -1, pos[k][1])))
    texts = {"Voynich": words, "Timm, flat-sheet order (control)": fill(flat_order, sizes, tm), "Timm, reading order (control)": fill(keep, sizes, tm)}
    print(f"## T282: flat-sheet writing test ({len(sh)} complete sheets: {sum(r[1] == 'A' for r in sh)} A, {sum(r[1] == 'B' for r in sh)} B; Timm text {len(set(map(tuple, tm)))} types, reused cyclically to {need} words)\n")
    print("| Text | Subset | Sheets | Same-side D | Opposite-side D | Raw diff | Predicted from distance | Excess (95% CI) | Same < opposite | Same-leaf D |\n|---|---|---:|---:|---:|---:|---:|---|---:|---:|")
    res = {}
    for name, W in texts.items():
        if name != "Voynich":
            dist = Dist({L: [W[k] for k in keep if langs[k] == L] for L in "AB"})
        rows = analyse(W, langs, pos, sh, dist)
        for sub in ("A+B", "A", "B"):
            rs = [r for r in rows if sub == "A+B" or r["L"] == sub]
            if len(rs) < 3: continue
            m, lo, hi = boot([r["x"] for r in rs]); res[(name, sub)] = (m, lo, hi)
            print(f"| {name} | {sub} | {len(rs)} | {statistics.mean(r['same'] for r in rs):.2f} | {statistics.mean(r['opp'] for r in rs):.2f} | {statistics.mean(r['raw'] for r in rs):+.2f} | "
                  f"{statistics.mean(r['pred'] for r in rs):+.2f} | {m:+.2f} ({lo:+.2f} to {hi:+.2f}) | {sum(r['same'] < r['opp'] for r in rs)}/{len(rs)} | {statistics.mean(r['leaf'] for r in rs):.2f} |", flush=True)
    f, r_ = res[("Timm, flat-sheet order (control)", "A+B")], res[("Timm, reading order (control)", "A+B")]
    ok = f[2] < 0 and r_[1] <= 0 <= r_[2]; v = res[("Voynich", "A+B")]
    verdict = "supported" if v[2] < 0 else "reversed" if v[1] > 0 else "not supported"
    print(f"\n- Controls (flat-sheet CI below 0: {f[2]:+.2f}; reading order CI includes 0: {r_[1]:+.2f} to {r_[2]:+.2f}): {'PASS' if ok else 'FAIL'}")
    print(f"- Voynich A+B excess {v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f}) -> {verdict if ok else 'no verdict'}")
