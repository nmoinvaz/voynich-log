"""First pass of the T590 recount, from the plans only."""
import json, math, random, re, statistics as st, sys, os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZL = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
N = int(sys.argv[2]) if len(sys.argv) > 2 else 2000


def glyphs(w):
    return tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|.", w))


def load():
    pages = []
    for raw in open(ZL, encoding="latin-1"):
        raw = raw.rstrip("\n")
        if raw.startswith("#"):
            continue
        m = re.match(r"<(f[^.>]+)>\s+<!(.*)>", raw)
        if m:
            v = dict(re.findall(r"\$(\w)=(\w)", m[2]))
            pages.append({"page": m[1], "q": v.get("Q"), "lang": v.get("L"), "lines": []})
            continue
        m = re.match(r"<(f[^.>]+)\.[^,>]+,(.)(\w)\w*>\s+(.*)", raw)
        if not m or m[3] != "P":
            continue
        t = re.sub(r"<!.*?>", "", m[4])
        t = t.replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = t.replace("{", "").replace("}", "")
        ws = [glyphs(w) for w in re.split(r"[.,]", t.strip()) if re.fullmatch(r"[a-z]+", w)]
        if ws:
            pages[-1]["lines"].append(ws)
    return [p for p in pages if p["lines"] and re.match(r"f\d", p["page"])]


def split_pages(pages, sec):
    halves, seen = {1: [], 2: []}, {}
    for i, p in enumerate(q for q in pages if q["lang"] == sec):
        leaves = seen.setdefault(p["q"], [])
        leaf = int(re.match(r"f(\d+)", p["page"])[1])
        if leaf not in leaves:
            leaves.append(leaf)
        h = 1 + leaves.index(leaf) % 2
        halves[h].append((i, leaf, p))
    return halves


def mi(pairs):
    n = len(pairs)
    a, b, j = Counter(x for x, _ in pairs), Counter(y for _, y in pairs), Counter(pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in j.items())


def null(pairs, rng):
    x = [p[0] for p in pairs]
    y = [p[1] for p in pairs]
    out = []
    for _ in range(N):
        rng.shuffle(y)
        out.append(mi(list(zip(x, y))))
    return out


def coupling(lines):
    across = [(a[-1], b[0]) for ln in lines for a, b in zip(ln, ln[1:])]
    within = [(a, b) for ln in lines for w in ln for a, b in zip(w, w[1:])]
    rng = random.Random(1296)
    oa, ow = mi(across), mi(within)
    na, nw = null(across, rng), null(within, rng)
    e, w = oa - st.fmean(na), ow - st.fmean(nw)
    ratios = [(oa - a) / (ow - b) for a, b in zip(na, nw)]
    return {"edge": e, "edge_sd": st.stdev(na), "R": e / w, "R_sd": st.stdev(ratios)}


def measures(lines, draws=True):
    words = [w for ln in lines for w in ln]
    c = Counter(words)
    hapax = [w for w, n in c.items() if n == 1]
    common = {w for w, n in c.items() if n >= 5}
    split = sum(any(w[:k] in common and w[k:] in common for k in range(1, len(w))) for w in hapax)
    final, total = Counter(), Counter()
    for w in words:
        total.update(w)
        final[w[-1]] += 1
    mf = [final[w[-1]] / total[w[-1]] for w in words if len(w) > 1]
    ln = [len(w) for w in words]
    out = {"words": len(words), "types": len(c), "singletons": len(hapax) / len(c),
           "split": split / len(hapax), "MF": st.fmean(mf), "CV": st.pstdev(ln) / st.fmean(ln)}
    if draws:
        out.update(coupling(lines))
    return out


def text(sec, seed):
    base = os.path.join(ROOT, "results/t590", f"{sec}_seed{seed}")
    flat = [[tuple(w) for w in json.loads(l)] for l in open(base + ".lines.jsonl")]
    layout = json.load(open(base + ".layout.json"))
    pages, k = [], 0
    for page in layout:
        cur = []
        for para in page:
            for n in para:
                assert len(flat[k]) == n, (sec, seed, k)
                cur.append(flat[k])
                k += 1
        pages.append(cur)
    assert k == len(flat)
    return pages


def band(x, t, floor):
    return abs(x - t) <= max(.25 * abs(t), floor)


def main():
    pages = load()
    res = {"split": {}, "voynich": {}, "texts": {}, "verdict": {}}
    for sec in "AB":
        halves = split_pages(pages, sec)
        allp = [p for p in pages if p["lang"] == sec]
        table = {}
        for h, lst in halves.items():
            for _, leaf, p in lst:
                q = table.setdefault(ord(p["q"]) - 64, {1: [[], 0], 2: [[], 0]})
                if leaf not in q[h][0]:
                    q[h][0].append(leaf)
                q[h][1] += sum(map(len, p["lines"]))
        res["split"][sec] = {"quires": {k: table[k] for k in sorted(table)},
                             "pages": {h: [p["page"] for _, _, p in halves[h]] for h in halves}}
        idx = {h: [i for i, _, _ in halves[h]] for h in halves}
        parts = {"h1": idx[1], "h2": idx[2], "all": list(range(len(allp)))}
        v = {k: measures([l for i in ix for l in allp[i]["lines"]]) for k, ix in parts.items()}
        res["voynich"][sec] = v
        for seed in range(950, 955):
            t = text(sec, seed)
            assert len(t) == len(allp), (sec, len(t), len(allp))
            res["texts"][f"{sec}{seed}"] = {
                k: measures([l for i in ix for l in t[i]], draws=k != "all") for k, ix in parts.items()}
        target = v["h2"]
        rows = [res["texts"][f"{sec}{s}"]["h2"] for s in range(950, 955)]
        res["verdict"][sec] = {
            "edge_in_band": sum(band(r["edge"], target["edge"], .02) for r in rows),
            "R_in_band": sum(band(r["R"], target["R"], .02) for r in rows),
            **{f"median_{k}": st.median(r[k] for r in rows) for k in ("edge", "R", "types", "singletons", "split")},
            "edge_range": [min(r["edge"] for r in rows), max(r["edge"] for r in rows)],
        }
    json.dump(res, open(sys.argv[1], "w"), indent=1)
    print()


if __name__ == "__main__":
    main()
