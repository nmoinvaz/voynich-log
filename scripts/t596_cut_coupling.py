"""T596: does the cut in a joined one-off carry the coupling of a space? Plan: results/t596/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t596_cut_coupling.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|explain|measure"""
import json, math, multiprocessing, os, random, statistics, sys
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gates  # noqa: E402
import t594_dropped_spaces as T94  # noqa: E402

SHUFFLES, DRAWS, DRAW_SHUFFLES, MATCHED = 200, 1000, 20, 200
CLOGC = [0.0] + [c * math.log2(c) for c in range(1, 100000)]


def excess(pairs, rnd, shuffles=SHUFFLES):
    """MI of the pairs minus its mean with the second members shuffled. Margins stay, so only the joint term moves."""
    ids = {}
    xs = [1000 * ids.setdefault(a, len(ids)) for a, _ in pairs]
    ys = [ids.setdefault(b, len(ids)) for _, b in pairs]
    joint = lambda y: math.fsum(map(CLOGC.__getitem__, Counter(map(int.__add__, xs, y)).values()))
    null = math.fsum(joint(rnd.sample(ys, len(ys))) for _ in range(shuffles)) / shuffles
    return (joint(ys) - null) / len(pairs)


def cuts(lines):
    """One-off type -> (the chosen cut, number of cuts)."""
    c = Counter(w for ln in lines for w in ln)
    return {w: (max(v, key=lambda ab: c[ab[0]] * c[ab[1]]), len(v)) for w, v in T94.split_oneoffs(lines).items()}


def space_pairs(lines):
    c = Counter(w for ln in lines for w in ln)
    return [(a[-1], b[0]) for ln in lines for a, b in zip(ln, ln[1:]) if c[a] >= 5 and c[b] >= 5]


def at_cut(chosen): return [(a[-1], b[0]) for a, b in chosen]


def score(lines, only=None):
    """S, E, D and SE; with `only`, S is over those one-off types alone."""
    s = cuts(lines)
    words = [w for w in s if only is None or w in only]
    cp, sp = at_cut(s[w][0] for w in words), space_pairs(lines)
    S, E = excess(cp, random.Random(596)), excess(sp, random.Random(596))
    rnd = random.Random(5961)
    boot = [excess(rnd.choices(cp, k=len(cp)), rnd, DRAW_SHUFFLES) for _ in range(DRAWS)]
    rnd = random.Random(596)
    matched = statistics.mean(excess(rnd.sample(sp, len(cp)), rnd, DRAW_SHUFFLES) for _ in range(MATCHED))
    return {"n": len(words), "multi": sum(s[w][1] > 1 for w in words) / len(words), "spaces": len(sp),
            "S": S, "E": E, "D": S - E, "SE": statistics.stdev(boot), "E_at_n": matched}


def plant(lines, dose):
    c = Counter(w for ln in lines for w in ln)
    spots = [(i, j) for i, ln in enumerate(lines) for j in range(len(ln) - 1) if c[ln[j]] >= 5 and c[ln[j + 1]] >= 5]
    want, used, at = round(dose * len(spots)), set(), {}
    for i, j in random.Random(5960).sample(spots, len(spots)):
        if len(at) == want: break
        if (i, j) in used or (i, j + 1) in used: continue
        used |= {(i, j), (i, j + 1)}
        at[i, j] = (lines[i][j], lines[i][j + 1])
    assert len(at) == want
    out = []
    for i, ln in enumerate(lines):
        new, j = [], 0
        while j < len(ln):
            if (i, j) in at: new.append(ln[j] + ln[j + 1]); j += 2
            else: new.append(ln[j]); j += 1
        out.append(new)
    return out, len(spots), list(at.values())


def top(pairs, k=10):
    return [("".join(p[:1]), p[1], n / len(pairs)) for p, n in Counter(pairs).most_common(k)]


def line(n, x):
    return (f"| {n} | {x['n']:,} | {x['S']:.3f} | {x['E']:.3f} | {x['D']:+.3f} | {x['SE']:.3f} | "
            f"{x['D'] / x['SE']:+.1f} |")


HEAD = ["| Text | Split one-offs | S | E | D | SE | D / SE |", "|---|---:|---:|---:|---:|---:|---:|"]


