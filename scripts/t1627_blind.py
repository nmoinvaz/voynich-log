"""T1627 blind recount of T069. Usage, from the repository root: t1627_blind.py"""
import csv, math, random, re, statistics
from collections import Counter

RATES = ["0.004", "0.02", "0.05", "0.10"]
SHUFFLES = 5
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")


def voynich():
    """pages per language: {lang: [[line words, ...] per page]}"""
    pages = {}
    lang = {}
    for raw in open("dl/ivtff/ZL3b-n.txt", encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(2))
            lang[head.group(1)] = m.group(1) if m else None
            continue
        loc = re.match(r"<(f\w+)\.\w+,[@+*=&~/!](\w)\w*>\s+(.*)", raw)
        if not loc or loc.group(2) != "P":
            continue
        page, text = loc.group(1), loc.group(3)
        text = text.replace("<->", ".")
        text = re.sub(r"<[^>]*>|\{[^}]*\}", "", text)
        text = re.sub(r"\[([^:\]]*)[^\]]*\]", r"\1", text)
        words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
        if words:
            pages.setdefault(page, []).append(words)
    return {l: [v for p, v in pages.items() if lang.get(p) == l] for l in "AB"}


def naibbe(rate):
    words = open(f"results/naibbe/sr_{rate}.txt", encoding="utf-8").read().split()
    lines = [words[i:i + 8] for i in range(0, len(words), 8)]
    pages, page, n = [], [], 0
    for i in range(0, len(words), 300):
        chunk = words[i:i + 300]
        pages.append([chunk[j:j + 8] for j in range(0, len(chunk), 8)])
    return len(words), pages


def shuffled(pages, rng):
    out = []
    for page in pages:
        flat = [w for line in page for w in line]
        rng.shuffle(flat)
        it = iter(flat)
        out.append([[next(it) for _ in line] for line in page])
    return out


def edge_mi(pages):
    pairs = Counter((GLYPH.findall(a)[-1], GLYPH.findall(b)[0])
                    for p in pages for l in p for a, b in zip(l, l[1:]))
    n = sum(pairs.values())
    left, right = Counter(), Counter()
    for (a, b), c in pairs.items():
        left[a] += c
        right[b] += c
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in sorted(pairs.items()))


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return num / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))


def order_ranks(v):
    r = [0] * len(v)
    for rank, i in enumerate(sorted(range(len(v)), key=v.__getitem__)):
        r[i] = rank
    return r


def stream_rho(pages):
    across, within = Counter(), Counter()
    for page in pages:
        for line in page:
            g = [GLYPH.findall(w) for w in line]
            for u in g:
                within.update(zip(u, u[1:]))
            across.update((a[-1], b[0]) for a, b in zip(g, g[1:]))
    def margins(c):
        l, r = Counter(), Counter()
        for (a, b), k in c.items():
            l[a] += k
            r[b] += k
        return l, r, sum(c.values())
    al, ar, an = margins(across)
    wl, wr, wn = margins(within)
    x, y = [], []
    for a in sorted(al):
        for b in sorted(ar):
            e = al[a] * ar[b] / an
            if e >= 20:
                ew = wl[a] * wr[b] / wn
                x.append(across[a, b] / e)
                y.append(within[a, b] / ew if ew else 0.0)
    return pearson(order_ranks(x), order_ranks(y)), len(x)


