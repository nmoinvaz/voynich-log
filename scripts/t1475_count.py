"""T1475: count T412c from its stated rule. Usage: t1475_count.py IVTFF_DIR"""
import json, random, re, statistics, sys

FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
UNIT = re.compile(r"c[tkpf]h|[tkpf]")
NPERM, NDRAW, NCTL = 500, 50, 100

def load(path, loader, tilde=".", apostrophe=""):
    lang, lines = {}, []
    for raw in open(path, encoding="utf-8", errors="replace"):
        raw = raw.rstrip("\n")
        m = re.match(r"<(f\w+)>\s*(.*)", raw)
        if m:
            tag = re.search(r"\$L=(\w)", m.group(2))
            lang[m.group(1)] = tag.group(1) if tag else None
            continue
        m = re.match(r"<(f\w+)\.\w+,.(\w\w)[^>]*>\s*(.*)", raw)
        if not m or m.group(2)[0] != "P":
            continue
        page, text = m.group(1), m.group(3)
        text = re.sub(r"<![^>]*>", "", text)
        text = text.replace("<->", ".").replace("<~>", tilde)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if loader == "drop" else re.sub(r"[{}]", "", text)
        text = text.replace("'", apostrophe).replace(" ", "")
        lines.append((page, [w for w in re.split(r"[.,]", text) if w]))
    return lang, lines

def words_of(lang, lines, layout):
    """Return per line a list of (page, is_bench, identity, masked)."""
    out = []
    for page, words in lines:
        if lang.get(page) not in layout:
            continue
        row = []
        for w in words:
            found = list(UNIT.finditer(w))
            if len(found) != 1:
                continue
            u = found[0]
            if u.group() not in ("t", "k", "cth", "ckh"):
                continue
            ident = 1 if "t" in u.group() else 0
            row.append((page, len(u.group()) == 3, ident, w[:u.start()] + "*" + w[u.end():]))
        out.append(row)
    return out

def build(rows):
    ids, pages, bench, pairs = [], [], [], {"PP": [], "BP": [], "BB": []}
    for row in rows:
        start = len(ids)
        for page, b, ident, _ in row:
            pages.append(page); bench.append(b); ids.append(ident)
        for i in range(len(row)):
            for j in range(i + 1, len(row)):
                if row[i][3] == row[j][3]:
                    continue
                n = row[i][1] + row[j][1]
                pairs[("PP", "BP", "BB")[n]].append((start + i, start + j))
    return ids, pages, bench, pairs

def grouped(pages, bench, keep):
    g = {}
    for i in keep:
        g.setdefault((pages[i], bench[i]), []).append(i)
    return list(g.values())

def stats(ids, pairs, groups, kinds, nperm, rng):
    lists = {k: ([a for a, _ in pairs[k]], [b for _, b in pairs[k]]) for k in kinds}
    def agree(v, k):
        a, b = lists[k]
        get = v.__getitem__
        return sum(map(int.__eq__, map(get, a), map(get, b)))
    obs = {k: agree(ids, k) for k in kinds}
    null = {k: [] for k in kinds}
    v = ids[:]
    groups = [g for g in groups if len(g) > 1]
    for _ in range(nperm):
        for g in groups:
            vals = [ids[i] for i in g]
            rng.shuffle(vals)
            for i, x in zip(g, vals):
                v[i] = x
        for k in kinds:
            null[k].append(agree(v, k))
    out = {}
    for k in kinds:
        e, sd = statistics.fmean(null[k]), statistics.pstdev(null[k])
        d = obs[k] / e - 1
        out[k] = {"pairs": len(pairs[k]), "O": obs[k], "E": e, "SD": sd, "D": d,
                  "z": (obs[k] - e) / sd if sd else 0.0}
    return out

def relabel(rows, rng):
    by_page = {}
    for r, row in enumerate(rows):
        for i, w in enumerate(row):
            by_page.setdefault(w[0], ([], []))[w[1]].append((r, i))
    drop, mark = set(), set()
    for page, (plain, bench) in by_page.items():
        drop.update(bench)
        mark.update(rng.sample(plain, min(len(bench), len(plain))))
    return [[(w[0], (r, i) in mark, w[2], w[3]) for i, w in enumerate(row) if (r, i) not in drop]
            for r, row in enumerate(rows)]

def controls(rows, seed):
    rng = random.Random(seed)
    pz, ratio, sz = [], [], []
    for _ in range(NDRAW):
        ids, pages, bench, pairs = build(relabel(rows, rng))
        s = stats(ids, pairs, grouped(pages, bench, range(len(ids))), ("PP", "BP"), NCTL, rng)
        pz.append(s["BP"]["z"]); ratio.append(s["BP"]["D"] / s["PP"]["D"])
    ids, pages, bench, pairs = build(rows)
    groups = grouped(pages, bench, range(len(ids)))
    benches = grouped(pages, bench, [i for i in range(len(ids)) if bench[i]])
    for _ in range(NDRAW):
        shuffled = ids[:]
        for g in benches:
            vals = [ids[i] for i in g]
            rng.shuffle(vals)
            for i, x in zip(g, vals):
                shuffled[i] = x
        sz.append(stats(shuffled, pairs, groups, ("BP",), NCTL, rng)["BP"]["z"])
    return {"pseudo_z": pz, "pseudo_ratio": ratio, "shuffled_z": sz}

def main():
    out = {}
    for loader in ("keep", "drop"):
        for name, fname in FILES.items():
            lang, lines = load(f"{sys.argv[1]}/{fname}", loader)
            for layout in ("AB", "A", "B"):
                rows = words_of(lang, lines, set(layout))
                ids, pages, bench, pairs = build(rows)
                rng = random.Random(f"1475 {name} {layout}")
                res = stats(ids, pairs, grouped(pages, bench, range(len(ids))),
                            ("PP", "BP", "BB"), NPERM, rng)
                out[f"{loader} {name} {layout}"] = res
                if layout == "AB":
                    out[f"{loader} {name} controls"] = controls(rows, f"1475 ctl {name}")
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