def controls(out, pages, pool):
    V = T94.H.V
    for L in "AB":
        was = [w for w in V.SC.words(V.SC.structure(L))]
        assert [w for ln in T94.flat(pages[f"Voynich {L}"]) for w in ln] == was, "tokens differ from T448's"
    base = T94.flat(pages["Voynich B"])
    sp = space_pairs(base)
    assert abs(excess(sp, random.Random(0), 20) - gates.edge_excess([[(a,), (b,)] for a, b in sp], reps=20)) < 1e-9
    planted = {d: plant(base, d) for d in (.02, .05)}
    jobs = {"unplanted": (base,)}
    meta = {}
    for d, (lines, spots, joins) in planted.items():
        s = cuts(lines)
        mine = {a + b for a, b in joins} & set(s)
        jobs[f"{d:.0%}"] = (lines,)
        jobs[f"{d:.0%} planted only"] = (lines, mine)
        true = {a + b: (a, b) for a, b in joins}
        meta[f"{d:.0%}"] = {"joins": len(joins), "spots": spots, "own": len(mine),
                            "cut_is_join": statistics.mean(s[w][0] == true[w] for w in mine)}
    res = {n: r.get() for n, r in [(n, pool.apply_async(score, a)) for n, a in jobs.items()]}
    un = res["unplanted"]
    for d in ("2%", "5%"):
        x = res[d]
        meta[d]["shift"] = (x["D"] - un["D"]) * -math.copysign(1, un["D"])
        meta[d]["se"] = max(x["SE"], un["SE"])
    ok = meta["5%"]["shift"] >= 2 * meta["5%"]["se"]
    md = ["## T596 controls", "", "Voynich B, plain and with adjacent common pairs joined (`Random(5960)`).", "",
          *HEAD, *[line(f"B {n}", x) for n, x in res.items()], "",
          "| Dose | Joins | Common pairs | Split one-offs from joins | Chosen cut is the join | Shift of D toward 0 | SE | Shift / SE |",
          "|---|---:|---:|---:|---:|---:|---:|---:|",
          *[f"| {d} | {m['joins']:,} | {m['spots']:,} | {m['own']:,} | {m['cut_is_join']:.1%} | {m['shift']:+.3f} | "
            f"{m['se']:.3f} | {m['shift'] / m['se']:+.1f} |" for d, m in meta.items()], "",
          f"Need a shift of at least 2 SE at 5%: **{'pass' if ok else 'FAIL'}**."]
    (out / "controls.md").write_text("\n".join(md) + "\n")
    got = {"pass": ok, "texts": res, "doses": meta}
    (out / "controls.json").write_text(json.dumps(got, indent=1) + "\n")
    print("\n".join(md))
    if not ok: (out / "t596.json").write_text(json.dumps({"verdict": "control-failed", "controls": got}, indent=1) + "\n")


def explain(out, pages, pool):
    """Exploratory, after the failed control: the planted pairs before and after keeping only one-offs."""
    base = T94.flat(pages["Voynich B"])
    res = {}
    for d in (.02, .05):
        lines, _, joins = plant(base, d)
        c, s = Counter(w for ln in lines for w in ln), cuts(lines)
        E = excess(space_pairs(lines), random.Random(596))
        kinds = {"all joins": joins, "joins that are one-offs": [(a, b) for a, b in joins if c[a + b] == 1 and a + b in s],
                 "other joins": [(a, b) for a, b in joins if not (c[a + b] == 1 and a + b in s)]}
        res[f"{d:.0%}"] = {k: {"n": len(v), "excess": excess(at_cut(v), random.Random(596)), "E": E} for k, v in kinds.items()}
    (out / "explain.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


def measure(out, pages, pool):
    ctl = json.loads((out / "controls.json").read_text())
    assert ctl["pass"]
    res = {n: r.get() for n, r in [(n, pool.apply_async(score, (T94.flat(p),))) for n, p in pages.items()]}
    groups = {f"Voynich {L}": [f"Voynich {L}"] for L in "AB"}
    for t, seeds in T94.SETS.items():
        for L in "AB": groups[f"{t} {L}"] = [f"{t} {L} {s}" for s in seeds]
    med = {g: {k: statistics.median(res[n][k] for n in ns) for k in res[ns[0]]} for g, ns in groups.items()}
    assert min(x["n"] for x in res.values()) >= 100
    far = {g: abs(x["D"]) > 3 * x["SE"] for g, x in med.items()}
    near = {g: abs(x["D"]) <= x["SE"] for g, x in med.items()}
    ms = [g for g in groups if not g.startswith("Voynich")]
    verdict = ("favored" if near["Voynich A"] and near["Voynich B"] and all(far[g] for g in ms)
               else "refuted" if far["Voynich A"] and far["Voynich B"] else "undecided")
    tables = {}
    for L in "AB":
        lines = T94.flat(pages[f"Voynich {L}"])
        tables[L] = {"cut": top(at_cut(v[0] for v in cuts(lines).values())), "space": top(space_pairs(lines))}
    (out / "t596.json").write_text(json.dumps({"verdict": verdict, "sets": med, "texts": res, "pairs": tables,
                                               "controls": ctl}, indent=1) + "\n")
    for g, x in med.items(): print(line(g, x), f"{x['E_at_n']:.3f} {x['multi']:.1%} {x['spaces']}")
    print(json.dumps(tables))
    print("verdict:", verdict)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    pages = T94.load(out)
    with multiprocessing.get_context("fork").Pool(2) as pool:
        {"controls": controls, "explain": explain, "measure": measure}[stage](out, pages, pool)
