"""T613: does the scribe mark a label with o? Plan: results/t613/plan.md.
Share of label o-words whose remainder after the first o is a running-text word, against running-text o-words of the same length.
Usage: t613_label_o.py REPO BIBLES WORK DL OUTDIR"""
import json, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import data_graphs as dg  # noqa: E402
from t599_name_syllables import load, pools, Pool, BINS  # noqa: E402

NULLS, CALIB, TRIALS, SAMPLES, PLANT = 1000, 1000, 20, 1000, .30
GALLOWS = ("k", "t", "p", "f")
CLASSES = ["ok", "ot", "op", "of", "other"]
isO = lambda w: len(w) > 1 and w[0] == "o"
cls = lambda w: "o" + w[1] if w[1] in GALLOWS else "other"
cell = lambda w: (cls(w), BINS(w))
ROWS = [("o", lambda c: True, lambda c: c[1])] + [(k, (lambda k: lambda c: c[0] == k)(k), lambda c: c[1]) for k in CLASSES]
EXPLORATORY = ("o_class_matched", lambda c: True, lambda c: c)


def table(items):
    t = defaultdict(lambda: [0, 0])
    for w, f in items:
        c = t[cell(w)]
        c[0] += f
        c[1] += 1
    return t


def draws(weights, rates, rnd, n=NULLS):
    """Found shares of n draws: each word takes a random running-text word of its own cell (Binomial per cell)."""
    tf, tn = sum(f for f, _ in rates.values()), sum(m for _, m in rates.values())
    ps = {k: (rates[k][0] / rates[k][1] if k in rates and rates[k][1] else tf / tn) for k in weights}
    k = sum(weights.values())
    return [sum(rnd.binomialvariate(m, ps[b]) for b, m in weights.items()) / k for _ in range(n)]


def score(words, found, tab, rows, rnd):
    out = {}
    for name, sel, key in rows:
        ws = [w for w in words if sel(cell(w))]
        rates = defaultdict(lambda: [0, 0])
        for c, (f, m) in tab.items():
            if sel(c):
                rates[key(c)][0] += f
                rates[key(c)][1] += m
        if not ws or not rates:
            continue
        obs = sum(found(w) for w in ws) / len(ws)
        d = sorted(draws(Counter(key(cell(w)) for w in ws), rates, rnd))
        out[name] = {"n": len(ws), "found": obs, "median": statistics.median(d), "lo": d[int(.025 * len(d))],
                     "hi": d[int(.975 * len(d))], "p": (1 + sum(x >= obs - 1e-12 for x in d)) / (1 + len(d))}
        out[name]["diff"] = obs - out[name]["median"]
    return out


def klass(r):
    return ("favored" if r["diff"] >= .10 and r["p"] < .01 else "refuted" if abs(r["diff"]) <= .05 else "undecided")


def oneoffs(sample, pool):
    c = Counter(sample)
    return [w for w in c if c[w] == 1 and isO(w)], c


def graph(res, out):
    W, H = 720, 520
    svg = dg.Svg(W, H)
    dg.caption(svg, 70, 26, "Label o-words whose remainder after the first o is a running-text word",
               "label share (dot) against 1,000 length-matched running-text draws (bar: 95%, tick: median)")
    names = ["o"] + CLASSES
    x, y, w, h = 170, 90, 500, 340
    sx, sy = dg.axes(svg, x, y, w, h, (0, 1), (0, 2 * len(names)), "remainder found in running text (share of o-words)",
                     "prefix", xfmt=lambda v: f"{v:.0%}", yfmt=lambda v: "")
    dg.legend(svg, x + w, 72, [("all labels", dg.SERIES[0]), ("label one-offs", dg.SERIES[1])])
    for i, nm in enumerate(names):
        svg.text(x - 10, sy(2 * i + 1) + 4, nm if nm == "o" else nm + "-", 12, dg.INK, anchor="end", weight="bold")
        for j, (key, shape, color) in enumerate((("tokens", "circle", dg.SERIES[0]), ("oneoffs", "square", dg.SERIES[1]))):
            r = res[key].get(nm)
            if not r:
                continue
            cy = sy(2 * i + 0.5 + j)
            svg.add(f'<rect x="{sx(r["lo"])}" y="{cy - 8}" width="{max(sx(r["hi"]) - sx(r["lo"]), 1)}" height="16" '
                    f'fill="{dg.SERIES[-1]}" fill-opacity="0.35"><title>null 95%: {r["lo"]:.1%} to {r["hi"]:.1%}</title></rect>')
            svg.add(f'<line x1="{sx(r["median"])}" y1="{cy - 10}" x2="{sx(r["median"])}" y2="{cy + 10}" '
                    f'stroke="{dg.INK}" stroke-width="2"/>')
            dg.marker(svg, shape, sx(r["found"]), cy, color, f'{nm} {key}: {r["found"]:.1%} of {r["n"]}, null median '
                      f'{r["median"]:.1%}, p {r["p"]:.3f}')
            svg.text(sx(1) - 2, cy - 10, f'{r["found"]:.0%} vs {r["median"]:.0%}, n {r["n"]}, p {r["p"]:.3f}', 10, dg.INK_SOFT,
                     anchor="end")
    height = dg.footnote(svg, ["ZL3b-n (EVA)", "scripts/t613_label_o.py"], None, [], y + h + 50,
                         "https://github.com/nmoinvaz/voynich-log")
    out.write_text(svg.finish(height))


