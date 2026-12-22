"""T857: independent recount of T843. Usage: t857_recount.py IVTFF_DIR OUT. Stdlib only."""
import math, random, re, sys
from collections import defaultdict

def spearman(x, y):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    a, b = rk(x), rk(y); n = len(a); ma, mb = sum(a) / n, sum(b) / n
    sa = sum((u - ma) ** 2 for u in a); sb = sum((u - mb) ** 2 for u in b)
    if sa == 0 or sb == 0: return 0.0
    return sum((u - ma) * (v - mb) for u, v in zip(a, b)) / math.sqrt(sa * sb)

def combine(strata):  # strata: list of (x, y)
    num = den = 0.0
    for x, y in strata:
        r = max(-0.999999, min(0.999999, spearman(x, y))); w = len(x) - 3
        num += w * math.atanh(r); den += w
    return math.tanh(num / den)

def glen(w): return len(re.sub(r"ch|sh", "X", w))

def parse_words(text, var):
    text = re.sub(r"<!.*?>", "", text); text = re.sub(r"<%>|<\$>", "", text)
    text = text.replace("<->", "" if "V4" in var else ".")
    text = text.replace("<~>", "." if "V8" in var else "")
    text = re.sub(r"<[^>]*>", "", text)
    for _ in range(3):
        text = re.sub(r"\[([^\[\]:]*(?:\{[^}]*\}[^\[\]:]*)*):[^\[\]]*\]", r"\1", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = text.replace(",", "" if "V3" in var else ".")
    out = []
    for t in text.split("."):
        t = t.strip()
        if not t: continue
        if "V2" in var: out += re.findall(r"[a-z]+", t)
        elif re.fullmatch(r"[a-z]+", t): out.append(t)
    return out

def paragraphs(path, var):
    paras = []; page = None; tags = {}; cur = None; seenP = False
    for raw in open(path, encoding="utf-8"):
        raw = raw.rstrip("\n")
        m = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if m:
            if "V7" in var and not re.fullmatch(r"f\d+[rv]\d?", m[1]): page = None; cur = None; continue
            page = m[1]; tags = dict(re.findall(r"\$(\w)=([^\s>]+)", m[2])); cur = None; seenP = False; continue
        m = re.match(r"<(f\w+)\.(\d+),([@*+=&])(\w)(\w)>\s*(.*)", raw)
        if not m or m[4] != "P" or page is None: continue
        mark = m[3]
        if mark in "@*" or not seenP or cur is None:
            cur = {"page": page, "I": tags.get("I"), "L": tags.get("L"), "lines": []}; paras.append(cur)
        seenP = True
        cur["lines"].append(parse_words(m[6], var))
    return paras

def stats(paras, var, minw=10, minstr=8):
    P = [p for p in paras if sum(len(l) for l in p["lines"]) >= minw]
    out = {"n10": len(P)}
    def build(items, filt=True):  # items: (key, x, y)
        g = defaultdict(list)
        for k, x, y in items: g[k].append((x, y))
        kept = {k: v for k, v in sorted(g.items(), key=lambda kv: str(kv[0])) if (len(v) >= minstr or not filt)}
        return kept
    def rho_of(kept): return combine([([a for a, _ in v], [b for _, b in v]) for v in kept.values()])
    def y_of(words): return sum(glen(w) for w in words) / len(words)
    items = []
    for p in P:
        ws = [w for l in p["lines"] for w in l]; nl = len(p["lines"])
        items.append(((p["I"], p["L"]), len(ws), y_of(ws), nl, ws))
    out["items"] = items
    k = build([(i[0], i[1], i[2]) for i in items]); out["strata"] = {str(a): len(b) for a, b in k.items()}
    out["n"] = sum(len(v) for v in k.values()); out["rho"] = rho_of(k)
    out["kept"] = k
    allk = build([(i[0], i[1], i[2]) for i in items], False); out["n_all"] = sum(len(v) for v in allk.values())
    for name, f in (("lines", lambda i: i[3]), ("wpl", lambda i: i[1] / i[3])):
        kk = build([(i[0], f(i), i[2]) for i in items]); out["rho_" + name] = rho_of(kk)
    # restricted
    R = []; R_full = []
    for p, i in zip(P, items):
        if len(p["lines"]) < 3: continue
        inner = [w for l in p["lines"][1:-1] for w in l]
        if "V6" in var:
            if inner: R.append((i[0], i[1], y_of(inner)))
        elif len(inner) >= 10: R.append((i[0], i[1], y_of(inner)))
    out["n_R_pre"] = len(R)
    kr = build(R, "V5" in var or True); out["n_R"] = sum(len(v) for v in kr.values()); out["rho_R"] = rho_of(kr)
    out["strata_R"] = {str(a): len(b) for a, b in kr.items()}
    kr2 = build(R, False); out["n_R_nofilt"] = sum(len(v) for v in kr2.values()); out["rho_R_nofilt"] = rho_of(kr2)
    return out

def perm_boot(kept, nperm=10000, nboot=2000, seed=857):
    rng = random.Random(seed)
    data = [([a for a, _ in v], [b for _, b in v]) for k, v in sorted(kept.items(), key=lambda kv: str(kv[0]))]
    obs = combine(data); neg = pos = 0
    for _ in range(nperm):
        d = []
        for x, y in data:
            xs = x[:]; rng.shuffle(xs); d.append((xs, y))
        r = combine(d); neg += r <= obs; pos += r >= obs
    bs = []
    for _ in range(nboot):
        d = []
        for x, y in data:
            idx = [rng.randrange(len(x)) for _ in x]; d.append(([x[i] for i in idx], [y[i] for i in idx]))
        bs.append(combine(d))
    bs.sort()
    return obs, (1 + neg) / (nperm + 1), (1 + pos) / (nperm + 1), bs[int(.025 * nboot)], bs[int(.975 * nboot)]

if __name__ == "__main__":
    d, out = sys.argv[1], sys.argv[2]
    VARS = ["V1", "V2", "V3", "V4", "V4V7", "V4V7V8"]
    res = {}
    for rd, f in (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt")):
        for v in VARS + ["V1V5", "V1V6"]:
            res[rd, v] = stats(paragraphs(f"{d}/{f}", v), v)
    with open(f"{out}/recount.csv", "w") as fh:
        fh.write("reading,variant,n10,n,strata,rho,rho_lines,rho_wpl,n_R,rho_R,n_R_pre,n_R_nofilt,rho_R_nofilt\n")
        for (rd, v), s in res.items():
            fh.write(f"{rd},{v},{s['n10']},{s['n']},{len(s['strata'])},{s['rho']:.4f},{s['rho_lines']:.4f},{s['rho_wpl']:.4f},"
                     f"{s['n_R']},{s['rho_R']:.4f},{s['n_R_pre']},{s['n_R_nofilt']},{s['rho_R_nofilt']:.4f}\n")
    for (rd, v), s in res.items():
        if v == "V4V7":
            print(rd, "strata", s["strata"], "n_all", s["n_all"], "strata_R", s["strata_R"])
    with open(f"{out}/inference.csv", "w") as fh:
        fh.write("reading,rho,p_neg,p_pos,ci_lo,ci_hi\n")
        for rd in ("ZL3b", "IT2a"):
            o = perm_boot(res[rd, "V4V7"]["kept"]); fh.write(f"{rd},{o[0]:.4f},{o[1]:.4f},{o[2]:.4f},{o[3]:.4f},{o[4]:.4f}\n")
