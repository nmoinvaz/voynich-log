"""T805: is B's cross-page excess of three-word strings carried by a few strings or many? Plan: results/t805/plan.md.
Usage: t805_strings.py IVTFF_DIR OUTDIR PHASE [READING]    PHASE: selftest | time | calibrate | gate | placebo | score    READING: ZL3b | IT2a
calibrate writes calib_READING.json (concentrated rate, spread count). gate writes gate_READING.json. placebo pours T795's Timm texts
into the B layout and reads A, writing placebo_READING.json. None of them computes the observed B statistic.
time runs the null bases once and prints the seconds, writing nothing.
score refuses unless plan.sha256 matches plan.md and every calib, gate and placebo file exists, and stops before any observed B
statistic when a gate or a placebo failed."""
import collections, hashlib, json, random, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t790_phrase as P  # noqa: E402
import t795_timm as T  # noqa: E402

SEED, CALSEED, NBASE, NPLANT, NEED, KCONC, NCAL, MAXTIMM = 805, 8050, 1000, 20, 16, 3, 10, 3
TARGET = {"ZL3b": 24, "IT2a": 15}
KEYS = ("X", "D", "top5", "rep")


def stats(streams):
    """X is T790's cross-page slot count. D counts the distinct strings among those slots. top5: slots of the five commonest."""
    seen = collections.defaultdict(set)
    for i, s in enumerate(streams):
        for g in P.grams(s): seen[g].add(i)
    cnt = collections.Counter(g for s in streams for g in P.grams(s) if len(seen[g]) > 1)
    return dict(X=sum(cnt.values()), D=len(cnt), top5=sum(v for _, v in cnt.most_common(5)), rep=sum(v for g, v in cnt.items() if g[0] == g[1] == g[2]))


def ratio(x, d): return x / d if d else 0.0
def trails(streams, rng): return [P.euler(s, rng) for s in streams]


def nulls(streams, rng, n=None):
    n = n or NBASE; neg = {k: [] for k in KEYS}
    for _ in range(n):
        for k, v in stats(trails(streams, rng)).items(): neg[k].append(v)
    return neg


def rbar(neg): return P.pct95([ratio(x, d) for x, d in zip(neg["X"], neg["D"])])


def overwrite(s, forms, rate, rng):
    s = s[:]; i = 0
    while i + 2 < len(s):
        if "|" not in s[i:i + 3] and rng.random() < rate: s[i:i + 3] = list(rng.choice(forms)); i += 3
        else: i += 1
    return s


def plant_conc(streams, rate, rng):
    """KCONC strings from the whole cell's slots, written at the rate over every page."""
    pool = [g for s in streams for g in P.grams(s)]; forms = rng.sample(pool, min(KCONC, len(pool)))
    return [overwrite(s, forms, rate, rng) for s in streams]


def plant_spread(streams, m, rng):
    """m strings found once in the cell, each copied once into one other page: two cross-page slots apiece."""
    once = collections.Counter(g for s in streams for g in P.grams(s))
    pool = [(i, g) for i, s in enumerate(streams) for g in P.grams(s) if once[g] == 1]
    out = [s[:] for s in streams]; taken = [set() for _ in streams]
    for i, g in rng.sample(pool, min(m, len(pool))):
        j = rng.choice([x for x in range(len(out)) if x != i])
        for _ in range(100):
            p = rng.randrange(len(out[j]) - 2)
            if "|" not in out[j][p:p + 3] and not taken[j] & {p, p + 1, p + 2}:
                out[j][p:p + 3] = list(g); taken[j] |= {p, p + 1, p + 2}; break
    return out


def calibrate(streams, kind, target):
    """Concentrated: the rate adding `target` slots to X on average, 10 bisection steps on [0, .02]. Spread: the count whose mean is nearest."""
    rng = random.Random(CALSEED); base = [trails(streams, rng) for _ in range(NCAL)]; x0 = [stats(b)["X"] for b in base]
    if kind == "conc":
        def added(rate): return sum(stats(plant_conc(b, rate, random.Random(CALSEED + i)))["X"] - x0[i] for i, b in enumerate(base)) / NCAL
        lo, hi = 0.0, .02
        for _ in range(10):
            mid = (lo + hi) / 2
            if added(mid) < target: lo = mid
            else: hi = mid
        rate = round((lo + hi) / 2, 5)
        return dict(rate=rate, added=added(rate))
    def added(m): return sum(stats(plant_spread(b, m, random.Random(CALSEED + i)))["X"] - x0[i] for i, b in enumerate(base)) / NCAL
    best = min(((abs(added(m) - target), m) for m in range(1, target + 1)))[1]
    return dict(count=best, added=added(best))


def met(ok): return sum(ok) >= NEED


