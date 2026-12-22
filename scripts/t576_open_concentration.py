"""T576: T535's scribe with only the chart's r entry changed, one arm per table, and one arm with no y entry.
Plan: results/t576/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t576_open_concentration.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import collections, json, math, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t571_y_to_q as Y  # noqa: E402

V, E, M, N, U, F, S22 = Y.V, Y.E, Y.M, Y.N, Y.U, Y.F, Y.S22
R2, TABLES = Y.R2, Y.ARMS
ARMS, SEEDS, CONTROL = [f"r_{t}" for t in TABLES] + ["noy"], range(860, 865), ("r_beta1", "B", 610)
JOBS = [(arm, L, s) for L in "BA" for arm in ARMS for s in SEEDS]
SILENT = set()  # endings the chart has no entry for


def generate(job):
    arm, L, seed = job
    SILENT.clear()
    if arm == "noy": SILENT.add("y"); U.CHARTS[F.CHART] = dict(R2)
    else: U.CHARTS[F.CHART] = {**R2, "r": arm[2:]}
    return E.generate(("full", L, seed))[0]


def silence():
    """No entry: the scribe draws a card, and the reader weighs the tables by their card shares."""
    scribe, R = N.Scribe.__mro__[1], V.R
    table, readings = scribe.table, R.readings
    scribe.table = lambda self, c, state, letter: None if c in SILENT else table(self, c, state, letter)
    R.readings = lambda g, c, q: readings(g, c, 0 if c in SILENT else q)


def concentrations():
    """Per table, 1 - entropy of the first glyph over first-half and whole-word spellings, over ln of all first glyphs seen."""
    first = {t: collections.Counter(M.glyphs(s)[0] for c, s in M.BASE.items()
                                    if c.split("_")[0] in ("unigram", "prefix") and c.split("_")[1] == t) for t in TABLES}
    top = math.log(len(set().union(*first.values())))
    return {t: 1 + sum(v / c.total() * math.log(v / c.total()) for v in c.values()) / top for t, c in first.items()}


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    V.setup(); silence()
    Y.generate = generate
    OUT = Y.OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = HERE.parent / "results"
    conc = concentrations()
    q = {t: a / b for t, (a, b) in Y.q_shares().items()}
    assert [round(conc[t], 6) for t in TABLES] == [.329552, .360187, .434853, .339106, .427970, .427956] and R2["r"] == "beta1"
    res = json.loads((OUT / "t576.json").read_text()) if (OUT / "t576.json").exists() else {"runs": {}}
    res.update(r2=R2, concentration=conc, q_share=q, cell=E.CELL)

    def save(): (OUT / "t576.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict, flush=True); sys.exit()

    Y.say("## T576 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    T, truth = generate(CONTROL)
    same = [F.dump(T) == (RES / "t535/B_seed610.lines.jsonl").read_text(), S22.layout(T) == (RES / "t535/B_seed610.layout.json").read_text()]
    rec = Y.read(CONTROL, T, truth)
    res["control"] = {"reproduced": same, "reader": rec}
    Y.say(f"1. r_beta1 arm (r2) against T535 B seed 610: lines {'byte-identical' if same[0] else 'DIFFER'}, "
          f"layout {'byte-identical' if same[1] else 'DIFFERS'}.", f"2. Reader on that text: {rec:.2%} ({'pass' if rec >= .99 else 'FAIL'}).")
    if not (all(same) and rec >= .99): stop("control-failed")

    todo = [j for j in JOBS if "recovered" not in res["runs"].get(Y.key(j), {})]
    pool = multiprocessing.get_context("fork").Pool(2)
    for j, x in pool.imap_unordered(Y.write, todo, 1):
        res["runs"][Y.key(j)] = x; save(); print("wrote", Y.key(j), x, flush=True)
    pool.close(); pool.join()
    bad = sorted(k for k, x in res["runs"].items() if x.get("recovered", 0) < .99)
    low = min(x.get("recovered", 0) for x in res["runs"].values())
    Y.say("", f"Reader on the {len(JOBS)} arm texts: lowest {low:.2%}; under 99% or undecodable: {', '.join(bad) or 'none'}.")
    if bad: stop("control-failed")

    for L in "AB": Y.VOY[L] = V.voynich(L)
    res["voynich"] = Y.VOY
    pool = multiprocessing.get_context("fork").Pool(2)  # forked now so the workers hold VOY
    for j, x in pool.imap_unordered(Y.score, [j for j in JOBS if "gates" not in res["runs"][Y.key(j)]], 1):
        res["runs"][Y.key(j)].update(x); save()
        print("scored", Y.key(j), round(x["gates"]["edge"], 3), x["misses"], flush=True)
    pool.close(); pool.join()

    med = lambda arm, L: statistics.median(res["runs"][Y.key((arm, L, s))]["gates"]["edge"] for s in SEEDS)
    res["edge"] = {L: {a: med(a, L) for a in ARMS} for L in "BA"}
    r = {L: [res["edge"][L][f"r_{t}"] for t in TABLES] for L in "BA"}
    res["rho_conc"] = {L: Y.rho([conc[t] for t in TABLES], v) for L, v in r.items()}
    res["rho_q"] = {L: Y.rho([q[t] for t in TABLES], v) for L, v in r.items()}
    res["rho_conc_tied"] = {L: Y.rho([round(conc[t], 4) for t in TABLES], v) for L, v in r.items()}
    old = json.loads((RES / "t571/t571.json").read_text())["edge"]
    res["t571_y"] = {"edge": old, "rho_conc": {L: Y.rho([conc[t] for t in TABLES], [old[L][t] for t in TABLES]) for L in "BA"}}
    c, k = res["rho_conc"]["B"], res["rho_q"]["B"]
    print("rho conc", res["rho_conc"], "q", res["rho_q"], "tied", res["rho_conc_tied"], "t571", res["t571_y"]["rho_conc"], flush=True)
    stop("favored" if c >= .8 and c - k >= .2 - 1e-9 else "refuted" if c <= .2 else "undecided")
