"""T1368: independent recount of T185 (herbal drift at quire boundaries). Standard library only.

Usage: t1368_recount.py DL OUT [--set key=value ...]
DL is the ivtff folder. Toggles: sel=all|minw:N|file, brace=keep|delete|drop, log=2|e,
weight=dist|pair, shifts=0|1, draws=N, seed=S, quire=file.
"""
import math, os, random, re, sys, json


def lower_priority():
    if os.name == "nt":
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)


HDR = re.compile(r"^<(f\d+[rv]\d?)>\s*<!(.*)>")
LOC = re.compile(r"^<(f\d+[rv]\d?)\.(\d+)[^>]*>\s*(.*)$")

DEFAULT = {"sel": "all", "brace": "keep", "log": "2", "weight": "dist", "shifts": "0",
           "draws": "20000", "seed": "t1368:null", "dmax": "6", "lang": "A", "ill": "H", "loci": "any",
           "az": "0", "tags": "space", "order": "file"}


def loci_ok(l, o):
    return o["loci"] == "any" or re.match(r"^<f\d+[rv]\d?\.\d+,[@+*=~&]?P\w?>", l) is not None


def read_pages(path, o):
    pg, order = {}, []
    with open(path, encoding="utf-8") as f:
        for lineno, l in enumerate(f, 1):
            m = HDR.match(l)
            if m:
                d = dict(re.findall(r"\$(\w)=(\w+)", m.group(2)))
                pg[m.group(1)] = {"hdr": d, "lines": [], "line": lineno}
                order.append(m.group(1))
                continue
            m = LOC.match(l)
            if m and loci_ok(l, o) and m.group(1) in pg:
                pg[m.group(1)]["lines"].append((lineno, m.group(3)))
    return pg, order


def words(t, o):
    t = re.sub(r"<![^>]*>", "", t)
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    if o["brace"] == "delete":
        t = re.sub(r"\{[^}]*\}", "", t)
    elif o["brace"] == "keep":
        t = re.sub(r"[{}]", "", t)
    elif o["brace"] == "drop":
        t = re.sub(r"\{[^}]*\}", ".", t)
    t = t.replace("<->", ".")
    t = re.sub(r"<[^>]*>", "." if o["tags"] == "space" else "", t)
    ws = [w for w in re.split(r"[.,\s]+", t) if w]
    if o["az"] == "1":
        ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    return ws


def js(p, q, base):
    s = 0.0
    for w in set(p) | set(q):
        a, b = p.get(w, 0.0), q.get(w, 0.0)
        m = (a + b) / 2
        if a:
            s += a / 2 * math.log(a / m)
        if b:
            s += b / 2 * math.log(b / m)
    return s / math.log(2) if base == "2" else s


def stat(lab, pairs, o):
    dmax = int(o["dmax"])
    dif = {d: [0.0, 0, 0.0, 0] for d in range(1, dmax + 1)}
    for i, j, d, v in pairs:
        e = dif[d]
        if lab[i] == lab[j]:
            e[0] += v; e[1] += 1
        else:
            e[2] += v; e[3] += 1
    if o["weight"] == "min":
        r = [(e[2] / e[3] - e[0] / e[1], min(e[1], e[3])) for e in dif.values() if e[1] and e[3]]
        return sum(a * w for a, w in r) / sum(w for _, w in r)
    if o["weight"] == "dist":
        r = [e[2] / e[3] - e[0] / e[1] for e in dif.values() if e[1] and e[3]]
        return sum(r) / len(r)
    tot = [0.0, 0, 0.0, 0]
    for e in dif.values():
        for k in range(4):
            tot[k] += e[k]
    return tot[2] / tot[3] - tot[0] / tot[1]


def run(dl, o, sel_pages=None):
    pg, order = read_pages(os.path.join(dl, "ZL3b-n.txt"), o)
    pages = [p for p in order if pg[p]["hdr"].get("I") == o["ill"] and pg[p]["hdr"].get("L") == o["lang"]]
    cnt = {}
    for p in pages:
        c = {}
        for _, t in pg[p]["lines"]:
            for w in words(t, o):
                c[w] = c.get(w, 0) + 1
        cnt[p] = c
    if sel_pages is not None:
        pages = [p for p in pages if p in sel_pages]
    elif o["sel"].startswith("minw:"):
        n = int(o["sel"][5:])
        pages = [p for p in pages if sum(cnt[p].values()) >= n]
    if o["order"] == "num":
        pages.sort(key=lambda p: (int(re.match(r"f(\d+)", p)[1]), p))
    lab = [pg[p]["hdr"].get("Q") for p in pages]
    dist = []
    for p in pages:
        t = sum(cnt[p].values())
        dist.append({w: v / t for w, v in cnt[p].items()})
    n = len(pages)
    pairs = []
    for i in range(n):
        for d in range(1, int(o["dmax"]) + 1):
            if i + d < n:
                pairs.append((i, i + d, d, js(dist[i], dist[i + d], o["log"])))
    obs = stat(lab, pairs, o)
    lo = int(o["shifts"])
    ex = [stat([lab[(i + k) % n] for i in range(n)], pairs, o) for k in range(lo, n)]
    rng = random.Random(int(o["seed"]) if o["seed"].isdigit() else o["seed"])
    nd = int(o["draws"])
    ks = [rng.randrange(lo, n) for _ in range(nd)]
    cache = {k: ex[k - lo] for k in range(lo, n)}
    dr = [cache[k] for k in ks]
    mean = sum(dr) / nd
    sd = math.sqrt(sum((x - mean) ** 2 for x in dr) / (nd - 1))
    hits = sum(x >= obs - 1e-12 for x in dr)
    exm = sum(ex) / len(ex)
    exh = sum(x >= obs - 1e-12 for x in ex)
    return {"pages": n, "quires": len(set(lab)), "obs": obs, "null_mean": mean, "null_sd": sd,
            "hits": hits, "draws": nd, "p_plus1": (hits + 1) / (nd + 1), "p_plain": hits / nd,
            "exact_mean": exm, "exact_hits": exh, "exact_shifts": len(ex), "exact_p": exh / len(ex),
            "pairs": len(pairs), "_pairs": pairs, "page_list": pages, "labels": lab}


def stat_from(r, lab, o):
    return stat(lab, r["_pairs"], o)


def parse_set(argv):
    o = dict(DEFAULT)
    i = 0
    while i < len(argv):
        if argv[i] == "--set":
            k, v = argv[i + 1].split("=", 1)
            o[k] = v
            i += 2
        else:
            i += 1
    return o


def main():
    lower_priority()
    dl, out = sys.argv[1], sys.argv[2]
    o = parse_set(sys.argv[3:])
    r = run(dl, o)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "recount.json"), "w", newline="\n") as f:
        r.pop("_pairs")
        json.dump({"opts": o, **r}, f, indent=1, sort_keys=True)
        f.write("\n")
    for k in ("pages", "quires", "pairs", "obs", "null_mean", "null_sd", "p_plus1", "exact_mean", "exact_p", "exact_shifts"):
        print(k, r[k] if not isinstance(r[k], float) else "%.6f" % r[k])


if __name__ == "__main__":
    main()
