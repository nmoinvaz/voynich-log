"""T1627 final checks of T069 under the reviewed code's conventions, in separate code.
Usage, from the repository root: t1627_check.py"""
import csv, math, random, re, statistics
from collections import Counter

from t1627_blind import RATES, GLYPH, edge_mi, order_ranks, pearson, one_edit

OWN_SEEDS = range(1000, 1005)
CODE_SEEDS = range(5)


def voynich(keep_braces):
    lang, lines = {}, []
    for raw in open("dl/ivtff/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", t).replace(",", ".")
        words = [w for w in t.split(".") if re.fullmatch("[a-z]+", w)]
        if words:
            lines.append((m[1], lang.get(m[1]), words))
    return lines


def chunks(flat):
    return [flat[i:i + 300] for i in range(0, len(flat), 300)]


def shuffled(pages, seed):
    rng = random.Random(seed)
    return [rng.sample(p, len(p)) for p in pages]


def excess(fn, pages, seeds):
    null = [fn(shuffled(pages, s)) for s in seeds]
    return fn(pages) - sum(null) / len(null), statistics.stdev(null) / math.sqrt(len(null))


def edge(pages, seeds):
    return excess(lambda ps: edge_mi([[p] for p in ps]), pages, seeds)


def share(pages):
    hit = n = 0
    for p in pages:
        for i, w in enumerate(p):
            n += 1
            hit += any(one_edit(v, w) for v in p[max(0, i - 10):i])
    return hit / n


def reuse(pages, seeds):
    e, se = excess(share, pages, seeds)
    return 100 * e, 100 * se


def rho(lines):
    across, within = Counter(), Counter()
    for line in lines:
        g = [GLYPH.findall(w) for w in line]
        across.update((a[-1], b[0]) for a, b in zip(g, g[1:]))
        for u in g:
            within.update(zip(u, u[1:]))
    al, ar, wl, wr = Counter(), Counter(), Counter(), Counter()
    for (a, b), c in across.items():
        al[a] += c
        ar[b] += c
    for (a, b), c in within.items():
        wl[a] += c
        wr[b] += c
    an, wn = sum(across.values()), sum(within.values())
    x, y = [], []
    for (a, b), c in across.items():  # first-appearance order decides rank ties
        e = al[a] * ar[b] / an
        if e >= 20 and wl[a] and wr[b]:
            x.append(c / e)
            y.append(within[a, b] / (wl[a] * wr[b] / wn))
    return pearson(order_ranks(x), order_ranks(y))


def lag(words, k):
    obs = exp = 0.0
    for i in range(0, len(words) - 299, 300):
        s = words[i:i + 300]
        c = Counter(s)
        p = sum(v * (v - 1) for v in c.values()) / (300 * 299)
        obs += sum(a == b for a, b in zip(s, s[k:]))
        exp += p * (300 - k)
    return obs / exp


def traits(lines, seeds):
    pages = chunks([w for l in lines for w in l])
    return {"edge": edge(pages, seeds), "rho": (rho(lines), None), "reuse": reuse(pages, seeds)}


