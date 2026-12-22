"""T604: are label one-offs the same kind of word as running text's one-offs? Plan: results/t604/plan.md.
Usage: t604_label_oneoffs.py REPO BIBLES WORK DL OUTDIR [v1]
Controls are v2 (plan.md addendum) unless the last argument is v1."""
import json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import gates  # noqa: E402
import data_graphs as dg  # noqa: E402
from t599_name_syllables import load, pools, Pool  # noqa: E402

V1 = len(sys.argv) > 6 and sys.argv[6] == "v1"
NULLS, CALIB, CUTS = 1000, (200 if V1 else 1000), 30
MEAS = ["length", "edge_tv", "h2", "found", "neighbors"]
NAMES = {"length": "length (glyphs)", "edge_tv": "first + last glyph (TV)", "h2": "h2 of glyphs (bits)",
         "found": "found in running text", "neighbors": "one-edit neighbor in running text"}
ONE_SIDED = {"edge_tv"}


class Index:
    """One-edit neighbors among the pool's word types (glyph tuples)."""
    def __init__(self, pool):
        self.pool, self.wild, self.dele, self.memo = pool, defaultdict(list), defaultdict(list), {}
        for v in pool.count:
            for i in range(len(v)):
                self.wild[v[:i] + ("*",) + v[i + 1:]].append(v)
                self.dele[v[:i] + v[i + 1:]].append(v)

    def near(self, w):
        if w not in self.memo:
            s = set(self.dele.get(w, ()))
            for i in range(len(w)):
                s.update(self.wild.get(w[:i] + ("*",) + w[i + 1:], ()))
                if w[:i] + w[i + 1:] in self.pool.count:
                    s.add(w[:i] + w[i + 1:])
            s.discard(w)
            self.memo[w] = tuple(s)
        return self.memo[w]


def one_offs(tokens):
    return [w for w, n in Counter(tokens).items() if n == 1]


def edges(ws):
    return Counter(w[0] for w in ws), Counter(w[-1] for w in ws)


def tv(c, ref):
    n = sum(c.values())
    return 0.5 * sum(abs(c[k] / n - ref.get(k, 0)) for k in set(c) | set(ref))


def cut_stat(hap, ref, rnd, m):
    """(edge TV, h2) of m one-offs drawn from hap."""
    s = rnd.sample(hap, m)
    f, l = edges(s)
    return tv(f, ref[0]) + tv(l, ref[1]), gates.h2([[w] for w in s])


def basic(hap, count, inside, idx):
    ok = lambda v: count[v] - inside.get(v, 0) > 0
    return {"length": statistics.mean(map(len, hap)),
            "found": sum(ok(w) for w in hap) / len(hap),
            "neighbors": sum(any(ok(v) for v in idx.near(w)) for w in hap) / len(hap)}


def scored(hap, count, inside, idx, ref, m, rnd):
    r = basic(hap, count, inside, idx)
    m = min(m, len(hap))
    pairs = [cut_stat(hap, ref, rnd, m) for _ in range(CUTS)]
    r["edge_tv"] = statistics.mean(p[0] for p in pairs)
    r["h2"] = statistics.mean(p[1] for p in pairs)
    f, l = edges(hap)
    r["first_tv"], r["last_tv"] = tv(f, ref[0]), tv(l, ref[1])
    r["n_oneoff"] = len(hap)
    return r


def p_value(meas, x, dist):
    d = sorted(dist)
    ge = (1 + sum(v >= x - 1e-12 for v in d)) / (1 + len(d))
    if meas in ONE_SIDED:
        return ge
    le = (1 + sum(v <= x + 1e-12 for v in d)) / (1 + len(d))
    return min(1.0, 2 * min(ge, le))


def versus(r, nulls):
    out = {}
    for k in MEAS:
        d = sorted(nulls[k])
        out[k] = {"value": r[k], "median": statistics.median(d), "lo": d[int(.025 * len(d))],
                  "hi": d[int(.975 * len(d))], "p": p_value(k, r[k], d)}
    return out


