"""T301: T292 with a size-free page distance d2 = (D - 1)(1/n1 + 1/n2), plus near-pen scribe controls.
Usage: t301_partner_d2.py REPO BIBLES WORK DL"""
import statistics, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t282_sheets import load, sheets, Dist, boot, fill, MINW  # noqa: E402
from t295_common import Scribe  # noqa: E402

class D2(Dist):
    def __call__(self, L, a, b): return 1000 * (super().__call__(L, a, b) - 1) * (1 / len(a) + 1 / len(b))

def analyse(words, langs, pos, sh, dist):
    cache = {}
    def D(a, b):
        k = (min(a, b), max(a, b))
        if k not in cache: cache[k] = dist(langs[a], words[a], words[b])
        return cache[k]
    on_sheet = {frozenset((x, y)) for _, _, *ks in sh for x in ks for y in ks}; curve = defaultdict(lambda: defaultdict(list)); quires = defaultdict(list)
    for k in words:
        if len(words[k]) >= MINW and k in pos and langs[k] in ("A", "B"): quires[(pos[k][0], langs[k])].append(k)
    for (q, L), ks in quires.items():
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                if frozenset((a, b)) not in on_sheet: curve[(q, L)][abs(pos[a][1] - pos[b][1])].append(D(a, b))
    def dhat(q, L, d):
        c = curve[(q, L)]
        if not c: return None
        near = min(c, key=lambda x: (abs(x - d), x)); return statistics.mean(c[near])
    rows = []
    for sid, L, fr, fv, sr, sv in sh:
        q = pos[fr][0]; dd = lambda a, b: abs(pos[a][1] - pos[b][1]); cross = [(fr, sr), (fr, sv), (fv, sr), (fv, sv)]
        if dhat(q, L, 1) is None: continue
        obs = statistics.mean(D(a, b) for a, b in cross); pred = statistics.mean(dhat(q, L, dd(a, b)) for a, b in cross)
        leaf = statistics.mean(D(a, b) for a, b in ((fr, fv), (sr, sv))); lpred = dhat(q, L, 1)
        rows.append(dict(L=L, obs=obs, pred=pred, x=obs - pred, leaf=leaf - lpred, dist=statistics.mean(dd(a, b) for a, b in cross)))
    return rows

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1])
    words, info, order, pos = load(repo); langs = {k: info[k].get("L", "?") for k in words}; sh = sheets(words, info, pos, langs)
    keep = [k for k in order if len(words[k]) >= MINW and langs[k] in "AB"]; sizes = {k: len(words[k]) for k in keep}; need = sum(sizes.values())
    tm = [tuple(vx.glyphs(w)) for w in vx.timm()]; tm = (tm * (need // len(tm) + 1))[:need]
    wpos = {}
    for sid, L, fr, fv, sr, sv in sh:
        for j, k in enumerate((fr, fv, sr, sv)): wpos[k] = (pos[k][0], int(sid[1]), j)
    loose = sorted(keep, key=lambda k: wpos.get(k, (pos[k][0], 0, pos[k][1])))
    texts = {"Voynich": words, "Timm, loose sheets written straight through (control)": fill(loose, sizes, tm), "Timm, binding order (control)": fill(keep, sizes, tm)}
    sc = Scribe(repo); need = {L: sum(sizes[k] for k in keep if langs[k] == L) for L in "AB"}
    for seed in (21, 22, 23):
        st = {}
        for L, off in (("A", 0), ("B", 100)):
            x, acc = seed + off, []
            while len(acc) < need[L]:
                acc += [tuple(vx.glyphs(w)) for pg in sc.eva(x) for ln in pg for w in ln if w]; x += 1000
            st[L] = acc[:need[L]]
        for nm, od in (("loose sheets written straight through", loose), ("binding order", keep)):
            T = {}
            for L in "AB": T.update(fill([k for k in od if langs[k] == L], sizes, st[L]))
            texts[f"Scribe seed {seed}, {nm} (control)"] = T
        print(f"scribe seed {seed} ready", file=sys.stderr, flush=True)
    print(f"## T301: partner leaves with a size-free distance (d2 x 1000; {len(sh)} sheets)\n")
    print("| Text | Subset | Sheets | Cross-leaf d2 | Predicted from binding distance | Mean binding distance (pages) | Excess (95% CI) | Sheets below prediction | Same-leaf excess at distance 1 |\n|---|---|---:|---:|---:|---:|---|---:|---:|")
    res = {}
    for name, W in texts.items():
        dist = D2({L: [W[k] for k in keep if langs[k] == L] for L in "AB"}); rows = analyse(W, langs, pos, sh, dist)
        for sub in ("A+B", "A", "B"):
            rs = [r for r in rows if sub == "A+B" or r["L"] == sub]; m, lo, hi = boot([r["x"] for r in rs]); res[(name, sub)] = (m, lo, hi)
            print(f"| {name} | {sub} | {len(rs)} | {statistics.mean(r['obs'] for r in rs):.2f} | {statistics.mean(r['pred'] for r in rs):.2f} | {statistics.mean(r['dist'] for r in rs):.1f} | "
                  f"{m:+.2f} ({lo:+.2f} to {hi:+.2f}) | {sum(r['x'] < 0 for r in rs)}/{len(rs)} | {statistics.mean(r['leaf'] for r in rs):+.2f} |", flush=True)
    a, b = res[("Timm, loose sheets written straight through (control)", "A+B")], res[("Timm, binding order (control)", "A+B")]; v = res[("Voynich", "A+B")]
    sp = [res[(f"Scribe seed {x}, loose sheets written straight through (control)", "A+B")] for x in (21, 22, 23)]; sn = [res[(f"Scribe seed {x}, binding order (control)", "A+B")] for x in (21, 22, 23)]
    ok = a[2] < 0 and b[1] <= 0 <= b[2] and all(r[2] < 0 for r in sp) and all(r[1] <= 0 <= r[2] for r in sn)
    print(f"\n- Scribe loose-sheet upper CI: {', '.join(f'{r[2]:+.2f}' for r in sp)}; scribe binding-order CI: {', '.join(f'{r[1]:+.2f} to {r[2]:+.2f}' for r in sn)}")
    print(f"- Controls (loose-sheet Timm CI below 0: {a[2]:+.2f}; binding-order Timm includes 0: {b[1]:+.2f} to {b[2]:+.2f}): {'PASS' if ok else 'FAIL'}")
    print(f"- Voynich A+B excess {v[0]:+.2f} ({v[1]:+.2f} to {v[2]:+.2f}) -> " + (("T292 robust" if v[2] < 0 else "reversed" if v[1] > 0 else "T292 explained by page size") if ok else "no verdict") + " (robustness check, exploratory)")
