"""T782 (exploratory). Do herbal pages of the same plant share words? Plan: results/t782/plan.md.

Usage: t782_plant.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [READING,...] [--mutate=NAME]
READING is ZL3b or IT2a. Units: herbal pages (header $I=H, 40 or more paragraph words) grouped by the plant named in ZL's Plant ID
notes; pairs inside a group at least 4 herbal pages apart. Statistic: mean over pairs of shared tokens over the shorter page's
tokens. Null: the same statistic for control groups drawn from pages in no group, page by page, with the same A or B and the same
spacing within 30%.
"""
import bisect
import json
import random
import re
import statistics
import sys
import tempfile
from collections import Counter
from pathlib import Path

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
from t328_gap_junction import lines  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED = 782
NULL = 10000
TRIALS = 20
HITS = 15 if MUTATE == "lowgate" else 16
FALSE_MAX = 2
GATE_X = 0.03
XS = (0.01, 0.02, 0.03, 0.04, 0.05)
ALPHA = {"ZL3b": 0.0125, "IT2a": 0.05}
MIN_WORDS = 40
MIN_DIST = 1 if MUTATE == "adjacent" else 4
TOL = 0.6 if MUTATE == "wide" else 0.3
TOPN = 30
READINGS = ("ZL3b", "IT2a")
GROUPS = {
    "scabiosa": ["f10r", "f33v", "f34r"],
    "silene": ["f8v", "f11r"],
    "thistle": ["f40v", "f41r", "f54r"],
    "primula": ["f39v", "f40r"],
    "boragine": ["f30v", "f46v", "f56r"],
    "tamus": ["f17v", "f49r"],
    "herba paris": ["f5r", "f15v"],
    "crassulatea": ["f3r", "f13v"],
    "arum": ["f27r", "f28r", "f42r"],
    "artichoke": ["f40v", "f50r"],
}
HEADER = re.compile(r"<(f\d+[rv]\d?)>\s.*\$I=(\w)")


def read(path):
    ill = {}
    for raw in open(path, encoding="utf-8"):
        h = HEADER.match(raw)
        if h:
            ill[h[1]] = h[2]
    words, lang, order = {}, {}, []
    for lg, pg, ws, _g, _s, _e in lines(path):
        if pg not in lang:
            lang[pg] = lg
            order.append(pg)
            words[pg] = []
        words[pg] += ["".join(w) for w in ws]
    pages = [p for p in order if ill.get(p) == "H" and len(words[p]) >= MIN_WORDS]
    return {"pages": pages, "lang": {p: lang[p] for p in pages}, "words": {p: words[p] for p in pages}}


def make_pairs(C, groups=None):
    idx = {p: i for i, p in enumerate(C["pages"])}
    out = []
    for g, ps in (groups or GROUPS).items():
        ps = sorted((p for p in ps if p in idx), key=idx.get)
        pr = [(a, b) for i, a in enumerate(ps) for b in ps[i + 1:] if idx[b] - idx[a] >= MIN_DIST]
        if pr:
            out.append((g, sorted({p for ab in pr for p in ab}, key=idx.get), pr))
    return idx, out


def tab(words, drop=frozenset()):
    out = {}
    for p, ws in words.items():
        kept = [w for w in ws if w not in drop]
        out[p] = (Counter(kept), len(kept))
    return out


def frac(ta, tb):
    (ca, na), (cb, nb) = ta, tb
    if len(ca) > len(cb):
        ca, cb = cb, ca
    sh = sum(min(c, cb.get(w, 0)) for w, c in ca.items())
    d = max(na, nb) if MUTATE == "longer" else min(na, nb)
    return sh / d if d else 0.0


def pool_for(C, groups):
    allgroup = {p for ps in GROUPS.values() for p in ps}
    free = [p for p in C["pages"] if MUTATE == "groupctl" or p not in allgroup]
    if MUTATE == "nolang":
        return lambda lg: free
    by = {}
    for p in free:
        by.setdefault(C["lang"][p], []).append(p)
    return lambda lg: by.get(lg, [])


def draw_group(rng, C, idx, pool, ps, pr):
    for _ in range(500):
        asg, ok = {}, True
        for p in ps:
            cons = [(a, idx[p] - idx[a]) for a, b in pr if b == p]
            used = set(asg.values())
            c = [x for x in pool(C["lang"][p]) if x not in used and all(
                MIN_DIST <= abs(idx[x] - idx[asg[a]]) and abs(abs(idx[x] - idx[asg[a]]) - d) <= TOL * d + 1e-9 for a, d in cons)]
            if not c:
                ok = False
                break
            asg[p] = rng.choice(c)
        if ok:
            return asg
    raise RuntimeError("no control group for " + ",".join(ps))