def main():
    rows = []

    def add(name, logged, digits, code, own=None, deciding=True, loader="", committed=None):
        value, se = code
        half = 0.5 * 10 ** -digits
        shown = lambda v: f"{v:.{digits}f}".replace("-0.00", "0.00") if v is not None else ""
        ok = shown(value) == shown(logged)
        tol, own_value = "exact", ""
        if own:
            t = 4 * math.sqrt(own[1] ** 2 + se ** 2) + half
            tol, own_value = f"{t:.4f}", f"{own[0]:.5f}"
            ok = abs(value - logged) <= t and abs(own[0] - logged) <= t
        rows.append([name, f"{logged:.{digits}f}", f"{value:.5f}", own_value, tol,
                     "yes" if ok else "no", "deciding" if deciding else "reported", loader,
                     "" if committed is None else f"{committed:.5f}"])

    lag1, lag2, gates = [], [], []
    for i, rate in enumerate(RATES):
        lines = [l.split() for l in open(f"results/naibbe/sr_{rate}.txt", encoding="utf-8") if l.split()]
        words = [w for l in lines for w in l]
        units = ["".join(GLYPH.findall(w)) for w in words]
        code, own = traits(lines, CODE_SEEDS), traits(lines, OWN_SEEDS)
        n = len(words)
        add(f"groups {rate}", 33288, 0, (n, None))
        add(f"edge MI excess {rate}", [.007, .009, .009, .006][i], 3, code["edge"], own["edge"])
        add(f"stream rho {rate}", [-.09, -.20, -.06, -.08][i], 2, code["rho"])
        add(f"reuse excess pct {rate}", [-.5, -.4, -.5, -.8][i], 1, code["reuse"], own["reuse"])
        lag1.append(lag(units, 1))
        lag2.append(lag(units, 2))
        rows.append([f"lag1 {rate}", "", f"{lag1[-1]:.5f}", "", "", "", "reported", "", ""])
        rows.append([f"lag2 {rate}", "", f"{lag2[-1]:.5f}", "", "", "", "reported", "", ""])
        rows.append([f"lag1 first 20000 words {rate}", "", f"{lag(units[:20000], 1):.5f}", "", "", "", "reported", "", ""])
        rows.append([f"lag2 first 20000 words {rate}", "", f"{lag(units[:20000], 2):.5f}", "", "", "", "reported", "", ""])
        gates += [code["edge"][0] < .089, code["reuse"][0] < 2.0, code["rho"][0] <= 0]
    add("lag1 minimum", .43, 2, (min(lag1), None))
    add("lag1 maximum", .51, 2, (max(lag1), None))
    add("lag2 0.004", .75, 2, (lag2[0], None))
    add("lag2 0.10", 1.07, 2, (lag2[3], None))

    old, new = voynich(False), voynich(True)
    for L, e, r, ru, rp, l1 in (("A", .118, .46, 4.0, 2.4, 1.25), ("B", .226, .62, 2.8, 2.8, 1.24)):
        lo = [ws for _, g, ws in old if g == L]
        ln = [ws for _, g, ws in new if g == L]
        code, own, com = traits(lo, CODE_SEEDS), traits(lo, OWN_SEEDS), traits(ln, CODE_SEEDS)
        for key, name, logged, digits in (("edge", "edge MI excess", e, 3), ("rho", "stream rho", r, 2),
                                          ("reuse", "reuse excess pct", ru, 1)):
            add(f"Voynich {L} {name}", logged, digits, code[key], own[key] if key != "rho" else None,
                loader="braces deleted", committed=com[key][0])
        real = {}
        for tag, src in (("old", old), ("new", new)):
            pages = {}
            for page, g, ws in src:
                if g == L:
                    pages.setdefault(page, []).extend(ws)
            real[tag] = list(pages.values())
        add(f"Voynich {L} reuse excess pct, manuscript pages (F064)", rp, 1, reuse(real["old"], CODE_SEEDS),
            reuse(real["old"], OWN_SEEDS), loader="braces deleted", committed=reuse(real["new"], CODE_SEEDS)[0])
        add(f"Voynich {L} edge MI excess, manuscript pages (T045)", e, 3, edge(real["old"], CODE_SEEDS),
            edge(real["old"], OWN_SEEDS), deciding=False, loader="braces deleted",
            committed=edge(real["new"], CODE_SEEDS)[0])
        units = ["".join(GLYPH.findall(w)) for ws in lo for w in ws]
        add(f"Voynich {L} lag1", l1, 2, (lag(units[:20000], 1), None), loader="braces deleted")
    rows.append(["gates: edge < 0.089, reuse < 2.0 pct, rho <= 0 at all rates", "12 of 12",
                 f"{sum(gates)} of {len(gates)}", "", "", "yes" if all(gates) else "no", "deciding", "", ""])
    with open("results/t1627/checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["value", "logged", "code_convention", "own_seeds", "tolerance", "pass", "role", "loader",
                    "committed_loader"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
