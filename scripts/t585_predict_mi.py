"""T585: predict each chart's junction coupling from the tables, then write the new arms. Plan: results/t585/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t585_predict_mi.py REPO BIBLES WORK DL OUTDIR SLOTDL predict|run"""
import collections, json, math, multiprocessing, os, shutil, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t576_open_concentration as O  # noqa: E402

Y, V, E, M, N, U, F, S22 = O.Y, O.V, O.E, O.M, O.N, O.U, O.F, O.S22
R2, TABLES = Y.R2, O.TABLES
RES = HERE.parent / "results"
NEW = [f"{e}_{t}" for e in "nl" for t in TABLES]
SEEN = [f"{e}_{t}" for e in "yr" for t in TABLES]
SAME = {"l_beta1": "n_alpha"}  # both are r2, so the text is written once
SEEDS, CONTROL, Q = range(920, 925), ("n_alpha", "B", 610), .70
JOBS = ([(a, "B", s) for a in NEW if a not in SAME for s in SEEDS]
        + [(a, L, s) for a, L in (("r_gamma2", "B"), ("r_gamma2", "A"), ("n_alpha", "A")) for s in SEEDS])


def chart(arm):
    if arm == "r2": return dict(R2)
    entry, table = arm.split("_")
    return {**R2, entry: table}


def generate(job):
    arm, L, seed = job
    U.CHARTS[F.CHART] = chart(arm)
    return E.generate(("full", L, seed))[0]


def predictor():
    """MI(ending class; next spelling's first glyph) for a chart, from the table data, the deck and T535 B seed 610's endings."""
    first = {t: collections.Counter(M.glyphs(s)[0] for c, s in M.BASE.items()
                                    if c.split("_")[0] in ("unigram", "prefix") and c.split("_")[1] == t) for t in TABLES}
    share = {t: {g: v / c.total() for g, v in c.items()} for t, c in first.items()}
    V.R.use(2); cards = dict(N.cipher.CARD_WEIGHTS[False])
    w = {t: k / sum(cards.values()) for t, k in cards.items()}
    lines = [json.loads(x) for x in (RES / "t535/B_seed610.lines.jsonl").read_text().splitlines()]
    ends = collections.Counter(N.cls(a[-1]) for ln in lines for a in ln[:-1])
    glyphs = sorted(set().union(*share.values()))
    deck = {g: sum(w[t] * share[t].get(g, 0) for t in TABLES) for g in glyphs}

    def mi(ch):
        pc = {c: n / ends.total() for c, n in ends.items()}
        cond = {c: {g: Q * share[ch[c]].get(g, 0) + (1 - Q) * deck[g] for g in glyphs} for c in pc}
        marg = {g: sum(pc[c] * cond[c][g] for c in pc) for g in glyphs}
        return sum(pc[c] * p * math.log2(p / marg[g]) for c in pc for g, p in cond[c].items() if p)

    return mi, {"cards": cards, "ending_classes": dict(ends), "first_glyphs": {t: dict(first[t]) for t in TABLES}}


def predict():
    mi, inputs = predictor()
    out = {"q": Q, **inputs, "mi": {a: mi(chart(a)) for a in NEW + SEEN + ["r2"]}}
    (OUT / "predict.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


def run():
    Y.generate = generate
    res = json.loads((OUT / "t585.json").read_text()) if (OUT / "t585.json").exists() else {"runs": {}}
    res.update(r2=R2, cell=E.CELL, predicted=json.loads((OUT / "predict.json").read_text())["mi"])

    def save(): (OUT / "t585.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict, flush=True); sys.exit()

    Y.say("## T585 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    T, truth = generate(CONTROL)
    same = [F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
    rec = Y.read(CONTROL, T, truth)
    res["control"] = {"reproduced": same, "reader": rec}
    Y.say(f"1. r2 arm against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
          f"layout {'byte-identical' if same[1] else 'DIFFERS'}.", f"2. Reader on that text: {rec:.2%} ({'pass' if rec >= .99 else 'FAIL'}).")
    if not (all(same) and rec >= .99): stop("control-failed")

    todo = [j for j in JOBS if "recovered" not in res["runs"].get(Y.key(j), {})]
    pool = multiprocessing.get_context("fork").Pool(2)
    for j, x in pool.imap_unordered(Y.write, todo, 1):
        res["runs"][Y.key(j)] = x; save(); print("wrote", Y.key(j), x, flush=True)
    pool.close(); pool.join()
    bad = sorted(Y.key(j) for j in JOBS if res["runs"][Y.key(j)].get("recovered", 0) < .99)
    low = min(res["runs"][Y.key(j)].get("recovered", 0) for j in JOBS)
    Y.say("", f"Reader on the {len(JOBS)} texts written: lowest {low:.2%}; under 99% or undecodable: {', '.join(bad) or 'none'}.")
    if bad: stop("control-failed")

    for L in "AB": Y.VOY[L] = V.voynich(L)
    res["voynich"] = Y.VOY
    pool = multiprocessing.get_context("fork").Pool(2)  # forked now so the workers hold VOY
    for j, x in pool.imap_unordered(Y.score, [j for j in JOBS if "gates" not in res["runs"][Y.key(j)]], 1):
        res["runs"][Y.key(j)].update(x); save()
        print("scored", Y.key(j), round(x["gates"]["edge"], 3), x["misses"], flush=True)
    pool.close(); pool.join()

    for arm, other in SAME.items():
        for s in SEEDS:
            for kind in ("lines.jsonl", "layout.json"): shutil.copy(OUT / f"{other}_B_seed{s}.{kind}", OUT / f"{arm}_B_seed{s}.{kind}")
            res["runs"][Y.key((arm, "B", s))] = res["runs"][Y.key((other, "B", s))]

    med = lambda arm, L="B": statistics.median(res["runs"][Y.key((arm, L, s))]["gates"]["edge"] for s in SEEDS)
    edge = {a: med(a) for a in NEW}
    edge.update({f"y_{t}": v for t, v in json.loads((RES / "t571/t571.json").read_text())["edge"]["B"].items()})
    old = json.loads((RES / "t576/t576.json").read_text())["edge"]["B"]
    edge.update({a: old[a] for a in SEEN if a.startswith("r_")})
    res["edge_B"] = edge
    res["edge_exploratory"] = {f"r_gamma2_{L}": med("r_gamma2", L) for L in "BA"} | {"r2_A": med("n_alpha", "A")}
    rho = lambda arms: Y.rho([round(res["predicted"][a], 12) for a in arms], [edge[a] for a in arms])
    res["rho"] = {"new": rho(NEW), "new_distinct": rho([a for a in NEW if a not in SAME]), "seen": rho(SEEN),
                  "y": rho(SEEN[:6]), "r": rho(SEEN[6:]), "all": rho(NEW + SEEN)}
    res["median_misses"] = {f"r_gamma2_{L}": statistics.median(len(res["runs"][Y.key(("r_gamma2", L, s))]["misses"]) for s in SEEDS)
                            for L in "BA"}
    print("rho", res["rho"], "misses", res["median_misses"], flush=True)
    r = res["rho"]["new"]
    stop("favored" if r >= .8 else "refuted" if r <= .3 else "undecided")


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    V.setup()
    OUT = Y.OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True)
    {"predict": predict, "run": run}[sys.argv[7]]()
