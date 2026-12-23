"""T1563: independent recount of T291 (blind pass). Usage: t1563_recount.py OUT.json"""
import collections, json, math, random, re, statistics, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path.home() / "Source/voynich-research"
FAB = REPO / "research/2026-12-19-fabrication"
sys.path[:0] = [str(HERE), str(FAB)]
ARGV, sys.argv = sys.argv, [sys.argv[0], str(REPO), str(Path.home() / "Source/voynich-log/dl/bible"), "unused", str(Path.home() / "Source/voynich-log/dl")]
import mx, vx  # noqa: E402
import fabriquer2 as F2  # noqa: E402
sys.argv = ARGV

SETTINGS = {"haut": 0.013301853025000561, "gauche": 0.058541988311086486, "page": 0.32892691907481036,
            "tel_quel": 0.5366996019084022, "deux_retouches": 0.21820374076429747, "marque_debut": 0.98,
            "marque_fin": 0.3466925582439685, "accord": 0.626016378321292, "suite": 0.3169532607899566,
            "coupure": 0.23628795930373034, "reserve": 147}
LOOK, PROB = 60, 0.8


def merged(folio):
    return re.sub(r"(?<=[rv])\d$", "", folio)


def headers():
    head = {}
    for raw in open(REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if m:
            v = dict(re.findall(r"\$(\w)=(\w+)", m[2]))
            head.setdefault(merged(m[1]), v)
    return head


def voynich_pages(head):
    pages = {}
    for r in vx.lines():
        pages.setdefault(merged(r["page"]), []).extend(r["words"])
    return [(p, head[p].get("L"), w) for p, w in pages.items()]


def layout_ids():
    """Folio of each page of the S79 B layout, with the same filters as F2.section."""
    pages = F2.B.lire_ivtff(str(REPO / "voynich_20261028/data/ZL3b-n.txt"))
    ids = []
    for p in pages:
        if p["langue"] != "B":
            continue
        n = [len([w for w in l if w]) for l in p["lignes"]]
        if len([x for x in n if x]) >= 2:
            ids.append(merged(p["folio"]))
    return ids


def features(words):
    n = len(words); gl = {w: vx.glyphs(w) for w in set(words)}
    have = collections.Counter(g for w in words for g in set(gl[w]))
    first = collections.Counter(gl[w][0] for w in words); last = collections.Counter(gl[w][-1] for w in words)
    start = collections.Counter(tuple(gl[w][:2]) for w in words if len(gl[w]) >= 2)
    end = collections.Counter(tuple(gl[w][-2:]) for w in words if len(gl[w]) >= 2)
    out = [lambda w, g=g: float(g in gl[w]) for g, c in have.items() if c >= 0.05 * n]
    out += [lambda w, g=g: float(gl[w][0] == g) for g, c in first.items() if c >= 0.03 * n]
    out += [lambda w, g=g: float(gl[w][-1] == g) for g, c in last.items() if c >= 0.03 * n]
    out += [lambda w, s=s: float(tuple(gl[w][:2]) == s) for s, _ in start.most_common(10)]
    out += [lambda w, s=s: float(tuple(gl[w][-2:]) == s) for s, _ in end.most_common(10)]
    out += [lambda w, t=t: float(w == t) for t, _ in collections.Counter(words).most_common(10)]
    out.append(lambda w: float(len(gl[w])))
    return out


def oddness(pages):
    """pages: id -> words, all of one language and at least 30 words."""
    words = [w for p in pages.values() for w in p]
    total = {k: 0.0 for k in pages}; used = 0
    for f in features(words):
        vec = {w: f(w) for w in set(words)}
        x = [vec[w] for w in words]; m = sum(x) / len(x); var = sum((a - m) ** 2 for a in x) / len(x)
        if not var:
            continue
        used += 1
        for k, p in pages.items():
            total[k] += (sum(vec[w] for w in p) / len(p) - m) ** 2 / (var / len(p))
    return {k: v / used for k, v in total.items()}


def slope(ys):
    xs = range(len(ys)); mx_ = statistics.fmean(xs); my = statistics.fmean(ys)
    return sum((x - mx_) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx_) ** 2 for x in xs)


def groups(pages, head):
    """pages: list of (id, lang, words). Returns (lang, quire, diff, slope) per group, and page counts."""
    out, counts = [], {}
    for lang in "AB":
        kept = {p: w for p, l, w in pages if l == lang and len(w) >= 30}
        if not kept:
            continue
        counts[lang] = len(kept)
        odd = oddness(kept); q = {}
        for p in kept:
            q.setdefault(head[p]["Q"], []).append(p)
        for quire, ids in q.items():
            if len(ids) < 4:
                continue
            ys = [odd[p] for p in sorted(ids, key=lambda p: head[p]["P"])]
            out.append((lang, quire, statistics.fmean(ys[2:]) - statistics.fmean(ys[:2]), slope(ys)))
    return out, counts


