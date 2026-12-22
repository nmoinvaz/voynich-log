"""T614: does hand 1's edge coupling rise through his pages? Plan: results/t614/plan.md.
Usage: python3 -I -B -u t614_practice_perm.py REPO BIBLES WORK DL OUTDIR MODE [ARGS]
MODE: ctl1 | plant LO HI | combine | score HAND | final
`score` and `final` refuse to run unless controls.json says both controls passed."""
import json, math, random, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vx  # noqa: E402
import t600_practice_hand as T  # noqa: E402

BLOCK, PERMS, PLANT_PERMS, T176 = 500, 2000, 300, T.T176
LOG = [0.0] + [math.log2(i) for i in range(1, 4000)]
T.BLOCK = BLOCK


def fast_edge(lines, reps=20, seed=0):
    """gates.edge_excess with the same random stream and arithmetic order up to rounding."""
    xs = [a[-1] for ln in lines for a, b in zip(ln, ln[1:])]
    ys = [b[0] for ln in lines for a, b in zip(ln, ln[1:])]
    n = len(xs); ids = {s: i for i, s in enumerate(set(xs) | set(ys))}; K = len(ids)
    xi = [ids[x] for x in xs]; yi = [ids[y] for y in ys]
    ai, bi = [0] * K, [0] * K
    for s, c in Counter(xs).items(): ai[ids[s]] = c
    for s, c in Counter(ys).items(): bi[ids[s]] = c
    ln2n = math.log2(n)

    def mi(yl):
        t = 0.0
        for k, v in Counter([x * K + y for x, y in zip(xi, yl)]).items():
            x, y = divmod(k, K); t += v * (LOG[v] + ln2n - LOG[ai[x]] - LOG[bi[y]])
        return t / n
    rnd = random.Random(seed)
    null = sum(mi(rnd.sample(yi, n)) for _ in range(reps)) / reps
    return mi(yi) - null


def blocks(lines): return T.blocks(lines, BLOCK)
def edges(bs): return [fast_edge(b) for b in bs]


def rho_of(vals):
    n = len(vals); order = sorted(range(n), key=vals.__getitem__); r = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]: j += 1
        for k in range(i, j + 1): r[order[k]] = (i + j) / 2
        i = j + 1
    m = (n - 1) / 2
    num = sum((k - m) * (r[k] - m) for k in range(n))
    den = (sum((k - m) ** 2 for k in range(n)) * sum((x - m) ** 2 for x in r)) ** .5
    return num / den if den else 0.0


def page_rho(pages, order):
    return rho_of(edges(blocks(T.flat(pages[n] for n in order))))


def pool(pages, n_perm, rnd):
    names = list(pages); out = []
    for _ in range(n_perm):
        rnd.shuffle(names); out.append(page_rho(pages, names))
    return out


def pval(rho, null): return (1 + sum(r >= rho - 1e-12 for r in null)) / (1 + len(null))


def check_fast(by):
    worst = 0.0
    for p in by.values():
        for b in blocks(T.flat(p.values())): worst = max(worst, abs(fast_edge(b) - T.gates.edge_excess(b)))
    assert worst < 1e-12, worst
    return worst


