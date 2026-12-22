"""T599: do one-off words built from two common words gather where names sit? Plan: results/t599/plan.md.
Usage: t599_name_syllables.py REPO BIBLES WORK DL OUTDIR"""
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import t464_lib as L  # noqa: E402
import data_graphs as dg  # noqa: E402
from t459_hands import page_info  # noqa: E402

NULLS, CALIB = 1000, 200
BINS = lambda w: min(max(len(w), 2), 9)


def load(path, comma_splits=False):
    """(labels, running words by section, herbal first words); a label is (page, line, type, words)."""
    info = page_info(path)
    labels, running, first, seen = [], [], [], set()
    for raw in open(path, encoding="utf-8"):
        m = L.LOC.match(raw)
        if not m or m[4][0] not in "LP":
            continue
        page, sec = m[1], info.get(m[1], {}).get("section")
        t = L.clean(m[5]).replace(",", "." if comma_splits else "")
        parts = [p for p in t.split(".") if p]
        words = [tuple(vx.glyphs(p)) if p.isascii() and p.isalpha() and p.islower() else None for p in parts]
        if m[4][0] == "L":
            if words and all(words):
                labels.append((page, int(m[2]), m[4], words))
            continue
        head = sec == "H" and page not in seen
        if head:
            seen.add(page)
            if words and words[0]:
                first.append((page, words[0]))
        running += [(sec, w) for i, w in enumerate(words) if w and not (head and i == 0)]
        if head and words and words[0]:
            running.append(("first", words[0]))
    return labels, running, first


def pools(running):
    """Labels draw on all running text; herbal first words on section H without the first words."""
    return [w for _, w in running], [w for s, w in running if s == "H"]


def cuts(w, common):
    return [i for i in range(1, len(w)) if common(w[:i]) and common(w[i:])]


class Pool:
    def __init__(self, words):
        self.words, self.count = words, Counter(words)
        self.common = {w for w, n in self.count.items() if n >= 5}

    def outside(self, inside):
        """Common-word test on the pool minus the tokens in `inside` (a Counter; empty if disjoint)."""
        return lambda x: x in self.common and self.count[x] - inside.get(x, 0) >= 5


def measure(tokens, common, keep=None):
    hap = [w for w, n in Counter(tokens).items() if n == 1 and (keep is None or keep(w))]
    split = [w for w in hap if cuts(w, common)]
    return {"tokens": len(tokens), "oneoff": len(hap), "split": len(split),
            "J": len(split) / len(hap) if hap else 0.0, "hap": hap, "splits": split}


def sample_measure(pool, n, rnd, absent=False):
    s = rnd.sample(pool.words, n)
    c = Counter(s)
    keep = (lambda w: pool.count[w] - c[w] == 0) if absent else None
    return measure(s, pool.outside(c), keep)


def null(pool, n, absent=False):
    rnd = random.Random(599)
    return [sample_measure(pool, n, rnd, absent) for _ in range(NULLS)]


def versus(j, dist):
    d = sorted(dist)
    med = statistics.median(d)
    return {"J": j, "median": med, "lo": d[int(.025 * len(d))], "hi": d[int(.975 * len(d))],
            "p": (1 + sum(x >= j - 1e-12 for x in d)) / (1 + len(d)), "ratio": j / med if med else None}


def length_matched(set_m, draws):
    """Null J with each sample's split rate per one-off length weighted like the set's one-off lengths."""
    weight = Counter(BINS(w) for w in set_m["hap"])
    per, total, hit = [], Counter(), Counter()
    for m in draws:
        yes = set(m["splits"])
        a = Counter(BINS(w) for w in m["hap"])
        b = Counter(BINS(w) for w in m["hap"] if w in yes)
        per.append((a, b))
        total += a
        hit += b
    return [sum(k * (b[l] / a[l] if a[l] else hit[l] / total[l]) for l, k in weight.items()) / set_m["oneoff"]
            for a, b in per]


def parts(pool, inside, split_words):
    common = pool.outside(inside)
    best = {}
    for w in split_words:
        i = max(cuts(w, common), key=lambda i: min(pool.count[w[:i]] - inside.get(w[:i], 0),
                                                   pool.count[w[i:]] - inside.get(w[i:], 0)))
        best[w] = (w[:i], w[i:])
    return best