def boot(diffs):
    rnd = random.Random(1); n = len(diffs)
    s = sorted(sum(diffs[rnd.randrange(n)] for _ in range(n)) / n for _ in range(2000))
    step = math.sqrt(0.025 * 0.975 / 2000)
    se = [(s[round((p + step) * 2000)] - s[round((p - step) * 2000)]) / 2 for p in (0.025, 0.975)]
    return s[50], s[1949], se


def stats(g):
    d = [x[2] for x in g]; lo, hi, se = boot(d)
    return {"groups": len(g), "diff": statistics.fmean(d), "lo": lo, "hi": hi, "se_lo": se[0], "se_hi": se[1],
            "later": sum(x > 0 for x in d), "slope": statistics.fmean(x[3] for x in g)}


def scribe(layout, reserve, R, seed, ids, head, reset):
    r = random.Random(seed); words = [w for w, _ in reserve]; weights = [n for _, n in reserve]
    P = F2.poids_cases(reserve); H = F2.habitudes(reserve); pages = []; prev = []; quire = None
    for pid, lines in zip(ids, layout):
        if reset and head[pid]["Q"] != quire:
            prev = []
        quire = head[pid]["Q"]
        page = []; ecrits = []; fil = None
        for n in lines:
            line = []
            while len(line) < n:
                j = len(line); u = r.random(); src = None; variant = False
                view = prev + ecrits
                if fil is not None and fil + 1 < len(view) - 1 and r.random() < R["suite"]:
                    fil += 1; src = view[fil]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif line and u < R["haut"] + R["gauche"]:
                    src = line[-r.choice((1, 1, 2, 3)) if len(line) >= 3 else -1]; variant = True
                elif view and u < R["haut"] + R["gauche"] + R["page"]:
                    if r.random() < PROB:
                        fil = r.randrange(max(0, len(view) - LOOK), len(view))
                    else:
                        fil = r.randrange(len(prev), len(view)) if ecrits else r.randrange(len(view))
                    src = view[fil]
                if src is None:
                    src = r.choices(words, weights)[0]
                w = src
                if variant or r.random() > R["tel_quel"]:
                    w = F2.retoucher(w, r, P, H)
                    if r.random() < R["deux_retouches"]:
                        w = F2.retoucher(w, r, P, H)
                ps, rest = F2.lire(w)
                if ps:
                    if line and r.random() < R["accord"]:
                        p = line[-1]
                        if p.endswith("y") and ps[0][0] == "" and ps[0][1] == "o":
                            ps[0][0] = "q"
                        elif p and p[-1] in "rlns" and ps[0][0] == "q":
                            ps[0][0] = ""
                    if j == 0 and r.random() < R["marque_debut"]:
                        k, g = r.choice(((0, "d"), (0, "s"), (1, "y"), (3, "p"), (3, "t"), (0, "d"), (0, "s")))
                        if ps[0][k] != g and not (k == 0 and ps[0][0] == "q" and r.random() < 0.5):
                            ps[0][k] = g
                    if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                        ps[-1][10] = "m"; ps[-1][11] = ""
                        if not ps[-1][8]:
                            ps[-1][8] = "a"
                    new = F2.ecrire(ps, rest)
                    if F2.permis(new, H) or ((j == 0 or j == n - 1) and new):
                        w = new
                    ps, rest = F2.lire(w)
                    if ps and j < n - 1 and r.random() < R["coupure"]:
                        a = "".join(ps[-1][:8]) if len(ps) == 1 else F2.ecrire(ps[:-1]) + "".join(ps[-1][:8])
                        b = "".join(ps[-1][8:]) + rest
                        if len(a) >= 2 and len(b) >= 1:
                            line.append(a); ecrits.append(a); w = b
                line.append(w); ecrits.append(w)
            page.append(line)
        pages.append(page); prev = ecrits
    return pages


def control(head, reset):
    ids = layout_ids(); layout, reserve, _ = F2.section("B", SETTINGS["reserve"])
    assert len(ids) == len(layout)
    seeds, pooled = {}, []
    for seed in (21, 22, 23):
        out = scribe(layout, reserve, SETTINGS, seed, ids, head, reset)
        pages = {}
        for pid, page in zip(ids, out):
            pages.setdefault(pid, []).extend(w for l in page for w in l if w)
        g, _ = groups([(p, "B", w) for p, w in pages.items()], head)
        seeds[seed] = stats(g); pooled += g
    return {"pooled": stats(pooled), "seeds": seeds}


def main():
    mx.setup(str(REPO), str(Path.home() / "Source/voynich-log/dl"))
    head = headers()
    g, counts = groups(voynich_pages(head), head)
    ids = layout_ids(); q = [head[p]["Q"] for p in ids]
    res = {"page_counts": counts,
           "quire_starts": sum(i == 0 or q[i] != q[i - 1] for i in range(len(q))),
           "voynich": {"A+B": stats(g), "A": stats([x for x in g if x[0] == "A"]), "B": stats([x for x in g if x[0] == "B"])},
           "RESET": control(head, True), "CONTINUOUS": control(head, False)}
    Path(sys.argv[1]).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    print(json.dumps(res, sort_keys=True))


if __name__ == "__main__":
    main()
