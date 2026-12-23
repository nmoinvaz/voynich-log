"""Blind first pass of the T686 recount: seed 19 of the generator and the three Voynich readings."""
import collections, hashlib, json, math, random, re, sys
from pathlib import Path

GEN = Path.home() / "Source/voynich-research/voynich_phase6/data/timm_generated_text.txt"
IVT = Path.home() / "Source/voynich-log/dl/ivtff"
V101 = {"1": "ch", "2": "sh", "4": "q", "8": "d", "9": "y", "o": "o", "a": "a", "s": "s", "h": "k",
        "k": "t", "g": "p", "f": "f", "H": "k", "K": "t", "G": "p", "F": "f", "e": "l", "y": "r"}


def eva_open(w):
    if w[:3] in ("cth", "ckh", "cph", "cfh"):
        return w[1]
    if w[:2] in ("ch", "sh"):
        return w[:2]
    return w[:1]


def timm():
    lines = [l.split() for l in GEN.read_text().split("\n") if l.strip() and not l.startswith("#")]
    pages = [lines[i:i + 29] for i in range(0, len(lines), 29)]
    ops = [[eva_open(l[0]) for l in p] for p in pages]
    words = [w for l in lines for w in l]
    stats = {"lines": len(lines), "words": len(words), "types": len(set(words)),
             "word_len": round(sum(map(len, words)) / len(words), 3),
             "line_len": round(sum(len(" ".join(l)) for l in lines) / len(lines), 2)}
    return ops, [(None, p) for p in ops], stats


def voynich(name):
    paras, pages, lang, new = [], {}, {}, True
    for row in (IVT / f"{name}.txt").read_text(encoding="latin-1").split("\n"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", row)
        if head:
            m = re.search(r"\$L=(\w)", head[2])
            lang[head[1]] = m[1] if m else None
            new = True
            continue
        m = re.match(r"<(f\w+)\.\w+,.(\w)\w?[^>]*>\s+(.*)", row)
        if not m or m[2] != "P":
            continue
        page, text = m[1], m[3]
        start, end = "<%>" in text, "<$>" in text
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text).replace("{", "").replace("}", "")
        text = text.replace("'", "").strip(" .,")
        if name.startswith("GC"):
            o = V101.get(text[:1], text[:1] or "?")
        else:
            o = eva_open(text.lower()) or "?"
        if new or start or not paras or paras[-1][0] != page:
            paras.append((page, []))
        paras[-1][1].append(o)
        pages.setdefault(page, []).append(o)
        new = end
    return paras, pages, lang


def classes(units):
    c = collections.Counter(o for u in units for o in u)
    return [k for k, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))
            if k not in ("?", "other")][:11]


def code(units, names):
    return [[o if o in names else "other" for o in u] for u in units]


def strata(units):
    """Per unit: (count of pairs, Counter of above openings, Counter of below openings)."""
    return [(len(u) - 1, collections.Counter(u[:-1]), collections.Counter(u[1:])) for u in units if len(u) > 1]


def exact(st, a, b):
    """Upper and lower tail of the a>b count when below openings are shuffled within each unit."""
    dist, base, exp, obs_dist = [1.0], 0, 0.0, None
    for n, above, below in st:
        K, m = above[a], below[b]
        if not K or not m:
            continue
        exp += K * m / n
        lo, hi = max(0, K + m - n), min(K, m)
        base += lo
        if lo == hi:
            continue
        tot = math.comb(n, m)
        pm = [math.comb(K, x) * math.comb(n - K, m - x) / tot for x in range(lo, hi + 1)]
        new = [0.0] * (len(dist) + len(pm) - 1)
        for i, v in enumerate(dist):
            for j, w in enumerate(pm):
                new[i + j] += v * w
        dist = new
    return exp, base, dist


def tails(base, dist, obs):
    k = obs - base
    up = sum(dist[max(k, 0):])
    low = sum(dist[:k + 1]) if k >= 0 else 0.0
    return min(up, 1.0), min(low, 1.0)


