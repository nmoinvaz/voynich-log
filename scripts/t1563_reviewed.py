"""T1563: recount of T291 under the reviewed code's conventions. Usage: t1563_reviewed.py OUT.json"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1563_recount as B  # noqa: E402
from t1563_recount import F2, REPO, SETTINGS, vx  # noqa: E402
import fabriquer as F1  # noqa: E402

TOP = (("glyph", 14), ("first", 8), ("last", 6), ("start", 8), ("end", 8), ("word", 10))


def features(words):
    c = {"glyph": collections.Counter(x for w in words for x in w),
         "first": collections.Counter(w[0] for w in words), "last": collections.Counter(w[-1] for w in words),
         "start": collections.Counter(w[:2] for w in words if len(w) >= 2),
         "end": collections.Counter(w[-2:] for w in words if len(w) >= 2), "word": collections.Counter(words)}
    value = {"glyph": lambda w, x: w.count(x) / len(w), "first": lambda w, x: float(w[0] == x),
             "last": lambda w, x: float(w[-1] == x), "start": lambda w, x: float(w[:2] == x),
             "end": lambda w, x: float(w[-2:] == x), "word": lambda w, x: float(w == x)}
    out = [lambda w, f=value[k], x=x: f(w, x) for k, n in TOP for x, _ in c[k].most_common(n)]
    out.append(lambda w: float(len(w)))
    return out


def contrasts(pages):
    """pages: list of (group, rank, glyph words). Returns (group, difference, slope) per group of 4 or more."""
    words = [w for _, _, p in pages for w in p]; types = set(words); score = [[] for _ in pages]
    for f in features(words):
        vec = {w: f(w) for w in types}
        xs = [vec[w] for w in words]; m = sum(xs) / len(xs); v = statistics.pvariance(xs)
        if v <= 1e-12:
            continue
        for s, (_, _, p) in zip(score, pages):
            s.append((sum(vec[w] for w in p) / len(p) - m) ** 2 / (v / len(p)))
    groups = {}
    for (g, rank, _), s in zip(pages, score):
        groups.setdefault(g, []).append((rank, statistics.mean(s)))
    out = []
    for g, xs in groups.items():
        if len(xs) >= 4:
            ys = [o for _, o in sorted(xs)]
            out.append((g, statistics.mean(ys[2:]) - statistics.mean(ys[:2]), B.slope(ys)))
    return out


def stats(rows):
    d = [x[1] for x in rows]; n = len(d)
    rnd = random.Random(3)
    ms = sorted(statistics.mean(rnd.choices(d, k=n)) for _ in range(2000))
    step = math.sqrt(0.025 * 0.975 / 2000)
    se = [(ms[round((p + step) * 2000)] - ms[round((p - step) * 2000)]) / 2 for p in (0.025, 0.975)]
    return {"groups": n, "diff": statistics.mean(d), "lo": ms[50], "hi": ms[1949], "se_lo": se[0], "se_hi": se[1],
            "later": sum(x > 0 for x in d), "slope": statistics.mean(x[2] for x in rows)}


def voynich(head):
    res = {}
    for lang in "AB":
        pages = [((head[p]["Q"], lang), ord(head[p]["P"]), [tuple(vx.glyphs(w)) for w in ws])
                 for p, l, ws in B.voynich_pages(head) if l == lang and len(ws) >= 30]
        res[lang] = contrasts(pages)
    return res


def scribe(layout, reserve, R, seed, resets, v=0.8, look=60):
    r = random.Random(seed); words = [w for w, _ in reserve]; weights = [n for _, n in reserve]; pages = []; prev = []
    for i, lines in enumerate(layout):
        if i in resets:
            prev = []
        page = []; ecrits = []; fil = None
        for n in lines:
            line = []
            while len(line) < n:
                j = len(line); u = r.random(); src = None; variant = False
                if fil is not None and fil + 1 < len(ecrits) - 1 and r.random() < R["suite"]:
                    fil += 1; src = ecrits[fil]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif line and u < R["haut"] + R["gauche"]:
                    src = line[-r.choice((1, 1, 2, 3)) if len(line) >= 3 else -1]; variant = True
                elif ecrits and u < R["haut"] + R["gauche"] + R["page"]:
                    fil = max(0, len(ecrits) - 1 - int(r.expovariate(1 / look))); src = ecrits[fil]
                if src is None:
                    src = r.choice(prev) if prev and r.random() < v else r.choices(words, weights)[0]
                w = src
                if variant or r.random() > R["tel_quel"]:
                    w = F1.retoucher(w, r)
                    if r.random() < R["deux_retouches"]:
                        w = F1.retoucher(w, r)
                if line and r.random() < R["accord"]:
                    p = line[-1]
                    if p.endswith("y") and w.startswith("o"):
                        w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"):
                        w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2:
                        w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a):
                            w = w[:len(w) - len(a)] + b
                            break
                if j < n - 1 and len(w) >= 4 and r.random() < R["coupure"]:
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            line.append(w[:k]); ecrits.append(w[:k]); w = g
                            break
                line.append(w); ecrits.append(w)
            page.append(line)
        pages.append(page); prev = ecrits
    return pages


def control(head, reset, merge, fros=False):
    """merge False is the reviewed code: each panel a page, ranked in layout order, unheaded fRos quire '?'."""
    ids = B.layout_ids(); layout, reserve, _ = F2.section("B", SETTINGS["reserve"])
    raw = [p for p in F2.B.lire_ivtff(str(REPO / "voynich_20261028/data/ZL3b-n.txt")) if p["langue"] == "B"]
    folios = [p["folio"] for p in raw
              if len([x for x in (len([w for w in l if w]) for l in p["lignes"]) if x]) >= 2]
    assert len(folios) == len(layout)
    quire = [head[B.merged(f)]["Q"] if merge or fros or f != "fRos" else "?" for f in folios]
    resets = {i for i in range(1, len(quire)) if quire[i] != quire[i - 1]} if reset else set()
    seeds, pooled = {}, []
    for seed in (21, 22, 23):
        out = scribe(layout, reserve, SETTINGS, seed, resets)
        if merge:
            joined = {}
            for pid, page in zip(ids, out):
                joined.setdefault(pid, []).extend(page)
            pages = [((quire[ids.index(p)], seed), ord(head[p]["P"]), [tuple(vx.glyphs(w)) for l in pg for w in l if w])
                     for p, pg in joined.items()]
            pages = [x for x in pages if len(x[2]) >= 30]
        else:
            pages, rank = [], collections.Counter()
            for i, page in enumerate(out):
                ws = [tuple(vx.glyphs(w)) for l in page for w in l if w]
                if len(ws) >= 30:
                    pages.append(((quire[i], seed), rank[quire[i]], ws)); rank[quire[i]] += 1
        rows = contrasts(pages)
        seeds[seed] = stats(rows); seeds[seed]["quires"] = [g[0] for g, _, _ in rows]; pooled += rows
    return {"pooled": stats(pooled), "seeds": seeds}


def main():
    B.mx.setup(str(REPO), str(Path.home() / "Source/voynich-log/dl"))
    head = B.headers()
    v = voynich(head)
    ids = B.layout_ids()
    q = ["?" if p == "fRos" else head[p]["Q"] for p in ids]
    q_all = [head[p]["Q"] for p in ids]
    res = {"page_counts": {L: sum(l == L and len(w) >= 30 for _, l, w in B.voynich_pages(head)) for L in "AB"},
           "quire_starts": sum(q[i] != q[i - 1] for i in range(1, len(q))),
           "quire_starts_with_fRos_header": sum(q_all[i] != q_all[i - 1] for i in range(1, len(q_all))),
           "voynich": {"A+B": stats(v["A"] + v["B"]), "A": stats(v["A"]), "B": stats(v["B"])},
           "RESET": control(head, True, False), "CONTINUOUS": control(head, False, False),
           "exploratory_fros_quire_N": {"RESET": control(head, True, False, True), "CONTINUOUS": control(head, False, False, True)},
           "exploratory_merged": {"RESET": control(head, True, True), "CONTINUOUS": control(head, False, True)}}
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