def one_edit(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(p != q for p, q in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i:] == b[i + 1:]


CACHE = {}


def near_share(pages):
    hit = n = 0
    for page in pages:
        flat = [w for line in page for w in line]
        for i, w in enumerate(flat):
            n += 1
            for v in flat[max(0, i - 10):i]:
                k = (v, w)
                if k not in CACHE:
                    CACHE[k] = one_edit(v, w)
                if CACHE[k]:
                    hit += 1
                    break
    return hit / n


def lag_ratio(pages, k):
    obs = exp = 0.0
    for page in pages:
        c = Counter(w for l in page for w in l)
        n = sum(c.values())
        if n < 2:
            continue
        p = sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
        for line in page:
            for a, b in zip(line, line[k:]):
                obs += a == b
                exp += p
    return obs / exp


def excess(fn, pages):
    rng = random.Random(1627)
    null = [fn(shuffled(pages, rng)) for _ in range(SHUFFLES)]
    return fn(pages) - sum(null) / SHUFFLES, statistics.stdev(null) / math.sqrt(SHUFFLES)


def traits(pages):
    e, ese = excess(edge_mi, pages)
    r, rse = excess(near_share, pages)
    rho, cells = stream_rho(pages)
    return {"edge": (e, ese), "rho": (rho, None), "reuse": (100 * r, 100 * rse),
            "lag1": (lag_ratio(pages, 1), None), "lag2": (lag_ratio(pages, 2), None), "cells": (cells, None)}


def main():
    rows = []

    def add(name, logged, mine, se, digits, deciding=True):
        half = 0.5 * 10 ** -digits
        if se is None:
            tol, ok = "exact", f"{mine:.{digits}f}" == f"{logged:.{digits}f}"
        else:
            t = 4 * math.sqrt(2) * se + half
            tol, ok = f"{t:.4f}", abs(mine - logged) <= t + 1e-12
        rows.append([name, f"{logged:.{digits}f}", f"{mine:.5f}", tol,
                     ("yes" if ok else "no") if deciding else ("yes (reported)" if ok else "no (reported)")])

    res = {}
    for i, rate in enumerate(RATES):
        n, pages = naibbe(rate)
        t = res[rate] = traits(pages)
        add(f"groups {rate}", 33288, n, None, 0)
        add(f"edge MI excess {rate}", [.007, .009, .009, .006][i], *t["edge"], 3)
        add(f"stream rho {rate}", [-.09, -.20, -.06, -.08][i], *t["rho"], 2)
        add(f"reuse excess pct {rate}", [-.5, -.4, -.5, -.8][i], *t["reuse"], 1)
    l1 = [res[r]["lag1"][0] for r in RATES]
    add("lag1 minimum", .43, min(l1), None, 2)
    add("lag1 maximum", .51, max(l1), None, 2)
    add("lag2 0.004", .75, res["0.004"]["lag2"][0], None, 2)
    add("lag2 0.10", 1.07, res["0.10"]["lag2"][0], None, 2)
    voy = voynich()
    for lang, edge, rho, reuse, l1v in (("A", .118, .46, 4.0, 1.25), ("B", .226, .62, 2.8, 1.24)):
        t = traits(voy[lang])
        add(f"Voynich {lang} edge MI excess", edge, *t["edge"], 3)
        add(f"Voynich {lang} stream rho", rho, *t["rho"], 2)
        add(f"Voynich {lang} reuse excess pct", reuse, *t["reuse"], 1)
        add(f"Voynich {lang} lag1", l1v, *t["lag1"], 2)
    for rate in RATES:
        for k in ("lag1", "lag2", "cells"):
            rows.append([f"{k} {rate}", "", f"{res[rate][k][0]:.5f}", "", "reported"])
    for rate in RATES:
        e, r = res[rate]["edge"][0], res[rate]["reuse"][0]
        rows.append([f"gate edge < 0.089 {rate}", "yes", "yes" if e < .089 else "no", "", "yes" if e < .089 else "no"])
        rows.append([f"gate reuse < 2.0 {rate}", "yes", "yes" if r < 2 else "no", "", "yes" if r < 2 else "no"])
        ok = res[rate]["rho"][0] <= 0
        rows.append([f"rho <= 0 {rate}", "yes", "yes" if ok else "no", "", "yes" if ok else "no"])
    with open("results/t1627/blind.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["value", "logged", "yours", "tolerance", "pass"])
        w.writerows(rows)


main()