def S(w):
    return "".join(w)


def part_report(pool, inside, best):
    common = pool.outside(inside)
    types = [w for w in pool.common if common(w)]
    a, b = [p[0] for p in best.values()], [p[1] for p in best.values()]
    top = Counter(a + b)
    fa, fb = Counter(a), Counter(b)
    mean = statistics.mean
    return {"first_len": mean(map(len, a)), "second_len": mean(map(len, b)), "part_len": mean(map(len, a + b)),
            "joined_len": mean(map(len, best)), "common_types": len(types), "common_len_type": mean(map(len, types)),
            "common_len_token": sum(len(w) * pool.count[w] for w in types) / sum(pool.count[w] for w in types),
            "top": [[S(w), n, fa[w], fb[w], pool.count[w] - inside.get(w, 0)] for w, n in
                    sorted(top.items(), key=lambda x: (-x[1], S(x[0])))[:15]]}


def graph(res, out):
    W, H = 640, 470
    svg = dg.Svg(W, H)
    dg.caption(svg, 70, 26, "One-off words that cut into two common words",
               "J per set (dot) against 1,000 size-matched running-text samples (bar: 95%, tick: median)")
    names = [("labels", "labels"), ("first", "herbal first words")]
    top = 0.1 * (int(max(max(res[k]["J"], res[k]["hi"]) for k, _ in names) * 10) + 2)
    x, y, w, h = 70, 70, 530, 280
    x, y, w, h = 70, 70, 530, 280
    _, sy = dg.axes(svg, x, y, w, h, (0, 2), (0, top), "set of words", "J (share of one-off types)",
                    xfmt=lambda v: "", yfmt=lambda v: f"{v:.0%}")
    for i, (k, label) in enumerate(names):
        r, cx = res[k], x + w * (2 * i + 1) / 4
        svg.add(f'<rect x="{cx - 14}" y="{sy(r["hi"])}" width="28" height="{sy(r["lo"]) - sy(r["hi"])}" '
                f'fill="{dg.SERIES[-1]}" fill-opacity="0.35"><title>null 95% {r["lo"]:.1%} to {r["hi"]:.1%}</title></rect>')
        svg.add(f'<line x1="{cx - 18}" y1="{sy(r["median"])}" x2="{cx + 18}" y2="{sy(r["median"])}" '
                f'stroke="{dg.INK}" stroke-width="2"/>')
        dg.marker(svg, "circle", cx, sy(r["J"]), dg.SERIES[0], f'{label}: J {r["J"]:.1%}, p {r["p"]:.3f}')
        dg.callout(svg, cx, sy(r["J"]), f'{r["J"]:.1%}, p {r["p"]:.3f}', dx=28, dy=-16)
        svg.text(cx, y + h + 18, f'{label} ({r["oneoff"]} one-offs)', 12, dg.INK_SOFT, anchor="middle")
    height = dg.footnote(svg, ["ZL3b-n (EVA)", "scripts/t599_name_syllables.py"], None, [], y + h + 50,
                         "https://github.com/nmoinvaz/voynich-log")
    out.write_text(svg.finish(height))