def gate(streams, cal):
    rng = random.Random(SEED); neg = nulls(streams, rng); bar = rbar(neg); res = dict(neg=neg, bar=bar, calib=cal)
    for kind, plant, want in (("conc", lambda s: plant_conc(s, cal["conc"]["rate"], rng), True), ("spread", lambda s: plant_spread(s, cal["spread"]["count"], rng), False)):
        pl = [stats(plant(trails(streams, rng))) for _ in range(NPLANT)]
        ok = [P.above(ratio(p["X"], p["D"]), bar) == want for p in pl]
        res[kind] = dict(planted=pl, ok=ok, detected=sum(ok), gate=met(ok), added=sum(p["X"] for p in pl) / NPLANT - sum(neg["X"]) / NBASE)
    return res


def timm(a):
    ivtff, tdir, rd, s = a
    pages = P.load(ivtff / P.FILE[rd]); st = [P.stream(p[2]) for p in T.poured(pages, T.text(tdir, s), "B")]
    neg = nulls(st, random.Random(SEED * 1000003 + s)); bar = rbar(neg); o = stats(st)
    return dict(seed=s, X=o["X"], D=o["D"], bar=bar, null_mean=sum(ratio(x, d) for x, d in zip(neg["X"], neg["D"])) / NBASE, above=P.above(ratio(o["X"], o["D"]), bar))


def reada(a):
    ivtff, rd = a
    st = [P.stream(p[2]) for p in P.cell(P.load(ivtff / P.FILE[rd]), "A")]; neg = nulls(st, random.Random(SEED)); bar = rbar(neg); o = stats(st)
    return dict(X=o["X"], D=o["D"], bar=bar, null_mean=sum(ratio(x, d) for x, d in zip(neg["X"], neg["D"])) / NBASE, above=P.above(ratio(o["X"], o["D"]), bar))


def placebo_ok(pl): return sum(t["above"] for t in pl["timm"]) <= MAXTIMM and not pl["A"]["above"]
def reading_ok(g, pl): return g["conc"]["gate"] and g["spread"]["gate"] and placebo_ok(pl)


def need(out, readings=P.READINGS):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    miss = [f"{k}_{r}" for r in readings for k in ("calib", "gate", "placebo") if not (out / f"{k}_{r}.json").exists()]
    if miss: raise SystemExit(f"files missing: {miss}")


def observed(streams, g):
    o = stats(streams); assert o["X"] == P.stat(streams)[0], "X differs from T790's"
    n = len(g["neg"]["X"]); res = {}
    for k in ("top5", "rep"):
        res[k] = dict(obs=o[k], null_mean=sum(g["neg"][k]) / n, bar=P.pct95(g["neg"][k]))
    r = ratio(o["X"], o["D"]); m = sum(ratio(x, d) for x, d in zip(g["neg"]["X"], g["neg"]["D"])) / n
    res["R"] = dict(X=o["X"], D=o["D"], R=r, null_mean=m, bar=g["bar"], above=P.above(r, g["bar"]))
    return res


def call(res):
    """res[reading] = dict(R=dict(above=...))."""
    a = {r["R"]["above"] for r in res.values()}
    return "few-strings" if a == {True} else "many-strings" if a == {False} else "mixed"


