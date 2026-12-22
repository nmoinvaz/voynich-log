"""T627: does the scribe mark a label with o? Stricter remainder test. Plan: results/t627/plan.md.
Remainder after the first o must be an established word: >= 3 glyphs, seen >= 5 times in running text.
Imports T613's loaders, sets, null and scoring unchanged.
Usage: t627_label_o_strict.py REPO BIBLES WORK DL OUTDIR"""
import json, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import data_graphs as dg  # noqa: E402
from t599_name_syllables import load, pools, Pool  # noqa: E402
from t613_label_o import (CALIB, CLASSES, EXPLORATORY, ROWS, SAMPLES, TRIALS, isO, klass, oneoffs, score,  # noqa: E402
                          table)

PLANT, MINLEN, MINCOUNT = .30, 3, 5
SHARES = [round(.30 + .05 * i, 2) for i in range(15)]


def established(pool, w, sub=None):
    r = w[1:]
    return len(r) >= MINLEN and pool.count[r] - (sub[r] if sub else 0) >= MINCOUNT


def plant_trial(pool, tok_tab, one_tab, n, share, seed):
    r, dr = random.Random(seed), random.Random(seed + 500000)
    s = r.sample(pool.words, n)
    c0 = Counter(s)
    ok = [j for j, w in enumerate(s) if ("o",) + w not in pool.count]
    t = s[:]
    if round(share * n) > len(ok):
        return None
    for j in r.sample(ok, round(share * n)):
        t[j] = ("o",) + s[j]
    hap, _ = oneoffs(t, pool)
    f0 = lambda w: established(pool, w, c0)
    a = score([w for w in t if isO(w)], f0, tok_tab, ROWS[:1], dr)["o"]
    b = score(hap, f0, one_tab, ROWS[:1], dr)["o"]
    return {"tokens": a, "oneoffs": b}


def power(pool, tok_tab, one_tab, n, share, base):
    trials = [plant_trial(pool, tok_tab, one_tab, n, share, base + i) for i in range(TRIALS)]
    if None in trials:
        return {"share": share, "passed": False, "infeasible": "too few words whose o-prefixed form is a non-word"}
    det = {k: sum(t[k]["p"] < .01 for t in trials) for k in ("tokens", "oneoffs")}
    return {"share": share, "detected": det, "of": TRIALS, "passed": all(v >= 18 for v in det.values()),
            "mean_diff": {k: statistics.mean(t[k]["diff"] for t in trials) for k in det},
            "mean_n": {k: statistics.mean(t[k]["n"] for t in trials) for k in det}, "trials": trials}


