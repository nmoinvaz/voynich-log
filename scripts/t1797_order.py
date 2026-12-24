"""T1797: do neighboring recipe pages share paragraph openings? Plan: results/t1797/plan.md
Usage: t1797_order.py gate|run REPO OUTDIR   (REPO holds voynich_20261028)
"""
import csv, itertools, random, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t889_order as T  # noqa: E402
import alpha_page_forecast as F  # noqa: E402

PLAN = Path(__file__).resolve().parent.parent / "results/t1797"
DRAWS = 100_000
ARMS = (("sorted", range(100, 105)), ("page habit .5", range(100, 105)), ("generator", range(20, 25)))
KNOWN = {"ZL3b": (292, 292, 42, 21), "IT2a": (298, 291, 41, 21)}


def gen(label): return np.random.default_rng(random.Random(f"1797:{label}").getrandbits(128))


def write(out, name, header, rows):
    with open(out / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(header); w.writerows(rows)


def page_orders(n, g):
    """The observed order, then the shuffles, drawn as between() draws them."""
    return [np.arange(n)] + [g.permutation(n) for _ in range(DRAWS)]


def p_value(x, tol=0.0): return (int((x[1:] >= x[0] - tol).sum()) + 1) / len(x)


def score(h, hb, l, lb, orders):
    """between() of the forecast at DRAWS shuffles; also returns the three null arrays."""
    a, b = F.neighbor_gap(h, hb, orders), F.neighbor_gap(l, lb, orders)
    d = a - b
    r = dict(gap=float(a[0]), gapL=float(b[0]), D=float(d[0]), pB=p_value(a), pBD=p_value(d, 1e-12),
             pB_tol=p_value(a, 1e-12))
    return r, a, b, d


def gate(repo, out):
    recipes, seen = T.recipes, []

    def layout(repo, reading):
        return [dict(page=p["page"], lines=[None] * len(p["lines"])) for p in recipes(repo, reading)]

    def between(h, hb, l, lb, g):
        r = score(h, hb, l, lb, page_orders(len(hb), g))[0]
        seen.append(r)
        return r

    T.recipes, F.between = layout, between
    rows, supported = [], {}
    for name, seeds in ARMS:
        random.seed("1797")
        F.SEEDS, sys.argv = seeds, [sys.argv[0], str(repo), name]
        seen.clear()
        F.main(repo)
        assert len(seen) == len(seeds)
        for seed, r in zip(seeds, seen):
            rows.append((name, seed, f"{r['gap']:.6f}", f"{r['gapL']:.6f}", f"{r['D']:.6f}",
                         f"{r['pB']:.6f}", f"{r['pBD']:.6f}", F.readB(r)))
        supported[name] = sum(F.readB(r) == "supported" for r in seen)
    write(out, "gate.csv", ("arm", "seed", "gap", "placebo_gap", "D", "p", "p_D", "reading"), rows)
    negative = supported["page habit .5"] + supported["generator"]
    write(out, "gate_summary.csv", ("check", "value", "of", "bar", "pass"), [
        ("sorted_list_supported", supported["sorted"], 5, "=5", supported["sorted"] == 5),
        ("page_habit_and_generator_supported", negative, 10, "=0", negative == 0)])


def by_page(P):
    """Page names, head keys, opener keys, common codes and page blocks."""
    names, h, l, hb, lb = [], [], [], [], []
    for page, group in itertools.groupby(P, key=lambda p: p["page"]):
        ps = list(group)
        a, b = len(h), len(l)
        h += [T.key(p["lines"][0][0]) for p in ps]
        l += [T.key(p["lines"][1][0]) for p in ps if len(p["lines"]) > 1]
        names.append(page); hb.append((a, len(h))); lb.append((b, len(l)))
    both = T.codes(h + l)
    return names, h, l, both[:len(h)], both[len(h):], hb, lb


def matrix(c, bl):
    K = int(c.max()) + 1
    V = np.stack([np.bincount(c[a:b], minlength=K) / (b - a) for a, b in bl])
    M = V @ V.T
    np.fill_diagonal(M, np.nan)
    return M, np.nanmean(M)


def distance_gaps(c, bl, orders, d):
    M, allm = matrix(c, bl)
    return M[orders[:, :-d], orders[:, d:]].mean(1) - allm


def run(repo, out):
    checks = list(csv.DictReader(open(PLAN / "gate_summary.csv")))
    if not (len(checks) == 2 and all(c["pass"] == "True" for c in checks)):
        write(out, "verdict.csv", ("verdict",), [("control-failed",)]); return
    res, within, dist, pairs, null, herbal = {}, [], [], [], [], []
    for reading, known in KNOWN.items():
        names, hk, lk, h, l, hb, lb = by_page(T.recipes(repo, reading))
        P = T.recipes(repo, reading)
        second = [T.key(p["lines"][1][0]) if len(p["lines"]) > 1 else None for p in P]
        counts = (len(hk), len(lk), T.matches(T.codes(hk)), T.matches(T.codes([x for x in second if x is not None])))
        assert counts == known, (reading, counts, known)
        assert len(names) == 25 and all(b > a for a, b in lb)

        orders = page_orders(len(hb), gen(f"between:{reading}"))
        r, a, b, d = score(h, hb, l, lb, orders)
        res[reading] = dict(r, verdict=F.readB(r), heads=len(hk), openers=len(lk), pages=len(names),
                            gap_null_mean=float(a[1:].mean()), placebo_null_mean=float(b[1:].mean()))
        for series, x in (("heads", a), ("placebo", b)):
            bins, n = np.unique(np.floor(x[1:] / .001).astype(int), return_counts=True)
            null += [(reading, series, f"{i / 1000:.3f}", int(k)) for i, k in zip(bins, n)]

        stacked = np.stack(orders)
        for k in (1, 2, 3, 4):
            x, y = distance_gaps(h, hb, stacked, k), distance_gaps(l, lb, stacked, k)
            if k == 1: assert np.allclose(x, a) and np.allclose(y, b)
            dist.append((reading, k, f"{x[0]:.6f}", f"{p_value(x, 1e-12):.6f}", f"{y[0]:.6f}",
                         f"{p_value(y, 1e-12):.6f}", f"{x[0] - y[0]:.6f}", f"{p_value(x - y, 1e-12):.6f}"))

        M = matrix(h, hb)[0]
        for i in range(len(names) - 1):
            (a0, a1), (b0, b1) = hb[i], hb[i + 1]
            shared = sorted(set(hk[a0:a1]) & set(hk[b0:b1]))
            pairs.append((reading, names[i], names[i + 1], a1 - a0, b1 - b0, f"{M[i, i + 1]:.6f}",
                          len(shared), " ".join(shared)))

        F.DRAWS = DRAWS
        w = F.test(h, hb, l, lb, gen(f"within:{reading}"))
        within.append((reading, w["S"], w["ES"], w["L"], w["EL"], f"{w['p']:.6f}", f"{w['pD']:.6f}"))

        A = [p for p in T.load(repo, reading) if p["meta"].get("I") == "H" and p["meta"].get("L") == "A"
             and p["lines"]]
        first = {}
        for p in A: first.setdefault(p["page"], p)
        for form, Q in (("all_paragraphs", A), ("first_paragraph", list(first.values()))):
            has = {p["page"] for p in Q if len(p["lines"]) > 1}
            names2, hk2, lk2, h2, l2, hb2, lb2 = by_page([p for p in Q if p["page"] in has])
            q = score(h2, hb2, l2, lb2, page_orders(len(hb2), gen(f"herbalA-{form}:{reading}")))[0]
            herbal.append((reading, form, len(names2), len(hk2), len(lk2), f"{q['gap']:.6f}",
                           f"{q['gapL']:.6f}", f"{q['D']:.6f}", f"{q['pB']:.6f}", f"{q['pBD']:.6f}"))

    f = lambda x: f"{x:.6f}"
    write(out, "result.csv", ("reading", "pages", "heads", "openers", "gap", "placebo_gap", "D", "p", "p_D",
                              "p_with_tie_tolerance", "gap_null_mean", "placebo_null_mean", "reads"),
          [(k, r["pages"], r["heads"], r["openers"], f(r["gap"]), f(r["gapL"]), f(r["D"]), f(r["pB"]), f(r["pBD"]),
            f(r["pB_tol"]), f(r["gap_null_mean"]), f(r["placebo_null_mean"]), r["verdict"])
           for k, r in res.items()])
    reads = {r["verdict"] for r in res.values()}
    verdict = reads.pop() if len(reads) == 1 else "undecided"
    write(out, "verdict.csv", ("verdict",), [(verdict,)])
    write(out, "within.csv", ("reading", "S", "expected", "L", "expected_L", "p", "p_D"), within)
    write(out, "distance.csv", ("reading", "distance", "gap", "p", "placebo_gap", "placebo_p", "D", "p_D"), dist)
    write(out, "pairs.csv", ("reading", "page", "next_page", "heads", "next_heads", "match_chance",
                             "shared_keys", "keys"), pairs)
    write(out, "herbal_a.csv", ("reading", "heads_used", "pages", "heads", "openers", "gap", "placebo_gap", "D",
                                "p", "p_D"), herbal)
    write(out, "null.csv", ("reading", "series", "bin_low", "shuffles"), null)


if __name__ == "__main__":
    out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    {"gate": gate, "run": run}[sys.argv[1]](Path(sys.argv[2]).expanduser(), out)