def block_meta(pages, info):
    spans, k = [], 0
    for n, lns in pages.items():
        w = sum(len(l) for l in lns); spans.append((n, k, k + w)); k += w
    out = []
    for i in range(k // BLOCK):
        lo, hi = i * BLOCK, (i + 1) * BLOCK
        ps = [n for n, a, b in spans if a < hi and b > lo]
        out.append({"pages": [ps[0], ps[-1]], "quires": sorted({info[n]["quire"] for n in ps}),
                    "sections": dict(Counter(info[n]["section"] for n in ps))})
    return out


def ctl1(by, out):
    p1 = by["1"]; bad = T_check = check_fast(by)
    obs_rho, e_obs = page_rho(p1, list(p1)), edges(blocks(T.flat(p1.values())))
    null = pool(p1, PERMS, random.Random(614))
    rnd = random.Random(614001); names = list(p1); rows = []
    for _ in range(200):
        rnd.shuffle(names); r = page_rho(p1, names); rows.append((r, pval(r, null)))
    share = sum(p < .05 for _, p in rows) / len(rows)
    res = {"max_fast_vs_gates": T_check, "blocks": len(e_obs), "pool_n": len(null), "pool_sd": (sum(x * x for x in null) / len(null)) ** .5,
           "pool_q95": sorted(null)[int(.95 * len(null))], "shuffles": rows, "share_p_lt_05": share, "pass": .02 <= share <= .08}
    (out / "ctl1.json").write_text(json.dumps(res, indent=1) + "\n"); print(f"control 1: p<.05 in {share:.1%}, pass={res['pass']}")


def plant(by, out, lo, hi):
    p1, p2 = by["1"], by["2"]; lines2 = T.flat(p2.values()); nb = len(blocks(T.flat(p1.values())))
    share = [.5 * i / (nb - 1) for i in range(nb)]; sizes = [len(l) for pg in p1.values() for l in pg]; rows = []
    for i in range(lo, hi):
        flat = T.swap_lines(list(p1.values()), lines2, share, random.Random(6000 + i))
        pages, k = {}, 0
        for n, lns in p1.items(): pages[n] = flat[k:k + len(lns)]; k += len(lns)
        names = list(pages); r = page_rho(pages, names)
        null = pool(pages, PLANT_PERMS, random.Random(614100 + i)); rows.append((i, r, pval(r, null)))
        print(i, f"rho {r:+.2f} p {rows[-1][2]:.3f}", flush=True)
    (out / f"plant_{lo}_{hi}.json").write_text(json.dumps(rows) + "\n")


def combine(out):
    c1 = json.loads((out / "ctl1.json").read_text()); rows = []
    for f in sorted(out.glob("plant_*.json")): rows += json.loads(f.read_text())
    assert sorted(r[0] for r in rows) == list(range(200)), "plants missing"
    share = sum(p < .05 for _, _, p in rows) / 200; rhos = sorted(r for _, r, _ in rows)
    res = {"control1": {k: c1[k] for k in ("share_p_lt_05", "pass", "pool_sd", "pool_q95", "pool_n")},
           "control2": {"share_p_lt_05": share, "median_rho": rhos[100], "p5_rho": rhos[10], "p95_rho": rhos[189],
                        "perms_per_plant": PLANT_PERMS, "pass": share >= .8}}
    res["pass"] = res["control1"]["pass"] and res["control2"]["pass"]
    (out / "controls.json").write_text(json.dumps(res, indent=1) + "\n")
    a, b = res["control1"], res["control2"]
    md = ["## T614 controls", "", "| Control | Result | Registered bar | Verdict |", "|---|---|---|---|",
          f"| 1. 200 page-orders of hand 1 | p < .05 in {a['share_p_lt_05']:.1%}; permuted rho SD {a['pool_sd']:.2f}, 95th pct {a['pool_q95']:+.2f} | 2-8% | {'pass' if a['pass'] else 'FAIL'} |",
          f"| 2. planted trend, lines from hand 2, 0 to 50% | p < .05 in {b['share_p_lt_05']:.1%} of 200 plants ({PLANT_PERMS} perms each); median rho {b['median_rho']:+.2f}, 5-95% {b['p5_rho']:+.2f} to {b['p95_rho']:+.2f} | >= 80% | {'pass' if b['pass'] else 'FAIL'} |", "",
          f"**{'Both controls pass.' if res['pass'] else 'A control failed. The hands are not scored.'}**"]
    (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))


def score(by, info, out, h):
    if not json.loads((out / "controls.json").read_text())["pass"]: sys.exit("controls failed: not scoring")
    pages = by[h]; e = edges(blocks(T.flat(pages.values()))); rho = rho_of(e)
    null = pool(pages, PERMS, random.Random(614))
    res = {"blocks": len(e), "edge": e, "rho": rho, "p": pval(rho, null), "null_sd": (sum(x * x for x in null) / len(null)) ** .5,
           "null_q95": sorted(null)[int(.95 * len(null))], "meta": block_meta(pages, info)}
    (out / f"score_{h}.json").write_text(json.dumps(res, indent=1) + "\n"); print(h, f"rho {rho:+.3f} p {res['p']:.4f}")


def final(out):
    r = {h: json.loads((out / f"score_{h}.json").read_text()) for h in "123"}
    h1, rest = r["1"], (r["2"], r["3"])
    v = ("favored" if h1["p"] < .05 and h1["rho"] >= .4 and all(x["p"] > .10 for x in rest)
         else "refuted" if h1["p"] > .25 else "undecided")
    r["verdict"] = v; r["t176_levels"] = T176
    (out / "t614.json").write_text(json.dumps(r, indent=1) + "\n")
    print(v, {h: (round(r[h]["rho"], 3), round(r[h]["p"], 4)) for h in "123"})


if __name__ == "__main__":
    out, mode = Path(sys.argv[5]), sys.argv[6]; out.mkdir(parents=True, exist_ok=True)
    if mode == "combine": combine(out); sys.exit()
    if mode == "final": final(out); sys.exit()
    vx.setup(sys.argv[1], sys.argv[4]); by, info = T.load(Path(sys.argv[1]), sys.argv[4])
    if mode == "ctl1": ctl1(by, out)
    elif mode == "plant": plant(by, out, int(sys.argv[7]), int(sys.argv[8]))
    elif mode == "score": score(by, info, out, sys.argv[7])
