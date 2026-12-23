"""Blind recount of per-page repeat excess by section and hand. Usage: IVTFF_DIR OUT.json"""
import json, math, os, random, re, sys

SEC = {"H": "Herbal", "A": "Astronomical", "Z": "Zodiac", "B": "Biological", "C": "Cosmological",
       "P": "Pharmaceutical", "S": "Recipes", "T": "Text only"}
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")


def load(path, keep_braces):
    pages = {}
    cur = None
    for line in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if head:
            v = dict(re.findall(r"\$(\w)=(\w)", head.group(2)))
            cur = head.group(1)
            pages[cur] = {"sec": SEC.get(v.get("I")), "hand": v.get("H"), "words": []}
            continue
        m = re.match(r"<(f\w+)\.\w+,.(\w)\w*>\s+(.*)", line)
        if not m or m.group(2) != "P":
            continue
        t = re.sub(r"<->|<~>", ".", m.group(3).strip())
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", t)
        t = t.replace("'", "")
        pages[m.group(1)]["words"] += [w for w in re.split(r"[.,\s]+", t) if re.fullmatch("[a-z]+", w)]
    return {k: p for k, p in pages.items() if p["words"]}


CACHE = {}


def one_off(a, b):
    key = (a, b)
    r = CACHE.get(key)
    if r is None:
        x, y = GLYPH.findall(a), GLYPH.findall(b)
        if len(x) > len(y):
            x, y = y, x
        if len(x) == len(y):
            r = sum(i != j for i, j in zip(x, y)) == 1
        elif len(y) - len(x) == 1:
            i = 0
            while i < len(x) and x[i] == y[i]:
                i += 1
            r = x[i:] == y[i + 1:]
        else:
            r = False
        CACHE[key] = r
    return r


def share(ws):
    hits = 0
    for i in range(1, len(ws)):
        w = ws[i]
        if ws[i - 1] == w or any(one_off(w, v) for v in ws[max(0, i - 3):i]):
            hits += 1
    return hits / len(ws)


def stat(labels, vals, grand):
    s, n = {}, {}
    for g, v in zip(labels, vals):
        s[g] = s.get(g, 0.0) + v
        n[g] = n.get(g, 0) + 1
    return sum(n[g] * (s[g] / n[g] - grand) ** 2 for g in s) / len(vals)


def test(rows, field, rng, draws=1000):
    count = {}
    for r in rows:
        count[r[field]] = count.get(r[field], 0) + 1
    rows = [r for r in rows if r[field] is not None and count[r[field]] >= 5]
    labels = [r[field] for r in rows]
    vals = [r["x"] for r in rows]
    grand = sum(vals) / len(vals)
    obs = stat(labels, vals, grand)
    hits = 0
    perm = labels[:]
    for _ in range(draws):
        rng.shuffle(perm)
        hits += stat(perm, vals, grand) >= obs - 1e-15
    groups = {}
    for g in sorted(set(labels)):
        v = [x for l, x in zip(labels, vals) if l == g]
        groups[g] = {"pages": len(v), "ratio": math.exp(sum(v) / len(v))}
    return {"groups": groups, "p": (hits + 1) / (draws + 1)}


def run(pages, observed, seed, shuffles=20):
    rng = random.Random(seed)
    rows = []
    for name, p in pages.items():
        ws = p["words"][:]
        exp = 0.0
        for _ in range(shuffles):
            rng.shuffle(ws)
            exp += share(ws)
        exp /= shuffles
        if observed[name] > 0 and exp > 0:
            rows.append({"sec": p["sec"], "hand": p["hand"], "x": math.log(observed[name] / exp)})
    return {"used": len(rows), "section": test(rows, "sec", rng), "hand": test(rows, "hand", rng)}


def flat(res):
    out = {}
    for f in ("section", "hand"):
        out[f + " p"] = res[f]["p"]
        for g, d in res[f]["groups"].items():
            out[f"{f} {g} ratio"] = d["ratio"]
            out[f"{f} {g} pages"] = d["pages"]
    r = [d["ratio"] for d in res["hand"]["groups"].values()]
    out["hand lowest ratio"], out["hand highest ratio"] = min(r), max(r)
    return out


def main(ivtff, out, reps=200):
    result = {}
    for name, keep in (("braces kept", True), ("braces deleted", False)):
        pages = load(os.path.join(ivtff, "ZL3b-n.txt"), keep)
        observed = {k: share(p["words"]) for k, p in pages.items()}
        main_run = run(pages, observed, 1432)
        spread = [flat(run(pages, observed, 20000 + i)) for i in range(reps)]
        sd = {}
        for k in flat(main_run):
            v = [s[k] for s in spread if k in s]
            mean = sum(v) / len(v)
            sd[k] = {"mean": mean, "sd": math.sqrt(sum((a - mean) ** 2 for a in v) / (len(v) - 1))}
        result[name] = {"pages": len(pages), "words": sum(len(p["words"]) for p in pages.values()),
                        "used": main_run["used"], "values": flat(main_run), "spread": sd}
    with open(out, "w") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