def bh(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, m, best = [0.0] * len(ps), len(ps), 1.0
    for r in range(m, 0, -1):
        i = order[r - 1]
        best = min(best, ps[i] * m / r)
        out[i] = best
    return out


def observed(units):
    return collections.Counter(p for u in units for p in zip(u, u[1:]))


def score(units, names):
    st, obs = strata(units), observed(units)
    syms = names + ["other"]
    rows, nulls = [], {}
    for a in syms:
        for b in syms:
            exp, base, dist = exact(st, a, b)
            if exp < 5:
                continue
            up, low = tails(base, dist, obs[a, b])
            nulls[a, b] = (exp, base, dist)
            rows.append({"a": a, "b": b, "O": obs[a, b], "E": exp, "p": min(1.0, 2 * min(up, low))})
    for r, q in zip(rows, bh([r["p"] for r in rows])):
        r["q"] = q
    return rows, nulls


def shuffled(units, rng):
    out = []
    for u in units:
        tail = u[1:]
        rng.shuffle(tail)
        out.append(u[:1] + tail)
    return out


def gate(units, rows, nulls, copies=20, seed=1275):
    """Found count per pair: the pair raised to 1.7 E in a shuffled copy (below openings only)."""
    rng = random.Random(seed)
    found = {(r["a"], r["b"]): 0 for r in rows}
    clean = 0
    for _ in range(copies):
        u = shuffled(units, rng)
        obs = observed(u)
        ps = {}
        for k, (exp, base, dist) in nulls.items():
            up, low = tails(base, dist, obs[k])
            ps[k] = min(1.0, 2 * min(up, low))
        clean += min(bh(list(ps.values()))) > .05
        for k, (exp, base, dist) in nulls.items():
            a, b = k
            need = round(1.7 * exp) - obs[k]
            count = obs[k]
            if need > 0:
                spots = [(i, j) for i, p in enumerate(u) for j in range(1, len(p)) if p[j - 1] == a and p[j] != b]
                rng.shuffle(spots)
                v = [list(p) for p in u]
                for i, j in spots:
                    if not need:
                        break
                    if v[i][j] == b:
                        continue
                    give = [g for g in range(1, len(v[i])) if v[i][g] == b and v[i][g - 1] != a]
                    if give:
                        g = rng.choice(give)
                        v[i][j], v[i][g] = v[i][g], v[i][j]
                        need -= 1
                        count += 1
            up, low = tails(base, dist, count)
            p = min(1.0, 2 * min(up, low))
            trial = dict(ps)
            trial[k] = p
            q = dict(zip(trial, bh(list(trial.values()))))[k]
            found[k] += q <= .05 and count > exp
    return found, clean


def same_opening(groups):
    """groups: lists of openings per page. O/E under a shuffle of lines, and of below openings."""
    obs = lines = slots = n = 0
    for u in groups:
        if len(u) < 2:
            continue
        c = collections.Counter(u)
        obs += sum(x == y for x, y in zip(u, u[1:]))
        n += len(u) - 1
        lines += sum(v * (v - 1) for v in c.values()) / len(u)
        above, below = collections.Counter(u[:-1]), collections.Counter(u[1:])
        slots += sum(above[k] * below[k] for k in above) / (len(u) - 1)
    return {"pairs": n, "lines_shuffled": obs / lines, "below_shuffled": obs / slots}


def mi(pairs_by_page):
    c = collections.Counter(p for u in pairs_by_page for p in zip(u, u[1:]))
    n = sum(c.values())
    left, right = collections.Counter(), collections.Counter()
    for (a, b), v in c.items():
        left[a] += v
        right[b] += v
    return sum(v / n * math.log2(v * n / (left[a] * right[b])) for (a, b), v in c.items())


def mi_z(groups, seed=586, draws=2000):
    rng = random.Random(seed)
    groups = [list(u) for u in groups if len(u) > 1]
    real = mi(groups)
    null = []
    for _ in range(draws):
        for u in groups:
            rng.shuffle(u)
        null.append(mi(groups))
    m = sum(null) / draws
    sd = math.sqrt(sum((x - m) ** 2 for x in null) / (draws - 1))
    return {"mi": real, "z": (real - m) / sd}


def pair_summary(units, names, with_gate):
    rows, nulls = score(units, names)
    excess = [f"{r['a']}>{r['b']}" for r in rows if r["q"] <= .05 and r["O"] > r["E"]]
    out = {"classes": names, "eligible": len(rows), "excess": len(excess), "excess_pairs": excess}
    if with_gate:
        found, clean = gate(units, rows, nulls)
        out["powered"] = sum(v >= 16 for v in found.values())
        out["clean"] = clean
    return out


def main():
    out = {"gen_sha256": hashlib.sha256(GEN.read_bytes()).hexdigest()}
    ops, _, stats = timm()
    names = classes(ops)
    coded = code(ops, names)
    out["seed19"] = {"stats": stats, "units": len(coded), "lines": sum(map(len, coded)),
                     **pair_summary(coded, names, True),
                     "same": same_opening(coded), "miz": mi_z(coded)}
    for name in ("ZL3b-n", "GC2a-n", "IT2a-n"):
        paras, pages, lang = voynich(name)
        units = [u for _, u in paras]
        names = classes(units)
        res = {"units": len(units), "lines": sum(map(len, units)),
               **pair_summary(code(units, names), names, name == "ZL3b-n")}
        if name == "ZL3b-n":
            for L in "AB":
                g = code([u for p, u in pages.items() if lang.get(p) == L], names)
                res["same_" + L] = same_opening(g)
                res["miz_" + L] = mi_z(g)
        out[name] = res
    json.dump(out, sys.stdout, indent=1, sort_keys=True)
    print()


main()