def null_matrix(C, groups, idx, N, rng, T):
    pool = pool_for(C, groups)
    cache, rows = {}, []

    def f(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in cache:
            cache[k] = frac(T[a], T[b])
        return cache[k]

    for _ in range(N):
        row = []
        for _g, ps, pr in groups:
            asg = draw_group(rng, C, idx, pool, ps, pr)
            row += [f(asg[a], asg[b]) for a, b in pr]
        rows.append(row)
    return rows


def flat(groups):
    return [(g, a, b) for g, _ps, pr in groups for a, b in pr]


def mean(v):
    return sum(v) / len(v)


def pval(obs, srt):
    n = len(srt)
    ge = n - bisect.bisect_left(srt, obs - 1e-12)
    return ge / n if MUTATE == "sloppyp" else (1 + ge) / (1 + n)


def plant(C, groups, x, rng):
    w = {p: list(C["words"][p]) for _g, ps, _pr in groups for p in ps}
    for _g, _ps, pr in groups:
        for a, b in pr:
            k = round(x * len(w[b]))
            for i in rng.sample(range(len(w[b])), k):
                w[b][i] = rng.choice(C["words"][a])
    return w


def planted_stat(C, groups, x, rng, T):
    w = plant(C, groups, x, rng)
    tp = dict(T)
    tp.update(tab(w))
    return mean([frac(tp[a], tp[b]) for _g, a, b in flat(groups)])


def gate_one(C, name, groups, idx, null_rows, T, alpha):
    srt = sorted(mean(r) for r in null_rows)
    rates = {}
    for x in XS:
        hits = 0
        for i in range(TRIALS):
            rng = random.Random(f"{SEED}-plant-{x}-{i}")
            hits += pval(planted_stat(C, groups, x, rng, T), srt) <= alpha
        rates[str(x)] = hits
    pool = pool_for(C, groups)
    false = 0
    for i in range(TRIALS):
        rng = random.Random(f"{SEED}-false-{i}")
        row = []
        for _g, ps, pr in groups:
            asg = draw_group(rng, C, idx, pool, ps, pr)
            row += [frac(T[asg[a]], T[asg[b]]) for a, b in pr]
        false += pval(mean(row), srt) <= alpha
    ok_a = rates[str(GATE_X)] >= HITS
    ok_b = false <= FALSE_MAX
    return {"reading": name, "groups": len(groups), "pairs": len(flat(groups)), "null_n": len(null_rows),
            "null_mean": statistics.fmean(srt), "null_sd": statistics.pstdev(srt), "alpha": alpha, "plant_hits": rates,
            "false_hits": false, "gate_a": ok_a, "gate_b": ok_b, "testable": ok_a and ok_b}


def setup(dl, name):
    C = read(Path(dl) / "ivtff" / f"{name}-n.txt")
    idx, groups = make_pairs(C)
    return C, idx, groups


def run_gate(dl, out, names):
    for name in names:
        C, idx, groups = setup(dl, name)
        T = tab(C["words"])
        rows = null_matrix(C, groups, idx, NULL, random.Random(SEED), T)
        g = gate_one(C, name, groups, idx, rows, T, ALPHA[name])
        (out / f"gate_{name}.json").write_text(json.dumps(g, indent=1))
        print(name, {k: g[k] for k in ("groups", "pairs", "null_mean", "null_sd", "plant_hits", "false_hits", "gate_a", "gate_b",
                                       "testable")})


def run_fa(dl, out, names, n=400):
    for name in names:
        C, idx, groups = setup(dl, name)
        T = tab(C["words"])
        srt = sorted(mean(r) for r in null_matrix(C, groups, idx, NULL, random.Random(SEED), T))
        pool = pool_for(C, groups)
        rng = random.Random(f"{SEED}-fa")
        hits = 0
        for _ in range(n):
            row = []
            for _g, ps, pr in groups:
                asg = draw_group(rng, C, idx, pool, ps, pr)
                row += [frac(T[asg[a]], T[asg[b]]) for a, b in pr]
            hits += pval(mean(row), srt) <= ALPHA[name]
        res = {"reading": name, "pages": len(C["pages"]), "sets": n, "called": hits, "alpha": ALPHA[name]}
        (out / f"fa_{name}.json").write_text(json.dumps(res))
        print(res)


def split_rows(rows, groups):
    cols, k = {}, 0
    for g, _ps, pr in groups:
        cols[g] = list(range(k, k + len(pr)))
        k += len(pr)
    return cols


def block(rows, obs, cols):
    nv = sorted(mean([r[c] for c in cols]) for r in rows)
    o = mean([obs[c] for c in cols])
    return {"pairs": len(cols), "obs": o, "null_mean": statistics.fmean(nv), "p": pval(o, nv),
            "lo": nv[int(0.025 * len(nv))], "hi": nv[int(0.975 * len(nv)) - 1]}


def score_one(C, idx, groups, drop, name):
    T = tab(C["words"], drop)
    rows = null_matrix(C, groups, idx, NULL, random.Random(SEED), T)
    fl = flat(groups)
    obs = [frac(T[a], T[b]) for _g, a, b in fl]
    allc = list(range(len(fl)))
    cols = split_rows(rows, groups)
    res = {"all": block(rows, obs, allc), "groups": {g: block(rows, obs, c) for g, c in cols.items()},
           "logo": {g: block(rows, obs, [i for i in allc if i not in set(c)]) for g, c in cols.items() if len(cols) > 1},
           "pairs": [{"group": g, "a": a, "b": b, "la": C["lang"][a], "lb": C["lang"][b], "dist": idx[b] - idx[a],
                      "na": T[a][1], "nb": T[b][1], "frac": o, "null": statistics.fmean([r[i] for r in rows])}
                     for i, ((g, a, b), o) in enumerate(zip(fl, obs))]}
    return res


def run_score(dl, out, names):
    for name in names:
        C, idx, groups = setup(dl, name)
        top = Counter(w for p in C["pages"] for w in C["words"][p]).most_common(TOPN)
        gate = json.loads((out / f"gate_{name}.json").read_text())
        res = {"reading": name, "pages": len(C["pages"]), "gate_testable": gate["testable"], "alpha": ALPHA[name],
               "tokens": score_one(C, idx, groups, frozenset(), name),
               "content": score_one(C, idx, groups, frozenset(w for w, _ in top), name), "dropped": [w for w, _ in top]}
        adj = []
        T = tab(C["words"])
        for g, ps in GROUPS.items():
            ps = sorted((p for p in ps if p in idx), key=idx.get)
            for i, a in enumerate(ps):
                for b in ps[i + 1:]:
                    if idx[b] - idx[a] < MIN_DIST:
                        adj.append({"group": g, "a": a, "b": b, "dist": idx[b] - idx[a], "frac": frac(T[a], T[b])})
        res["adjacent"] = adj
        (out / f"score_{name}.json").write_text(json.dumps(res, indent=1))
        a = res["tokens"]["all"]
        print(name, "pairs", a["pairs"], "obs", round(a["obs"], 4), "null", round(a["null_mean"], 4), "p", round(a["p"], 4))


def fmt(v, n=3):
    return f"{v:+.{n}f}"


def run_report(out, names):
    md = ["# T782 tables\n"]
    gates = {n: json.loads((out / f"gate_{n}.json").read_text()) for n in names if (out / f"gate_{n}.json").exists()}
    if gates:
        md += ["## Gate: 20 copies each, plant = x% of the later page's words drawn from its partner\n",
               "| Reading | Groups | Pairs | Null mean | Null sd | Alpha | 1% | 2% | 3% (need 16) | 4% | 5% | Random sets called (limit 2) | Testable |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---:|"]
        for n, g in gates.items():
            r = g["plant_hits"]
            md.append(f"| {n} | {g['groups']} | {g['pairs']} | {g['null_mean']:.4f} | {g['null_sd']:.4f} | {g['alpha']} | {r['0.01']} | "
                      f"{r['0.02']} | {r['0.03']} | {r['0.04']} | {r['0.05']} | {g['false_hits']} | {'yes' if g['testable'] else 'no'} |")
    sc = {n: json.loads((out / f"score_{n}.json").read_text()) for n in names if (out / f"score_{n}.json").exists()}
    if not sc:
        (out / "tables.md").write_text("\n".join(md) + "\n")
        return
    md += ["\n## Shared tokens over the shorter page, pairs 4+ herbal pages apart\n",
           "| Reading | Pages | Pairs | Observed | Null mean | Null 95% | Excess | p | Needed p | Call |", "|---|---:|---:|---:|---:|---|---:|---:|---:|---|"]
    call = {}
    for n, s in sc.items():
        a = s["tokens"]["all"]
        call[n] = a["p"] <= s["alpha"]
        md.append(f"| {n} | {s['pages']} | {a['pairs']} | {a['obs']:.4f} | {a['null_mean']:.4f} | {a['lo']:.4f} to {a['hi']:.4f} | "
                  f"{fmt(a['obs'] - a['null_mean'], 4)} | {a['p']:.4f} | {s['alpha']} | {'passes' if call[n] else 'does not pass'} |")
    gok = all(g["testable"] for g in gates.values()) and len(gates) == len(names)
    zl = gates.get("ZL3b", {}).get("testable", False)
    overall = ("untestable" if not zl else "supported" if gok and all(call.values())
               else "refuted (sizes the gate sees)" if gok and not any(call.values()) else "undecided")
    md.append(f"\nOverall: **{overall}**.\n")
    for n, s in sc.items():
        md += [f"## {n}: by group (tokens)\n", "| Group | Pairs | Observed | Null mean | Null 95% | p | Without this group: observed | p |",
               "|---|---:|---:|---:|---|---:|---:|---:|"]
        for g, b in s["tokens"]["groups"].items():
            lo = s["tokens"]["logo"].get(g)
            md.append(f"| {g} | {b['pairs']} | {b['obs']:.4f} | {b['null_mean']:.4f} | {b['lo']:.4f} to {b['hi']:.4f} | {b['p']:.3f} | "
                      f"{('%.4f' % lo['obs']) if lo else ''} | {('%.3f' % lo['p']) if lo else ''} |")
        md += [f"\n## {n}: pairs\n", "| Group | Pages | Languages | Apart | Tokens | Shared share | Matched controls' mean |", "|---|---|---|---:|---|---:|---:|"]
        for p in s["tokens"]["pairs"]:
            md.append(f"| {p['group']} | {p['a']} {p['b']} | {p['la']}{p['lb']} | {p['dist']} | {p['na']} {p['nb']} | {p['frac']:.3f} | {p['null']:.3f} |")
        md += [f"\n## {n}: post hoc, the {TOPN} commonest herbal words dropped (no gate)\n",
               "| Pairs | Observed | Null mean | Null 95% | p |", "|---:|---:|---:|---|---:|"]
        c = s["content"]["all"]
        md.append(f"| {c['pairs']} | {c['obs']:.4f} | {c['null_mean']:.4f} | {c['lo']:.4f} to {c['hi']:.4f} | {c['p']:.4f} |")
        md.append(f"\nDropped: {' '.join(s['dropped'])}\n")
        if s["adjacent"]:
            md += [f"## {n}: post hoc, pairs under 4 pages apart (left out of the rule)\n", "| Group | Pages | Apart | Shared share |", "|---|---|---:|---:|"]
            md += [f"| {p['group']} | {p['a']} {p['b']} | {p['dist']} | {p['frac']:.3f} |" for p in s["adjacent"]]
    (out / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:14]))