if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    vx.setup(repo, dl)
    out.mkdir(parents=True, exist_ok=True)
    labels, running, _ = load(repo / "voynich_20261028/data/ZL3b-n.txt")
    pool = Pool(pools(running)[0])
    lab = [w for x in labels for w in x[3]]
    n = len(lab)
    tokfound = lambda w: pool.count[w[1:]] > 0
    otoks = [w for w in pool.words if isO(w)]
    print(f"label tokens {n}, pool {len(pool.words)} tokens, running o-word tokens {len(otoks)}", flush=True)

    # null tables
    rnd = random.Random(613)
    tok_tab = table((w, tokfound(w)) for w in otoks)
    one_items = []
    for _ in range(SAMPLES):
        s = rnd.sample(pool.words, n)
        hap, c = oneoffs(s, pool)
        one_items += [(w, pool.count[w[1:]] - c[w[1:]] > 0) for w in hap]
    one_tab = table(one_items)
    lc = Counter(lab)
    Lt = [w for w in lab if isO(w)]
    Lo = [w for w, c in lc.items() if c == 1 and isO(w)]
    print(f"label o tokens {len(Lt)}, label o one-offs {len(Lo)}; null one-off o-words per sample {len(one_items) / SAMPLES:.1f}", flush=True)

    # control 1: calibration
    r, dr, ctl = random.Random(6131), random.Random(6130), {}
    ho = 0
    for _ in range(CALIB):
        s = otoks[:]
        r.shuffle(s)
        A, B = s[:len(s) // 2], s[len(s) // 2:]
        res = score(r.sample(A, len(Lt)), tokfound, table((w, tokfound(w)) for w in B), ROWS[:1], dr)
        ho += res["o"]["p"] < .05
    ctl["calibration_halves"] = {"hits": ho, "of": CALIB, "passed": .02 <= ho / CALIB <= .08}
    print("calibration halves", ctl["calibration_halves"], flush=True)
    r, hits, sizes = random.Random(6132), 0, []
    for _ in range(CALIB):
        s = r.sample(pool.words, n)
        hap, c = oneoffs(s, pool)
        sizes.append(len(hap))
        res = score(hap, lambda w: pool.count[w[1:]] - c[w[1:]] > 0, one_tab, ROWS[:1], dr)
        hits += "o" in res and res["o"]["p"] < .05
    ctl["calibration_oneoffs"] = {"hits": hits, "of": CALIB, "passed": .02 <= hits / CALIB <= .08,
                                  "mean_oneoff_o_words": statistics.mean(sizes)}
    print("calibration one-offs", ctl["calibration_oneoffs"], flush=True)

    # control 2: planted
    detected, trials = {"tokens": 0, "oneoffs": 0}, []
    for i in range(TRIALS):
        r = random.Random(6133 + i)
        s = r.sample(pool.words, n)
        c0 = Counter(s)
        ok = [j for j, w in enumerate(s) if ("o",) + w not in pool.count]
        t = s[:]
        for j in r.sample(ok, round(PLANT * n)):
            t[j] = ("o",) + s[j]
        hap, _ = oneoffs(t, pool)
        f0 = lambda w: pool.count[w[1:]] - c0[w[1:]] > 0
        a = score([w for w in t if isO(w)], f0, tok_tab, ROWS[:1], dr)["o"]
        b = score(hap, f0, one_tab, ROWS[:1], dr)["o"]
        detected["tokens"] += a["p"] < .01
        detected["oneoffs"] += b["p"] < .01
        trials.append({"tokens": a, "oneoffs": b})
    ctl["planted"] = {"detected": detected, "of": TRIALS, "passed": all(v >= 18 for v in detected.values()), "trials": trials}
    print("planted", detected, flush=True)
    ctl["passed"] = ctl["calibration_halves"]["passed"] and ctl["calibration_oneoffs"]["passed"] and ctl["planted"]["passed"]
    (out / "controls.json").write_text(json.dumps(ctl, indent=1) + "\n")
    if not ctl["passed"]:
        sys.exit("control failed: label set not scored")

    # scoring
    rnd = random.Random(613)
    ex = ROWS + [EXPLORATORY]
    res = {"tokens": score(Lt, tokfound, tok_tab, ex, rnd), "oneoffs": score(Lo, tokfound, one_tab, ex, rnd)}
    for k in res:
        for v in res[k].values():
            v["class"] = klass(v)
    a, b = res["tokens"]["o"]["class"], res["oneoffs"]["o"]["class"]
    res["verdict"] = a if a == b else "undecided"
    res["label_o_share"] = {"tokens": len(Lt) / n, "oneoffs": len(Lo) / sum(c == 1 for c in lc.values())}
    (out / "t613.json").write_text(json.dumps(res, indent=1) + "\n")
    graph(res, out / "t613.svg")
    print(json.dumps(res, indent=1))