def selftest():
    s1, s2 = list("abcabc"), list("abcd")
    o = stats([s1, s2]); assert o == dict(X=3, D=1, top5=3, rep=0), o
    assert stats([list("xxxx"), list("xxx")]) == dict(X=3, D=1, top5=3, rep=3)
    assert stats([list("xxyz"), list("xxyz")]) == dict(X=4, D=2, top5=4, rep=0)
    assert stats([list("ab|c"), list("abc")]) == dict(X=0, D=0, top5=0, rep=0) and ratio(0, 0) == 0.0
    ws = lambda tag, n: [f"{tag}{i}" for i in range(n)]
    t = stats([list("pqrstu"), list("pqrstu"), list("ppp"), list("pqr")]); assert t == dict(X=9, D=4, top5=9, rep=0), t
    c3 = stats([list("aabbccdd"), list("aabbccdd")]); assert c3["D"] == 6 and c3["X"] == 12 and c3["top5"] == 10, c3
    rng = random.Random(1)
    flat = [ws(f"w{i}_", 90) for i in range(8)]
    pc = plant_conc(flat, 1.0, rng); assert [len(x) for x in pc] == [90] * 8
    forms = {tuple(x[k:k + 3]) for x in pc for k in range(0, 90, 3)}; assert len(forms) == 3, forms
    assert plant_conc(flat, 0.0, rng) == flat
    sp = plant_spread(flat, 5, random.Random(2)); assert [len(x) for x in sp] == [90] * 8
    o = stats(sp); assert o["X"] == 10 and o["D"] == 5, o
    seen = collections.defaultdict(set)
    for i, x in enumerate(sp):
        for g in P.grams(x): seen[g].add(i)
    assert sorted(len(v) for v in seen.values() if len(v) > 1) == [2] * 5
    assert plant_spread(flat, 5, random.Random(2)) == sp and plant_spread(flat, 0, rng) == flat
    again = plant_spread(flat, 7, random.Random(3)); assert stats(again)["X"] == 14 and stats(again)["D"] == 7
    both = [ws("d", 30), ws("d", 30), ws("e", 30)]
    for seed in range(6):
        out = plant_spread(both, 1, random.Random(seed)); es = set(P.grams(both[2]))
        assert any(g in es for x in out[:2] for g in P.grams(x)), f"a string seen twice was copied (seed {seed})"
    global NBASE
    keep, NBASE = NBASE, 30
    try:
        g = gate(flat, dict(conc=dict(rate=.02), spread=dict(count=3)))
        assert g["conc"]["detected"] == NPLANT and g["spread"]["detected"] == 0 and g["bar"] == 0.0, g["bar"]
    finally: NBASE = keep
    cc = calibrate([ws(f"v{i}_", 400) for i in range(8)], "conc", 6); assert 0 < cc["rate"] < .02 and abs(cc["added"] - 6) < 4, cc
    sc = calibrate([ws(f"u{i}_", 120) for i in range(6)], "spread", 8); assert sc["count"] in (4, 5) and abs(sc["added"] - 8) < 1.5, sc
    g = dict(neg=dict(X=[4, 6, 8], D=[4, 4, 4], top5=[1, 2, 3], rep=[0, 0, 1]), bar=2.0)
    ob = observed([list("abcabc"), list("abcd")], g)
    assert ob["R"]["X"] == 3 and ob["R"]["D"] == 1 and ob["R"]["R"] == 3.0 and ob["R"]["above"] and ob["R"]["null_mean"] == 1.5 and ob["top5"]["obs"] == 3 and ob["top5"]["null_mean"] == 2
    pl = lambda n, a=False: dict(timm=[dict(above=i < n) for i in range(20)], A=dict(above=a))
    ok = lambda c=True, s=True: dict(conc=dict(gate=c), spread=dict(gate=s))
    assert reading_ok(ok(), pl(3)) and not reading_ok(ok(), pl(4)) and not reading_ok(ok(), pl(0, True))
    assert not reading_ok(ok(False), pl(0)) and not reading_ok(ok(True, False), pl(0))
    rr = lambda a, b: dict(ZL3b=dict(R=dict(above=a)), IT2a=dict(R=dict(above=b)))
    assert call(rr(1, 1)) == "few-strings" and call(rr(0, 0)) == "many-strings" and call(rr(1, 0)) == "mixed" and call(rr(0, 1)) == "mixed"
    assert met([1] * 16 + [0] * 4) and not met([1] * 15 + [0] * 5)
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[3] == "selftest": selftest(); raise SystemExit
    ivtff, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    if phase == "score":
        need(out); gs = {r: json.loads((out / f"gate_{r}.json").read_text()) for r in P.READINGS}; pls = {r: json.loads((out / f"placebo_{r}.json").read_text()) for r in P.READINGS}
        status = {r: dict(conc=gs[r]["conc"]["gate"], spread=gs[r]["spread"]["gate"], placebo=placebo_ok(pls[r])) for r in P.READINGS}
        if not all(reading_ok(gs[r], pls[r]) for r in P.READINGS):
            (out / "score.json").write_text(json.dumps(dict(call="untestable", status=status, readings=None), indent=1)); print("untestable", status); raise SystemExit
        res = {r: observed([P.stream(p[2]) for p in P.cell(P.load(ivtff / P.FILE[r]), "B")], gs[r]) for r in P.READINGS}
        cl = call(res); (out / "score.json").write_text(json.dumps(dict(call=cl, status=status, readings=res), indent=1)); print(cl, json.dumps(res)); raise SystemExit
    rd = sys.argv[4]
    if phase == "time":
        st = [P.stream(p[2]) for p in P.cell(P.load(ivtff / P.FILE[rd]), "B")]; t = time.time(); nulls(st, random.Random(SEED), 200)
        print(rd, 200, "bases", round(time.time() - t, 1), "s"); raise SystemExit
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): raise SystemExit("plan.md changed after it was frozen")
    if phase == "placebo":
        with ProcessPoolExecutor(4) as ex:
            a = ex.submit(reada, (ivtff, rd)); tm = list(ex.map(timm, [(ivtff, Path(__file__).resolve().parent.parent / "results/t795", rd, s) for s in T.seeds()])); a = a.result()
        (out / f"placebo_{rd}.json").write_text(json.dumps(dict(timm=tm, A=a), indent=1))
        print(rd, "Timm above", sum(t["above"] for t in tm), "of", len(tm), "A above", a["above"], flush=True); raise SystemExit
    st = [P.stream(p[2]) for p in P.cell(P.load(ivtff / P.FILE[rd]), "B")]
    if phase == "calibrate":
        cal = {k: calibrate(st, k, TARGET[rd]) for k in ("conc", "spread")}; (out / f"calib_{rd}.json").write_text(json.dumps(cal, indent=1)); print(rd, json.dumps(cal), flush=True)
    elif phase == "gate":
        g = gate(st, json.loads((out / f"calib_{rd}.json").read_text())); (out / f"gate_{rd}.json").write_text(json.dumps(g, indent=1))
        print(rd, "bar", round(g["bar"], 3), "conc", g["conc"]["detected"], "spread", g["spread"]["detected"], flush=True)