def singleton_draws(pool, n, k, taken, rnd):
    """k distinct types, each the type of a random pool token kept with probability (1 - (n-1)/N)^(count-1)."""
    q, N, got = 1 - (n - 1) / len(pool.words), len(pool.words), []
    while len(got) < k:
        w = rnd.choice(pool.words)
        if w in taken or w in got:
            continue
        if rnd.random() < q ** (pool.count[w] - 1):
            got.append(w)
    return got


def singleton_bernoulli(pool, n, taken, rnd):
    """Each pool type enters independently with its chance of being a one-off in an n-token sample."""
    N = len(pool.words)
    q = 1 - (n - 1) / (N - 1)
    return [w for w, c in pool.count.items() if w not in taken and rnd.random() < c * (n / N) * q ** (c - 1)]


def graph(res, out):
    W, H = 700, 400
    svg = dg.Svg(W, H)
    dg.caption(svg, 70, 26, "Label one-offs against size-matched running-text one-offs",
               "label value (dot) in units of the null's 95% range: 0 = its 2.5% point, 1 = its 97.5% point")
    x, y, w, h = 250, 70, 400, 240
    lo, hi = -4.0, 7.0
    sx, sy = dg.axes(svg, x, y, w, h, (lo, hi), (0, len(MEAS)), "label value in null range (0 = 2.5%, 1 = 97.5%)", "measure (value, p)",
                     xfmt=lambda v: f"{v:g}", yfmt=lambda v: "")
    for i, k in enumerate(MEAS):
        r = res["labels"][k]
        cy = sy(i + .5)
        svg.add(f'<rect x="{sx(0)}" y="{cy - 12}" width="{sx(1) - sx(0)}" height="24" fill="{dg.SERIES[-1]}" '
                f'fill-opacity="0.35"><title>null 95%: {r["lo"]:.4g} to {r["hi"]:.4g}, median {r["median"]:.4g}</title></rect>')
        z = (r["value"] - r["lo"]) / (r["hi"] - r["lo"]) if r["hi"] > r["lo"] else .5
        dg.marker(svg, "circle", sx(z), cy, dg.SERIES[0],
                  f'{NAMES[k]}: {r["value"]:.4g}, null median {r["median"]:.4g}, p {r["p"]:.3f}')
        svg.text(x - 10, cy + 4, NAMES[k], 12, dg.INK, anchor="end")
        svg.text(sx(hi) - 4, cy - 14, f'{r["value"]:.4g} (null {r["median"]:.4g}), p {r["p"]:.3f}', 11, dg.INK_SOFT, anchor="end")
    height = dg.footnote(svg, ["ZL3b-n (EVA)", "scripts/t604_label_oneoffs.py"], None, [], y + h + 50,
                         "https://github.com/nmoinvaz/voynich-log")
    out.write_text(svg.finish(height))