SAMPLE = """<f1r>      <! $Q=A $P=A $I=H $L=A $H=1>
<f1r.1,@P0>      {BODY}
<f1v>      <! $Q=A $P=A $I=H $L=A $H=1>
<f1v.1,@P0>      {SHORT}
<f2r>      <! $Q=A $P=A $I=S $L=A $H=1>
<f2r.1,@P0>      {BODY}
<f3r>      <! $Q=A $P=A $I=H $H=1>
<f3r.1,@P0>      {BODY}
<f4r>      <! $Q=A $P=A $I=H $L=B $H=1>
<f4r.1,@P0>      {BODY}
"""


def fixture():
    rows = []
    assert (SEED, NULL, TRIALS, GATE_X, MIN_DIST, TOL, FALSE_MAX) == (782, 10000, 20, 0.03, 4, 0.3, 2), "constants differ"
    assert HITS == 16, "gate thresholds differ"
    body = ".".join(["daiin"] * 38) + ".ch[e:o]dy.{ck}hy.qokeedy.ol,aiin.s"
    short = ".".join(["daiin"] * 39)
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "x.txt"
        f.write_text(SAMPLE.replace("{BODY}", body).replace("{SHORT}", short))
        C = read(f)
    assert C["pages"] == ["f1r", "f4r"], f"pages differ: {C['pages']}"
    assert C["lang"] == {"f1r": "A", "f4r": "B"}, "languages differ"
    assert C["words"]["f1r"][38:42] == ["chedy", "ckhy", "qokeedy", "ol"], f"words differ: {C['words']['f1r'][38:42]}"
    assert len(C["words"]["f1r"]) == 44, "word count differs"

    pages = [f"p{i:02d}" for i in range(60)]
    rng = random.Random(1)
    vocab = [f"w{i}" for i in range(150)]
    wts = [1 / (i + 3) for i in range(150)]
    D = {"pages": pages, "lang": {p: "AB"[(i // 7) % 2] for i, p in enumerate(pages)},
         "words": {p: rng.choices(vocab, wts, k=60) for p in pages}}
    gr = {"g1": ["p03", "p04", "p20"], "g2": ["p10", "p31"], "g3": ["p40", "p41"], "g4": ["p08", "p50", "p52"]}
    global GROUPS
    saved, GROUPS = GROUPS, gr
    try:
        idx, groups = make_pairs(D, gr)
        got = {g: pr for g, _ps, pr in groups}
        want = {"g1": [("p03", "p20"), ("p04", "p20")], "g2": [("p10", "p31")], "g4": [("p08", "p50"), ("p08", "p52")]}
        if MUTATE == "adjacent":
            want = {"g1": [("p03", "p04"), ("p03", "p20"), ("p04", "p20")], "g2": [("p10", "p31")], "g3": [("p40", "p41")],
                    "g4": [("p08", "p50"), ("p08", "p52"), ("p50", "p52")]}
        assert got == want, f"pairs differ: {got}"
        assert [g for g, _p, _r in groups] == list(want), "group order differs"

        a, b = (Counter("x x y z z z".split()), 6), (Counter("x z z z z w w".split()), 7)
        assert abs(frac(a, b) - (1 + 3) / 6) < 1e-12, f"shared share differs: {frac(a, b)}"
        assert frac(a, b) == frac(b, a), "shared share is not symmetric"

        T = tab(D["words"])
        nrng = random.Random(5)
        pool = pool_for(D, groups)
        members = {p for ps in gr.values() for p in ps}
        for _ in range(300):
            for _g, ps, pr in groups:
                asg = draw_group(nrng, D, idx, pool, ps, pr)
                assert len(set(asg.values())) == len(asg), "control pages repeat inside a group"
                for p in ps:
                    assert asg[p] not in members, "control page is a group page"
                    assert D["lang"][asg[p]] == D["lang"][p], "control language differs"
                for x, y in pr:
                    d = idx[y] - idx[x]
                    dc = abs(idx[asg[y]] - idx[asg[x]])
                    assert abs(dc - d) <= TOL * d + 1e-9 and dc >= MIN_DIST, f"control spacing differs: {d} vs {dc}"
        rows_n = null_matrix(D, groups, idx, 400, random.Random(6), T)
        assert all(len(r) == len(flat(groups)) for r in rows_n), "null row length differs"

        w = plant(D, groups, 0.2, random.Random(7))
        for _g, _ps, pr in groups:
            for x, y in pr:
                assert sum(u != v for u, v in zip(w[y], D["words"][y])) <= round(0.2 * 60) * len(pr), "plant changed too many words"
        assert w["p20"] != D["words"]["p20"] and w["p03"] == D["words"]["p03"], "plant changed the earlier page"
        assert all(len(w[p]) == 60 for p in w), "plant changed a length"

        srt = list(range(1, 11))
        assert pval(10, srt) == 2 / 11, f"p differs: {pval(10, srt)}"
        assert pval(11, srt) == 1 / 11, f"p of a new maximum differs: {pval(11, srt)}"

        hit = sum(pval(planted_stat(D, groups, 0.5, random.Random(f"h{i}"), T), sorted(mean(r) for r in rows_n)) <= 0.0125
                  for i in range(20))
        assert hit >= 16, f"strong plant found only {hit} of 20"
        g0 = gate_one(D, "ZL3b", groups, idx, rows_n, T, 0.05)
        assert g0["plant_hits"]["0.01"] <= 20 and g0["false_hits"] <= 20, "gate output differs"
        none = sum(pval(planted_stat(D, groups, 0.0, random.Random(f"n{i}"), T), sorted(mean(r) for r in rows_n)) <= 0.0125
                   for i in range(20))
        assert none <= FALSE_MAX, f"no plant called {none} of 20"
    finally:
        GROUPS = saved
    rows.append("fixture ok")
    print("\n".join(rows))


if __name__ == "__main__":
    DL, OUT = Path(ARGS[4]), Path(ARGS[5])
    phase = ARGS[6]
    names = next((a.split(",") for a in ARGS[7:] if not a.startswith("--")), list(READINGS))
    OUT.mkdir(parents=True, exist_ok=True)
    {"fixture": lambda: fixture(), "gate": lambda: run_gate(DL, OUT, names), "score": lambda: run_score(DL, OUT, names), "fa": lambda: run_fa(DL, OUT, names),
     "report": lambda: run_report(OUT, names)}[phase]()
