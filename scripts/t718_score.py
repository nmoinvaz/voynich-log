"""T718 score phase: observed cells through T389's functions, reproduction against T689, calls, exploratory. Plan: results/t718/plan.md.
Usage: t718_score.py REPO BIBLES SCRIPTS DL OUTDIR PHASE READING     PHASE: observed | explore
Refuses to run unless plan.sha256 matches plan.md and every gate file of the reading exists."""
import hashlib, json, random, statistics, sys
from pathlib import Path
ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t718_common as C  # noqa: E402
import t718_gate as G  # noqa: E402
sys.argv = ARGS
H = C.H

T689 = HERE.parent / "results" / "t689"
CELLS = [("1", "1", "A"), ("2", "2", "B"), ("3", "3", "B"), ("5", "5", "B"), ("3A", "3", "A")]
SCORED = ("1", "2", "3")


def need_gate(out, reading):
    f = out / "plan.sha256"
    if f.read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    miss = [f"{c}/{i}" for c in ("1", "2", "3", "5", "3A") for i in "13" if not (out / f"gate_{reading}_{c}_{i}.json").exists()]
    if miss:
        raise SystemExit(f"gate files missing: {miss}")


def observed(B, out, reading):
    t689 = json.loads((T689 / f"score_{reading}.json").read_text()); res, bad = {}, []
    for cell, hand, lang in CELLS:
        S, PP = C.hand_cut(B, hand, lang); r = H.run_items(S, PP); key = f"{hand}/{lang}"; w = t689[key]["items"]
        for k in ("gain", "best_v"):
            if abs(r["1"][k] - w["1"][k]) > 1e-9: bad.append((key, "1", k, r["1"][k], w["1"][k]))
        if list(r["1"]["best"]) != list(w["1"]["best"]): bad.append((key, "1", "best", r["1"]["best"], w["1"]["best"]))
        for k in ("f_given_rest", "rest_given_f"):
            if abs(r["3"][k] - w["3"][k]) > 1e-9: bad.append((key, "3", k, r["3"][k], w["3"][k]))
        res[cell] = dict(hand=hand, lang=lang, adjacent=H.nadj(S), words=H.nwords(S), v1=r["1"]["gain"], best=r["1"]["best"], best_v=r["1"]["best_v"],
                         t219=bool(r["1"]["t219"]), t225=bool(r["1"]["t225"]), pos1=bool(r["1"]["positive"]),
                         v3=r["3"]["f_given_rest"], rf=r["3"]["rest_given_f"], pos3=bool(r["3"]["positive"]))
        print(reading, cell, {k: res[cell][k] for k in ("v1", "v3", "rf", "pos1", "pos3")}, flush=True)
    (out / f"repro_hands_{reading}.json").write_text(json.dumps(dict(ok=not bad, bad=bad), indent=1, default=str))
    if bad: raise SystemExit(f"{reading}: per-hand values differ from T689's: {bad}")
    calls = {}
    for item in "13":
        pres, testable = {}, {}
        for cell in SCORED:
            g = json.loads((out / f"gate_{reading}_{cell}_{item}.json").read_text()); v = res[cell]["v" + item]
            res[cell]["bar" + item], res[cell]["detected" + item], res[cell]["gate" + item] = g["bar"], g["detected"], bool(g["gate"])
            res[cell]["present" + item] = v > g["bar"]
            if g["gate"]: testable[cell] = v > g["bar"]
        for cell in ("5", "3A"):
            g = json.loads((out / f"gate_{reading}_{cell}_{item}.json").read_text())
            res[cell]["bar" + item] = g["bar"]; res[cell]["present" + item] = res[cell]["v" + item] > g["bar"]
        pos = [c for c, v in testable.items() if v]
        calls[item] = ("untestable" if len(testable) < 2 else "shared" if len(pos) == len(testable) else "one hand's" if len(pos) == 1 else "mixed")
    (out / f"score_{reading}.json").write_text(json.dumps(dict(cells=res, calls=calls), indent=1, default=str))
    print(reading, "calls", calls, flush=True)


def rank_fraction(v, draws):
    return sum(d >= v for d in draws) / len(draws)


def explore(B, out, reading):
    r689 = {}
    pages = H.pages_of(B, "2", "B"); M = {p for p in pages if B["hdr"][p].get("Q") == "M"}; rest = pages - M
    row = dict(m_pages=len(M), rest_pages=len(rest))
    gates = {i: json.loads((out / f"gate_{reading}_2_{i}.json").read_text()) for i in "13"}
    # 1. hand 2 without quire M: against hand 2's scaled bar and against 20 bases of the trimmed text
    S, PP = H.cut(B, "B", rest); ids = [p for p in B["ids"]["B"] if p in rest]
    v = dict(v1=C.value1(S)["gain"], v3=C.value3(PP)["f"])
    n1 = [C.value1(C.base_S(S, ids, G.NEG + i))["gain"] for i in range(G.NRUN)]
    n3 = [C.value3(C.base_P(PP, G.NEG + i))["f"] for i in range(G.NRUN)]
    row["without_M"] = dict(words=H.nwords(S), adjacent=H.nadj(S), v1=v["v1"], v3=v["v3"], bar1_hand2=gates["1"]["bar"], bar3_hand2=gates["3"]["bar"],
                            bar1_own=G.percentile95(n1), bar3_own=G.percentile95(n3))
    # 2. quire M against size-matched draws of hand 3's B pages
    SM, PM = H.cut(B, "B", M); wm = H.nwords(SM); vm = dict(v1=C.value1(SM)["gain"], v3=C.value3(PM)["f"])
    pool = sorted(H.pages_of(B, "3", "B")); wc = {p: H.nwords(H.cut(B, "B", {p})[0]) for p in pool}; rng = random.Random(718); d1, d3, sizes = [], [], []
    for _ in range(20):
        order = pool[:]; rng.shuffle(order); pick, n = set(), 0
        for p in order:
            if n >= wm: break
            pick.add(p); n += wc[p]
        s, pp = H.cut(B, "B", pick); d1.append(C.value1(s)["gain"]); d3.append(C.value3(pp)["f"]); sizes.append(n)
    row["M"] = dict(words=wm, adjacent=H.nadj(SM), v1=vm["v1"], v3=vm["v3"], draws1=d1, draws3=d3, draw_words=sizes,
                    frac_draws_ge1=rank_fraction(vm["v1"], d1), frac_draws_ge3=rank_fraction(vm["v3"], d3),
                    median1=statistics.median(d1), median3=statistics.median(d3))
    print(reading, json.dumps(row, default=str)[:2000], flush=True)
    (out / f"explore_{reading}.json").write_text(json.dumps(row, indent=1, default=str))


if __name__ == "__main__":
    repo, out = ARGS[1], Path(ARGS[5]); phase, reading = ARGS[6:8]
    C.P.setup(ARGS[1], ARGS[2], ARGS[4]); need_gate(out, reading)
    B = C.load(repo, reading)
    {"observed": observed, "explore": explore}[phase](B, out, reading)