if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve()
    vx.setup(repo, dl)
    labels, running, _ = load(repo / "voynich_20261028/data/ZL3b-n.txt")
    pool = pools(running)[0]
    pool = Pool(pool)
    lab = [w for x in labels for w in x[3]]
    n = len(lab)
    idx = Index(pool)
    out.mkdir(parents=True, exist_ok=True)
    print(f"label tokens {n}, pool tokens {len(pool.words)}, pool types {len(pool.count)}", flush=True)

    # null: 1,000 samples of n running-text tokens
    rnd = random.Random(605)
    haps, nb = [], []
    for _ in range(NULLS):
        s = rnd.sample(pool.words, n)
        h = one_offs(s)
        haps.append(h)
        nb.append(basic(h, pool.count, Counter(s), idx))
    m = min(len(h) for h in haps)
    ref = [Counter(), Counter()]
    for h in haps:
        f, l = edges(h)
        ref[0].update(f); ref[1].update(l)
    ref = [{k: v / sum(c.values()) for k, v in c.items()} for c in ref]
    cr = random.Random(6050)
    nulls = {k: [b[k] for b in nb] for k in ("length", "found", "neighbors")}
    pairs = [cut_stat(h, ref, cr, m) for h in haps]
    nulls["edge_tv"], nulls["h2"] = [p[0] for p in pairs], [p[1] for p in pairs]
    print(f"null drawn, cut size m={m}, null one-offs median {statistics.median(map(len, haps))}", flush=True)

    # control 1: calibration
    rnd, hits = random.Random(6041 if V1 else 6141), Counter()
    for _ in range(CALIB):
        s = rnd.sample(pool.words, n)
        r = scored(one_offs(s), pool.count, Counter(s), idx, ref, m, random.Random(rnd.random()))
        v = versus(r, nulls)
        for k in MEAS:
            hits[k] += v[k]["p"] < .05
    calib = {k: {"hits": hits[k], "of": CALIB, "passed": .02 <= hits[k] / CALIB <= .08} for k in MEAS}

    # control 2: planted
    prnd = random.Random(6040)
    lc = Counter(lab)
    hap = [w for w in lc if lc[w] == 1]
    kept = {w for w in lc if lc[w] > 1}
    if V1:
        plant = singleton_draws(pool, n, len(hap), kept, prnd)
    else:
        plant = singleton_bernoulli(pool, n, kept, random.Random(6140))
    pr = scored(plant, pool.count, Counter(plant), idx, ref, m, random.Random(6040))
    pv = versus(pr, nulls)
    planted = {"measures": pv, "replaced": len(plant),
               "differ_at_05": [k for k in MEAS if pv[k]["p"] < .05]}
    planted["passed"] = len(planted["differ_at_05"]) <= 1

    # power checks (not a gate)
    srnd = random.Random(6042)
    shuf = [tuple(srnd.sample(w, len(w))) for w in hap]
    drop = [w[:-1] for w in hap if len(w) > 1]
    power = {}
    for name, ws in (("glyphs_shuffled_in_word", shuf), ("last_glyph_dropped", drop)):
        ws = list(dict.fromkeys(ws))
        r = scored(ws, pool.count, Counter(), idx, ref, m, random.Random(6043))
        power[name] = {k: {"value": v["value"], "p": v["p"]} for k, v in versus(r, nulls).items()}

    controls = {"version": "v1" if V1 else "v2", "calibration": calib, "planted": planted, "power_not_a_gate": power, "cut_size": m}
    (out / "controls.json").write_text(json.dumps(controls, indent=1) + "\n")
    print(json.dumps(controls, indent=1), flush=True)
    if not (all(c["passed"] for c in calib.values()) and planted["passed"]):
        sys.exit("control failed: label set not scored")

    # scoring
    lr = scored(hap, pool.count, Counter(), idx, ref, m, random.Random(6044))
    lv = versus(lr, nulls)
    res = {"tokens": n, "label_oneoffs": len(hap), "null_oneoff_median": statistics.median(map(len, haps)),
           "cut_size": m, "labels": lv,
           "components": {"first_tv": lr["first_tv"], "last_tv": lr["last_tv"],
                          "null_first_tv": statistics.median(tv(edges(h)[0], ref[0]) for h in haps),
                          "null_last_tv": statistics.median(tv(edges(h)[1], ref[1]) for h in haps)}}
    res["differ_at_01"] = [k for k in MEAS if lv[k]["p"] < .01]
    d = len(res["differ_at_01"])
    res["verdict"] = "favored" if d == 0 else "refuted" if d >= 2 else "undecided"

    # descriptive tables (not scored)
    f, l = edges(hap)
    nf, nl = Counter(), Counter()
    for h in haps:
        a, b = edges(h); nf.update(a); nl.update(b)
    tot = lambda c: sum(c.values())
    res["glyph_shares"] = {side: [[k, c[k] / tot(c), nc[k] / tot(nc)] for k, _ in
                                  sorted((nc + c).items(), key=lambda x: -x[1])[:12]]
                           for side, c, nc in (("first", f, nf), ("last", l, nl))}
    res["length_dist"] = {"labels": sorted(Counter(len(w) for w in hap).items()),
                          "null_mean_share": sorted((k, v / tot(Counter(len(w) for h in haps for w in h)))
                                                    for k, v in Counter(len(w) for h in haps for w in h).items())}
    (out / "t604.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    graph(res, out / "t604.svg")
    print(json.dumps({k: res[k] for k in ("labels", "differ_at_01", "verdict", "components")}, indent=1), flush=True)
