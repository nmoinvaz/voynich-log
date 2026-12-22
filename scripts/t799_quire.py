"""T799: does B's cross-page excess of three-word strings sit within quires or across them? Plan: results/t799/plan.md.
Usage: t799_quire.py IVTFF_DIR OUTDIR PHASE [READING]    PHASE: selftest | time | calibrate | gate | score    READING: ZL3b | IT2a
calibrate writes calib_READING.json (plant rates). gate writes gate_READING.json; neither computes an observed class count.
time runs the null bases once and prints the seconds, writing nothing.
score refuses unless plan.sha256 matches plan.md and every calib and gate file exists."""
import collections, hashlib, json, random, re, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t790_phrase as P  # noqa: E402

SEED, CALSEED, NBASE, NPLANT, NEED, KLOCAL, NCAL = 799, 7990, 1000, 20, 16, 3, 10
TARGET = {"ZL3b": 24, "IT2a": 15}
MAIN, BESIDE = ("same", "other"), ("sheet", "other_hand", "other_section")
ALL = MAIN + BESIDE


def meta(path):
    out = {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f[0-9a-z]+)>\s+<!(.*)>", raw)
        if h: out[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
    return out


def load(path):
    """B pages of T790's filter: (page, lines) with info {Q, sheet, H, I}."""
    m = meta(path); pages = P.cell(P.load(path), "B")
    info = [dict(Q=m[p]["Q"], sheet=(m[p]["Q"], m[p]["B"]), H=m[p]["H"], I=m[p]["I"]) for p, _, _ in pages]
    return [P.stream(ls) for _, _, ls in pages], info


def count(streams, info):
    """Class counts of the slots whose string occurs on another page. Same quire if any partner page shares the quire."""
    seen = collections.defaultdict(set)
    for i, s in enumerate(streams):
        for g in P.grams(s): seen[g].add(i)
    c = dict.fromkeys(ALL, 0)
    for i, s in enumerate(streams):
        me = info[i]
        for g in P.grams(s):
            pa = [info[j] for j in seen[g] if j != i]
            if not pa: continue
            if any(x["Q"] == me["Q"] for x in pa):
                c["same"] += 1; c["sheet"] += any(x["sheet"] == me["sheet"] for x in pa)
            else:
                c["other"] += 1; c["other_hand"] += any(x["H"] == me["H"] for x in pa); c["other_section"] += any(x["I"] == me["I"] for x in pa)
    return c


def overwrite(s, forms, rate, rng):
    s = s[:]; i = 0
    while i + 2 < len(s):
        if "|" not in s[i:i + 3] and rng.random() < rate: s[i:i + 3] = list(rng.choice(forms)); i += 3
        else: i += 1
    return s


def plant_local(streams, info, rate, rng):
    """KLOCAL strings per quire from the quire's own slots, written only into that quire's pages."""
    out = list(streams)
    for q in sorted({x["Q"] for x in info}):
        idx = [i for i, x in enumerate(info) if x["Q"] == q]
        pool = [g for i in idx for g in P.grams(streams[i])]
        if len(idx) < 2 or not pool: continue
        forms = rng.sample(pool, min(KLOCAL, len(pool)))
        for i in idx: out[i] = overwrite(streams[i], forms, rate, rng)
    return out


def plant_wide(streams, info, rate, rng): return P.plant(streams, rate, rng)
PLANTS = dict(local=plant_local, wide=plant_wide)


def total(streams, info): c = count(streams, info); return c["same"] + c["other"]


def trails(streams, rng): return [P.euler(s, rng) for s in streams]


def calibrate_rate(streams, info, kind, target):
    """Rate at which the plant adds `target` cross-page slots on average, by bisection on NCAL paired bases."""
    rng = random.Random(CALSEED); base = [trails(streams, rng) for _ in range(NCAL)]; x0 = [total(b, info) for b in base]
    def added(rate):
        return sum(total(PLANTS[kind](b, info, rate, random.Random(CALSEED + i)), info) - x0[i] for i, b in enumerate(base)) / NCAL
    lo, hi = 0.0, .02
    for _ in range(10):
        mid = (lo + hi) / 2
        if added(mid) < target: lo = mid
        else: hi = mid
    rate = round((lo + hi) / 2, 5)
    return rate, added(rate)


def gate(streams, info, rates):
    rng = random.Random(SEED); neg = {c: [] for c in ALL}
    for _ in range(NBASE):
        for c, v in count(trails(streams, rng), info).items(): neg[c].append(v)
    bar = {c: P.pct95(v) for c, v in neg.items()}; res = dict(neg=neg, bar=bar, rates=rates)
    for kind in PLANTS:
        pl = [count(PLANTS[kind](trails(streams, rng), info, rates[kind], rng), info) for _ in range(NPLANT)]
        ok = [c["same"] > bar["same"] if kind == "local" else c["other"] > bar["other"] and not c["same"] > bar["same"] for c in pl]
        added = {c: sum(p[c] for p in pl) / NPLANT - sum(neg[c]) / NBASE for c in ALL}
        res[kind] = dict(planted=pl, ok=ok, detected=sum(ok), gate=sum(ok) >= NEED, added=added)
    return res


def need(out, readings=P.READINGS):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    miss = [f"{k}_{r}" for r in readings for k in ("calib", "gate") if not (out / f"{k}_{r}.json").exists()]
    if miss: raise SystemExit(f"files missing: {miss}")


def score(streams, info, g):
    c = count(streams, info); res = {}
    for k in ALL:
        m = sum(g["neg"][k]) / len(g["neg"][k])
        res[k] = dict(X=c[k], null_mean=m, bar=g["bar"][k], E=c[k] - m, above=P.above(c[k], g["bar"][k]))
    assert c["same"] + c["other"] == P.stat(streams)[0], "classes do not add to T790's X"
    return dict(classes=res, gates=dict(local=g["local"]["gate"], wide=g["wide"]["gate"]))


def call(res):
    """res[reading] = dict(classes=..., gates=...)."""
    if not all(r["gates"]["local"] and r["gates"]["wide"] for r in res.values()): return "untestable"
    one = {rd: {(True, False): "same-quire", (False, True): "other-quire", (True, True): "both", (False, False): "unplaced"}
           [(r["classes"]["same"]["above"], r["classes"]["other"]["above"])] for rd, r in res.items()}
    return one["ZL3b"] if len(set(one.values())) == 1 else "mixed"


def selftest():
    mk = lambda Q, sh, H, I: dict(Q=Q, sheet=(Q, sh), H=H, I=I)
    s = list("xyz")
    info = [mk("a", 1, "2", "H"), mk("a", 2, "2", "H"), mk("b", 1, "2", "H"), mk("c", 1, "3", "B")]
    c = count([s, s, s, list("pqr")], info)
    assert c == dict(same=2, other=1, sheet=0, other_hand=1, other_section=1), c
    c = count([s, s, list("pqr")], [mk("a", 1, "2", "H"), mk("a", 1, "3", "H"), mk("b", 1, "2", "H")]); assert c["same"] == 2 and c["sheet"] == 2 and c["other"] == 0, c
    c = count([s, list("axyzb"), list("xyz")], [mk("a", 1, "2", "H"), mk("b", 1, "3", "B"), mk("c", 1, "2", "B")])
    assert c == dict(same=0, other=3, sheet=0, other_hand=2, other_section=2), c
    c = count([s, s], [mk("a", 1, "2", "H"), mk("b", 1, "2", "B")]); assert c["other_hand"] == 2 and c["other_section"] == 0, c
    c = count([s, s], [mk("a", 1, "2", "H"), mk("b", 1, "3", "H")]); assert c["other_hand"] == 0 and c["other_section"] == 2, c
    assert count([list("ab|cd")], [mk("a", 1, "2", "H")]) == dict.fromkeys(ALL, 0)
    rng = random.Random(1)
    pages = [[f"w{i}_{j}" for j in range(60)] for i in range(6)]; inf = [mk("a", 1, "2", "H")] * 3 + [mk("b", 1, "2", "H")] * 3
    pl = plant_local(pages, inf, 1.0, rng)
    for q, idx in (("a", range(3)), ("b", range(3, 6))):
        forms = {tuple(pl[i][k:k + 3]) for i in idx for k in range(0, 60, 3)}; assert len(forms) == KLOCAL, forms
        assert all(w.split("_")[0] in {f"w{i}" for i in idx} for f in forms for w in f), "strings come from the quire's own pages"
    c = count(pl, inf); assert c["other"] == 0 and c["same"] == 6 * 58, c
    assert plant_local(pages, inf, 0.0, rng) == pages and [len(x) for x in pl] == [60] * 6
    lone = [f"l{i}" for i in range(9)]
    one = plant_local(pages[:3] + [lone], inf[:3] + [mk("z", 1, "2", "H")], 1.0, rng)
    assert one[3] == lone, "a single-page quire is left alone"
    w = plant_wide(pages, inf, 1.0, random.Random(2)); assert len({tuple(w[0][k:k + 3]) for k in range(0, 60, 3)}) <= P.K
    base = [[f"a{(i * j) % 11}" for j in range(80)] for i in range(5)]; ib = [mk("a", 1, "2", "H")] * 5
    r0, a0 = calibrate_rate(base, ib, "wide", 6)
    assert 0 < r0 < .02 and abs(a0 - 6) < 4, (r0, a0)
    ok = lambda s_, o_, gl=True, gw=True: dict(classes=dict(same=dict(above=s_), other=dict(above=o_)), gates=dict(local=gl, wide=gw))
    both = lambda a, b: dict(ZL3b=a, IT2a=b)
    assert call(both(ok(1, 0), ok(1, 0))) == "same-quire" and call(both(ok(0, 1), ok(0, 1))) == "other-quire"
    assert call(both(ok(1, 1), ok(1, 1))) == "both" and call(both(ok(0, 0), ok(0, 0))) == "unplaced"
    assert call(both(ok(1, 0), ok(0, 1))) == "mixed" and call(both(ok(1, 0), ok(1, 0, True, False))) == "untestable"
    assert call(both(ok(1, 0, False), ok(1, 0))) == "untestable"
    g = dict(neg={c_: [0, 1, 2] for c_ in ALL}, bar={c_: 2 for c_ in ALL}, local=dict(gate=True), wide=dict(gate=True))
    sc = score([list("abcd"), list("xabcy"), list("abc")], [mk("a", 1, "2", "H")] * 3, g)
    assert sc["classes"]["same"]["X"] == 3 and sc["classes"]["same"]["above"] and sc["classes"]["other"]["X"] == 0, sc
    print("selftest ok")


if __name__ == "__main__":
    if sys.argv[3] == "selftest": selftest(); raise SystemExit
    ivtff, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    if phase == "score":
        need(out); res = {}
        for rd in P.READINGS:
            st, inf = load(ivtff / P.FILE[rd]); res[rd] = score(st, inf, json.loads((out / f"gate_{rd}.json").read_text()))
        cl = call(res); (out / "score.json").write_text(json.dumps(dict(readings=res, call=cl), indent=1)); print(cl, json.dumps(res)); raise SystemExit
    rd = sys.argv[4]; st, inf = load(ivtff / P.FILE[rd])
    if phase == "time":
        t = time.time(); rng = random.Random(SEED)
        for _ in range(NBASE): count(trails(st, rng), inf)
        print(rd, NBASE, "bases", round(time.time() - t, 1), "s"); raise SystemExit
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest(): raise SystemExit("plan.md changed after it was frozen")
    if phase == "calibrate":
        cal = {}
        for kind in PLANTS:
            r, a = calibrate_rate(st, inf, kind, TARGET[rd]); cal[kind] = dict(rate=r, added=a); print(rd, kind, "rate", r, "added", round(a, 2), flush=True)
        (out / f"calib_{rd}.json").write_text(json.dumps(cal, indent=1))
    elif phase == "gate":
        cal = json.loads((out / f"calib_{rd}.json").read_text()); g = gate(st, inf, {k: v["rate"] for k, v in cal.items()})
        (out / f"gate_{rd}.json").write_text(json.dumps(g, indent=1))
        print(rd, "bars", {k: round(v, 1) for k, v in g["bar"].items()}, "local", g["local"]["detected"], "wide", g["wide"]["detected"], flush=True)