def graph(res, out):
    W, H = 720, 300
    svg = dg.Svg(W, H)
    dg.caption(svg, 70, 26, "Label o-words whose remainder is an established word",
               "label share (dot) against 1,000 length-matched running-text draws (bar: 95%, tick: median)")
    names = [("tokens", "all label o-words"), ("oneoffs", "label o one-offs")]
    x, y, w, h = 190, 80, 480, 120
    sx, sy = dg.axes(svg, x, y, w, h, (0, 1), (0, 2), "remainder established (share of o-words)", "",
                     xfmt=lambda v: f"{v:.0%}", yfmt=lambda v: "")
    for i, (key, nm) in enumerate(names):
        r = res[key]["o"]
        cy = sy(i + .5)
        svg.text(x - 10, cy + 4, nm, 12, dg.INK, anchor="end", weight="bold")
        svg.add(f'<rect x="{sx(r["lo"])}" y="{cy - 8}" width="{max(sx(r["hi"]) - sx(r["lo"]), 1)}" height="16" '
                f'fill="{dg.SERIES[-1]}" fill-opacity="0.35"><title>null 95%: {r["lo"]:.1%} to {r["hi"]:.1%}</title></rect>')
        svg.add(f'<line x1="{sx(r["median"])}" y1="{cy - 10}" x2="{sx(r["median"])}" y2="{cy + 10}" '
                f'stroke="{dg.INK}" stroke-width="2"/>')
        dg.marker(svg, "circle", sx(r["found"]), cy, dg.SERIES[i], f'{nm}: {r["found"]:.1%} of {r["n"]}, null median '
                  f'{r["median"]:.1%}, p {r["p"]:.3f}')
        svg.text(sx(1) - 2, cy - 12, f'{r["found"]:.0%} vs {r["median"]:.0%}, n {r["n"]}, p {r["p"]:.3f}', 10, dg.INK_SOFT,
                 anchor="end")
    height = dg.footnote(svg, ["ZL3b-n (EVA)", "scripts/t627_label_o_strict.py"], None, [], y + h + 50,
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
    otoks = [w for w in pool.words if isO(w)]
    fpool = lambda w: established(pool, w)
    print(f"label tokens {n}, pool {len(pool.words)}, running o-word tokens {len(otoks)}", flush=True)
    print(f"running o-words with established remainder: {sum(map(fpool, otoks)) / len(otoks):.3f}", flush=True)

    rnd = random.Random(627)
    tok_tab = table((w, fpool(w)) for w in otoks)
    one_items = []
    for _ in range(SAMPLES):
        s = rnd.sample(pool.words, n)
        hap, c = oneoffs(s, pool)
        one_items += [(w, established(pool, w, c)) for w in hap]
    one_tab = table(one_items)
    print(f"null one-off o-words per sample {len(one_items) / SAMPLES:.1f}; "
          f"established share {sum(f for _, f in one_items) / len(one_items):.3f}", flush=True)
    lc = Counter(lab)
    Lt = [w for w in lab if isO(w)]
    Lo = [w for w, c in lc.items() if c == 1 and isO(w)]
    print(f"label o tokens {len(Lt)}, label o one-offs {len(Lo)} (counts only)", flush=True)

    # control 1: power at the registered 30% plant
    ctl = {"power": power(pool, tok_tab, one_tab, n, PLANT, 6270)}
    p30 = ctl["power"]
    print("power 30%", p30["detected"], "mean diff", p30["mean_diff"], "mean n", p30["mean_n"], flush=True)
    if not p30["passed"]:
        sweep = []
        for sh in SHARES[1:]:
            r = power(pool, tok_tab, one_tab, n, sh, 6270)
            sweep.append({k: v for k, v in r.items() if k != "trials"})
            print(f"power {sh:.0%}", r.get("detected", r.get("infeasible")), flush=True)
        ok = [s["share"] for s in sweep if s["passed"]]
        ctl["sweep"] = sweep
        ctl["smallest_share_18_of_20"] = min(ok) if ok else None
        print("smallest plant share detected in >= 18 of 20 for both sets:", ctl["smallest_share_18_of_20"], flush=True)

    # control 2: calibration (no label values)
    r, dr = random.Random(6271), random.Random(6272)
    ho = 0
    for _ in range(CALIB):
        s = otoks[:]
        r.shuffle(s)
        A, B = s[:len(s) // 2], s[len(s) // 2:]
        res = score(r.sample(A, len(Lt)), fpool, table((w, fpool(w)) for w in B), ROWS[:1], dr)
        ho += res["o"]["p"] < .05
    ctl["calibration_halves"] = {"hits": ho, "of": CALIB, "passed": .02 <= ho / CALIB <= .08}
    print("calibration halves", ctl["calibration_halves"], flush=True)
    r, hits, sizes = random.Random(6273), 0, []
    for _ in range(CALIB):
        s = r.sample(pool.words, n)
        hap, c = oneoffs(s, pool)
        sizes.append(len(hap))
        res = score(hap, lambda w: established(pool, w, c), one_tab, ROWS[:1], dr)
        hits += "o" in res and res["o"]["p"] < .05
    ctl["calibration_oneoffs"] = {"hits": hits, "of": CALIB, "passed": .02 <= hits / CALIB <= .08,
                                  "mean_oneoff_o_words": statistics.mean(sizes)}
    print("calibration one-offs", ctl["calibration_oneoffs"], flush=True)
    ctl["passed"] = p30["passed"] and ctl["calibration_halves"]["passed"] and ctl["calibration_oneoffs"]["passed"]
    (out / "controls.json").write_text(json.dumps(ctl, indent=1) + "\n")
    if not ctl["passed"]:
        sys.exit("control failed: label set not scored")

    rnd = random.Random(627)
    ex = ROWS + [EXPLORATORY]
    res = {"tokens": score(Lt, fpool, tok_tab, ex, rnd), "oneoffs": score(Lo, fpool, one_tab, ex, rnd)}
    for k in res:
        for v in res[k].values():
            v["class"] = klass(v)
    a, b = res["tokens"]["o"]["class"], res["oneoffs"]["o"]["class"]
    res["verdict"] = a if a == b else "undecided"
    (out / "t627.json").write_text(json.dumps(res, indent=1) + "\n")
    graph(res, out / "t627.svg")
    print(json.dumps(res, indent=1))
