"""T1750: the recount under the reviewed code's conventions, and the comparison with T340. Standard library only."""
import collections, csv, html, json, math, random, re
from pathlib import Path
import t1750_recount as R

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t1750"
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

def voynich():
    lang, paras, page = {}, {"A": [], "B": []}, {"A": None, "B": None}
    for raw in (R.DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        start = "<%>" in t or m[3] == "@"
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words = [tuple(TOK.findall(x)) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        lg = lang.get(m[1])
        if not words or lg not in paras:
            continue
        if start or page[lg] != m[1]:
            paras[lg].append([]); page[lg] = m[1]
        paras[lg][-1].append(words)
    return paras

def pliny():
    s = next((R.DL / "pliny").glob("*.xml")).read_text(encoding="utf-8")
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', s)
    out = []
    for n, body in zip(parts[1::2], parts[2::2]):
        if 20 <= int(n) < 28:
            t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body, flags=re.S)
            t = html.unescape(re.sub(r"<[^>]+>", " ", t)).lower().replace("j", "i").replace("v", "u")
            out += re.findall(r"[a-z]+", t)
    return out

def merge_one(w, a, b):
    out, i = [], 0
    while i < len(w):
        if i + 1 < len(w) and w[i] == a and w[i + 1] == b:
            out.append(a + b); i += 2
        else:
            out.append(w[i]); i += 1
    return tuple(out)

def groups(layout):
    words = [w for p in layout for l in p for w in l]
    vocab = collections.Counter(tuple((g,) for g in w) for w in words)
    done = []
    for _ in range(100):
        pairs = collections.Counter()
        for w, c in vocab.items():
            for a, b in zip(w, w[1:]):
                pairs[a, b] += c
        a, b = max(pairs.items(), key=lambda kv: (kv[1], kv[0]))[0]
        done.append((a, b))
        new = collections.Counter()
        for w, c in vocab.items():
            new[merge_one(w, a, b)] += c
        vocab = new
    count = collections.Counter()
    for w in words:
        s = tuple((g,) for g in w)
        for a, b in done:
            s = merge_one(s, a, b)
        count.update(s)
    return [g for g, _ in count.most_common()]

def cipher(units, words, seed):
    rng, order = random.Random(seed), list(units)
    for i in range(0, len(order), 3):
        band = order[i:i + 3]; rng.shuffle(band); order[i:i + 3] = band
    letters = [c for c, _ in collections.Counter(c for w in words for c in w).most_common()]
    key = {c: order[i] for i, c in enumerate(letters)}
    return [tuple(g for c in w for g in key[c]) for w in words]

def screen(paras):
    left, right, bridge = ([collections.Counter(), collections.Counter()] for _ in range(3))
    for i, p in enumerate(paras):
        f = i % 2
        for line in p:
            for k in range(len(line) - 1):
                x, y = line[k][-1], line[k + 1][0]
                if k + 1 <= len(line) - 2:
                    left[f][y, x] += 1
                if k >= 1:
                    right[f][x, y] += 1
                bridge[f][x, y] += 1

    def table(c):
        cond, marg = collections.Counter(), collections.Counter()
        for (g, v), k in c.items():
            cond[g] += k; marg[v] += k
        n, V = sum(marg.values()), len(marg)
        def prob(g, v):
            pm = (marg[v] + .5) / (n + .5 * V)
            return ((c[g, v] + .5) / (cond[g] + .5 * V) if cond[g] else pm), pm
        return prob

    tabs = [[table(t[f]) for t in (left, right, bridge)] for f in (0, 1)]
    stat = {}
    for i, p in enumerate(paras):
        pl, pr, pb = tabs[1 - i % 2]
        for line in p:
            for k in range(1, len(line) - 1):
                w, x, y = line[k], line[k - 1][-1], line[k + 1][0]
                (a, am), (b, bm), (c, cm) = pl(w[0], x), pr(w[-1], y), pb(x, y)
                s = stat.setdefault(w, [0, 0.0, 0.0, 0.0])
                s[0] += 1; s[1] += math.log(am / a); s[2] += math.log(c / cm); s[3] += math.log(bm / b)
    testable = {t: s for t, s in stat.items() if s[0] >= 10}
    flags = [t for t, s in testable.items() if s[1] + s[2] + s[3] >= 10 and min(s[1:]) > 0]
    return len(testable), sorted(flags), stat

def plant(paras, seed, rate=.05):
    count = collections.Counter(w for p in paras for l in p for w in l)
    pool = sorted(w for w, k in count.items() if 5 <= k <= 15 and 4 <= len(w) <= 6)
    nulls = random.Random(4242).sample(pool, 4)
    r = random.Random(seed)
    N = sum(count.values())
    gaps = [(i, j, k) for i, p in enumerate(paras) for j, l in enumerate(p) for k in range(1, len(l))]
    out = [[list(l) for l in p] for p in paras]
    for i, j, k in sorted(r.sample(gaps, min(round(rate * N / (1 - rate)), len(gaps))), reverse=True):
        out[i][j].insert(k, r.choice(nulls))
    return out, nulls

def stored_t331(lg):
    d = json.loads((ROOT / f"results/nulls/t331_{lg}_s9.json").read_text())
    return [[[tuple(w) for w in l] for l in p["lines"]] for p in d["base"]]

def recount():
    V, latin, res = voynich(), pliny(), {}
    for lg, off in (("A", 80000), ("B", 100000)):
        paras = V[lg]
        res[lg, "paras"] = len(paras)
        res[lg, "lines"] = sum(map(len, paras))
        res[lg, "tokens"] = sum(len(l) for p in paras for l in p)
        units = groups(paras)
        for seed in (1, 2):
            coded = cipher(units, latin, seed)
            n, flags, _ = screen(R.pour(paras, coded, off))
            res[lg, "types", seed], res[lg, "flags", seed], res[lg, "names", seed] = n, len(flags), R.show(flags)
        for name, o in zip(("fresh", "n1b"), (20000, 0) if lg == "A" else (40000, 60000)):
            n, flags, _ = screen([[[tuple(w) for w in l] for l in p] for p in R.pour(paras, latin, o)])
            res[lg, "plaintypes", name] = n
            res[lg, "plain", name], res[lg, "plainnames", name] = len(flags), R.show(flags)
        n, flags, _ = screen(paras)
        res[lg, "voynichtypes"], res[lg, "voynich"] = n, len(flags)
        hit = other = 0
        for seed in (21, 22, 23):
            text, nulls = plant(paras, seed)
            flags = screen(text)[1]
            hit += sum(t in nulls for t in flags); other += sum(t not in nulls for t in flags)
        res[lg, "positives"], res[lg, "planted_other"] = hit, other
        n, flags, _ = screen(stored_t331(lg))
        res[lg, "t331types"], res[lg, "t331"] = n, len(flags)
    return res

def tol(h, o, n):
    if 0 < h < n and 0 < o < n:
        var = h / n * (1 - h / n) / n + o / n * (1 - o / n) / n
    else:
        p = (h + o + 1) / (2 * n + 2); var = 2 * p * (1 - p) / n
    return n * 4 * math.sqrt(var) + .5

def checks(res):
    rows = []
    def add(name, target, got, tolerance, ok):
        rows.append([name, target, got, tolerance, "yes", "pass" if ok else "FAIL"])
    def draw(name, target, got, n):
        t = tol(target, got, n)
        add(name, target, got, f"{t:.2f}", abs(got - target) <= t)
    for lg, seed, types, flags, names in (("A", 1, 108, 0, "-"), ("A", 2, 108, 0, "-"), ("B", 1, 258, 0, "-"), ("B", 2, 259, 1, "olo")):
        k = f"{lg} verbose seed {seed}"
        add(k + " types", types, res[lg, "types", seed], "exact", types == res[lg, "types", seed])
        draw(k + " flags", flags, res[lg, "flags", seed], res[lg, "types", seed])
        add(k + " flagged types", names, res[lg, "names", seed], "exact", names == res[lg, "names", seed])
    for lg, name, target in (("A", "fresh", 1), ("B", "fresh", 2), ("A", "n1b", 1), ("B", "n1b", 1)):
        got = res[lg, "plain", name]
        draw(f"{lg} plain Latin {name} flags (n1c.md)", target, got, res[lg, "plaintypes", name])
    plain = [res[lg, "plain", n] for lg in "AB" for n in ("fresh", "n1b")]
    add("plain Latin raised 1-3 (F369)", "1-3", f"{min(plain)}-{max(plain)}", "within range", 1 <= min(plain) and max(plain) <= 3)
    for lg, target in (("A", 10), ("B", 12)):
        draw(f"{lg} planted types flagged of 12", target, res[lg, "positives"], 12)
        draw(f"{lg} T331 s9 flags (stored text)", 0, res[lg, "t331"], res[lg, "t331types"])
        draw(f"{lg} Voynich flags", 0, res[lg, "voynich"], res[lg, "voynichtypes"])
        gate = all(res[lg, "flags", s] <= 1 for s in (1, 2))
        add(f"{lg} verbose negative gate", "pass", "pass" if gate else "fail", "exact", gate)
    ok_b = all(res["B", "flags", s] <= 1 for s in (1, 2)) and res["B", "positives"] >= 11 and res["B", "t331"] <= 1 and res["B", "voynich"] <= 1
    add("B call: no post-hoc null word types above the limit", "yes", "yes" if ok_b else "no", "exact", ok_b)
    add("A call: control-failed (power)", "yes", "yes" if res["A", "positives"] < 11 else "no", "exact", res["A", "positives"] < 11)
    return rows

def blind_rows():
    seen, out = {}, []
    for line in (OUT / "blind.txt").read_text().splitlines():
        f = line.split()
        if len(f) > 3 and f[1] == "verbose":
            seen[f[0], int(f[2])] = (int(f[3]), int(f[4]))
    for (lg, seed), (n, k) in seen.items():
        target = 1 if (lg, seed) == ("B", 2) else 0
        t = tol(target, k, n)
        out.append([f"blind {lg} verbose seed {seed} flags", target, k, f"{t:.2f}", "no", "pass" if abs(k - target) <= t else "FAIL"])
    return out

def main():
    res = recount()
    for k, v in res.items():
        print(*k, v)
    with open(OUT / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("name target recount tolerance deciding pass".split())
        rows = checks(res)
        w.writerows(rows + blind_rows())
    print("deciding failures", sum(r[5] == "FAIL" for r in rows), "of", len(rows))

if __name__ == "__main__":
    main()
