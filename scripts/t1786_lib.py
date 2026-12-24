"""T1784 reused by import, plus the 200-family vocabulary check; see results/t1786/plan.md."""
import json, math, random, struct, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1784_lib as L  # noqa: E402
from t1784_lib import A, T  # noqa: E402

OUT = L.ROOT / "results/t1786"
CUT = 200
SEEDS = (4, 5, 6)
VARIANTS = ("refit", "same_key")


def params():
    win = json.loads((L.OUT / "tune.json").read_text())["winner"]
    p = (win["lambda"], win["moves"], win["t0"], win["t1"])
    assert p == (1, 20_000_000, 30, 1)
    return p


def stdin_for(model, lines, p, seed, n, moves=None):
    """T1784's solver input with the n commonest families keyed."""
    fams = T.families(lines)[:n]
    assert len(fams) == n and n % 2 == 0
    ids = {w: k for k, w in enumerate(fams)}
    toks = []
    for _, l in lines:
        if toks: toks.append(-1)
        toks += [ids.get(w, -1) for w in l]
    pairs, ptot = n // 2, sum(toks.count(2 * i) for i in range(n // 2))
    assert min(toks.count(2 * i) for i in range(pairs)) / ptot > L.STEP + 2e-6, "a family is too rare for the start table"
    cells = ["0"] * (A * A)
    for i in range(pairs): cells[2 * i * A + 2 * i + 1] = repr(1 + (pairs - i) * L.STEP)
    lam, n_moves, t0, t1 = p
    head = ["solve", A, lam, n_moves if moves is None else moves, 1, seed, 0, t0, t1, 0, 2, model.lpfile, len(toks)]
    groups = [pairs] + [f"2 {2 * i} {2 * i + 1}" for i in range(pairs)]
    body = [repr(x) for x in model.q] + toks + [-1] * len(toks) + groups + cells
    return fams, " ".join(map(str, head + body + [0, 0]))


def solve_cut(model, lines, p, seed):
    fams, text = stdin_for(model, lines, p, seed, CUT, moves=0)
    assert L.call(text)[1] == list(range(CUT)), "the solver did not start from the rank key"
    fams, text = stdin_for(model, lines, p, seed, CUT)
    per, k = L.call(text)
    assert len(k) == len(fams)
    key = dict(zip(fams, k))
    s = L.terms(model, lines, key)
    assert abs(math.fsum(s) / len(s) - per) < 1e-8
    return {"key": key, "obj": L.objective(model, lines, p, key)}


def submit_cut(solver, model, lines, p):
    out = []
    for r in range(L.RESTARTS):
        tag = ("cut", model.lang, tuple(p), 1777 + r, tuple(tuple(l) for _, l in lines))
        if tag not in solver.seen: solver.seen[tag] = solver.pool.submit(solve_cut, model, lines, p, 1777 + r)
        out.append(solver.seen[tag])
    return out


def cut_report(model, fit, test, results):
    """H over the pairs among the 200 commonest families of the fitted lines."""
    rank = {w: k for k, w in enumerate(T.families(fit)[:CUT])}
    base = L.terms(model, test, rank)
    gains = []
    for r in results:
        s = L.terms(model, test, {w: x for w, x in r["key"].items() if w in rank})
        assert len(s) == len(base)
        gains.append(math.fsum(s) / len(s) - math.fsum(base) / len(base))
    return {"keyed": sum(w in rank for _, l in test for w in l) / T.ntok(test), "H": gains[L.best(results)],
            "H_restarts": gains, "spread": max(gains) - min(gains)}


def margins(rep):
    out = {}
    for x in L.COMPARATORS:
        v = rep["V-T" if x == "Timm" else "V"]
        d, spread = v["H"] - rep[x]["H"], max(v["spread"], rep[x]["spread"])
        out[x] = {"d": d, "spread": spread, "above": d > 0, "beats": d > spread}
    return out


def compare(solver, model, lines, p, shuffle_seed):
    """T1784's comparison, with the vocabulary check added under "cut"."""
    jobs, finish = L.compare(solver, model, lines, p, shuffle_seed)
    cut = {name: submit_cut(solver, model, t.fit, p) for name, t in jobs.items()}

    def done():
        res = finish()
        res["cut"] = {}
        for variant in VARIANTS:
            rep = {name: cut_report(model, t.fit, t.test,
                                    [j.result() for j in (cut[name] if variant == "refit" else t.jobs)])
                   for name, t in jobs.items()}
            m = margins(rep)
            res["cut"][variant] = {"texts": rep, "margins": m, "beats_all": all(x["beats"] for x in m.values())}
        return res

    return done


def tables(res):
    """T1784's tables, then the vocabulary check."""
    refit, same = res["cut"]["refit"], res["cut"]["same_key"]
    md = L.tables(res)
    md += ["", "Vocabulary check (not deciding):", "",
           "| text | keyed, 300 | H, 300 | keyed, 200 | H, 200 refit | spread | H, 200 same key | spread |",
           "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, r in res["texts"].items():
        a, b = refit["texts"][name], same["texts"][name]
        md.append(f"| {name} | {r['keyed']:.0%} | {r['H']:+.4f} | {a['keyed']:.0%} | {a['H']:+.4f} | {a['spread']:.4f} | "
                  f"{b['H']:+.4f} | {b['spread']:.4f} |")
    md += ["", "| compared with | margin, 300 | spread | margin, 200 refit | spread | margin, 200 same key | spread |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for x, m in res["margins"].items():
        a, b = refit["margins"][x], same["margins"][x]
        md.append(f"| {x} | {m['d']:+.4f} | {m['spread']:.4f} | {a['d']:+.4f} | {a['spread']:.4f} | {b['d']:+.4f} | "
                  f"{b['spread']:.4f} |")
    return md


def self_test(solver):
    """T1784's self-test, and the same solver input as T1784 at 300 families."""
    L.self_test(solver)
    rng = random.Random(1786)
    words, weights = [f"w{k}" for k in range(600)], [1 / (k + 1) for k in range(600)]
    lines = [("f1r", rng.choices(words, weights, k=10)) for _ in range(1500)]
    model = type("M", (), {})()
    model.q = [1 / A] * A
    model.lpfile = Path(solver.tmp.name) / "test1786.lp"
    model.lpfile.write_bytes(struct.pack(f"<{A * A}d", *([math.log(1 / A)] * (A * A))))
    assert stdin_for(model, lines, (1, 5, 3, .3), 1777, A) == L.stdin_for(model, lines, (1, 5, 3, .3), 1777)
    assert L.call(stdin_for(model, lines, (1, 0, 3, .3), 1777, CUT, moves=0)[1])[1] == list(range(CUT))