if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    vx.setup(repo, dl)
    zl = repo / "voynich_20261028/data/ZL3b-n.txt"
    labels, running, first = load(zl)
    allp, herbal = map(Pool, pools(running))
    lab = [w for x in labels for w in x[3]]
    heads = [w for _, w in first]
    SETS = {"labels": (lab, allp, Counter()), "first": (heads, herbal, Counter())}
    res = {"sizes": {"labels": len(lab), "first": len(heads), "pool_all": len(allp.words), "pool_H": len(herbal.words),
                     "common_all": len(allp.common), "common_H": len(herbal.common)}}
    draws = {k: null(p, len(t)) for k, (t, p, _) in SETS.items()}
    dists = {k: [m["J"] for m in d] for k, d in draws.items()}

    # controls
    rnd = random.Random(5990)
    hap = [w for w, n in Counter(lab).items() if n == 1]
    chosen = rnd.sample(hap, len(hap) // 2)
    commons, used, repl = sorted(allp.common), set(lab), {}
    for w in chosen:
        j = w
        while j in used:
            j = rnd.choice(commons) + rnd.choice(commons)
        used.add(j)
        repl[w] = j
    pm = measure([repl.get(w, w) for w in lab], allp.outside(Counter()))
    planted = versus(pm["J"], dists["labels"])
    planted.update(oneoff=pm["oneoff"], split=pm["split"], replaced=len(repl), passed=planted["p"] < .01)
    calib, rnd = {}, random.Random(5991)
    for k, (t, p, _) in SETS.items():
        hits = sum(versus(sample_measure(p, len(t), rnd)["J"], dists[k])["p"] < .05 for _ in range(CALIB))
        calib[k] = {"hits": hits, "of": CALIB, "passed": .02 <= hits / CALIB <= .08}
    res["controls"] = {"planted": planted, "calibration": calib}
    ok = planted["passed"] and all(c["passed"] for c in calib.values())
    out.mkdir(parents=True, exist_ok=True)
    (out / "controls.json").write_text(json.dumps(res["controls"], indent=1) + "\n")
    print(json.dumps(res["controls"]), flush=True)
    if not ok:
        sys.exit("control failed: sets not scored")

    # scoring
    for k, (t, pool, inside) in SETS.items():
        m = measure(t, pool.outside(inside))
        r = versus(m["J"], dists[k])
        r.update(tokens=m["tokens"], oneoff=m["oneoff"], split=m["split"])
        r["null_oneoff_median"] = statistics.median(d["oneoff"] for d in draws[k])
        best = parts(pool, inside, m["splits"])
        r["parts"] = part_report(pool, inside, best)
        r["length_matched"] = versus(m["J"], length_matched(m, draws[k]))
        r["oneoff_len"] = statistics.mean(map(len, m["hap"]))
        r["null_oneoff_len"] = statistics.median(statistics.mean(map(len, d["hap"])) for d in draws[k])
        a = measure(t, pool.outside(inside), lambda w: pool.count[w] == 0)
        r["absent"] = versus(a["J"], [d["J"] for d in null(pool, len(t), True)])
        r["absent"].update(oneoff=a["oneoff"], split=a["split"])
        # exploratory, added after the verdict was known
        per = versus(m["split"] / len(t), [d["split"] / len(t) for d in draws[k]])
        per["oneoff_share"] = m["oneoff"] / len(t)
        per["null_oneoff_share"] = r["null_oneoff_median"] / len(t)
        r["exploratory_per_token"] = per
        r["exploratory_gallows_initial"] = {
            "set": sum(w[0] in ("t", "k", "p", "f") for w in t) / len(t),
            "pool": sum(w[0] in ("t", "k", "p", "f") for w in pool.words) / len(pool.words)}
        res[k] = r
        if k == "labels":
            rows = ["folio\tlocus\ttype\tlabel\tword\tpart1\tpart2"]
            for page, line, typ, words in labels:
                rows += [f"{page}\t{line}\t{typ}\t{'.'.join(map(S, words))}\t{S(w)}\t{S(best[w][0])}\t{S(best[w][1])}"
                         for w in words if w in best]
            (out / "label_joins.tsv").write_text("\n".join(rows) + "\n")
    whole = measure(allp.words, allp.outside(Counter()))
    res["running_whole"] = {k: whole[k] for k in ("tokens", "oneoff", "split", "J")}

    l2, r2, f2 = load(zl, comma_splits=True)
    a2, h2 = map(Pool, pools(r2))
    for k, t, p in (("labels", [w for x in l2 for w in x[3]], a2), ("first", [w for _, w in f2], h2)):
        m = measure(t, p.outside(Counter()))
        r = versus(m["J"], [d["J"] for d in null(p, len(t))])
        r.update(tokens=m["tokens"], oneoff=m["oneoff"], split=m["split"])
        res[k]["comma_split"] = r

    A, B = res["labels"], res["first"]
    if A["p"] < .01 and A["J"] >= 1.5 * A["median"] and B["p"] < .05:
        res["verdict"] = "favored"
    elif A["J"] <= A["median"]:
        res["verdict"] = "refuted"
    else:
        res["verdict"] = "undecided"
    (out / "t599.json").write_text(json.dumps(res, indent=1) + "\n")
    graph(res, out / "t599.svg")
    print(json.dumps(res, indent=1))
