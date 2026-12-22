"""T692 gate and fixture for item 6 (vertical echo) per hand. Plan: results/t692/plan.md.
Usage: t692_gate.py REPO BIBLES SCRIPTS DL OUTDIR fixture [--mutate=plant]
       t692_gate.py REPO BIBLES SCRIPTS DL OUTDIR run READING GROUP KIND     KIND: neg | half | full
Writes OUTDIR/gate_READING_GROUP_KIND.jsonl, one row per run."""
import collections, json, random, statistics, sys, tempfile
from pathlib import Path
ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t692_common as C  # noqa: E402
P, VE = C.P, C.VE
from t357_null_audit import collect  # noqa: E402

_tmp = tempfile.mkdtemp(prefix="t692_t549_")
sys.argv = ARGS[:5] + [_tmp, _tmp]  # t549 reads OUTDIR and SLOTDL at import
import t549_glance_habits as T549  # noqa: E402
sys.argv = ARGS

MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
NRUN, HITS, FALSE_MAX, MIN_LINES = 20, 16, 2, 50
POOLED_PEAK = .0529
TARGET = {"half": POOLED_PEAK / 2, "full": POOLED_PEAK}
SEEDS = {"neg": 692000, "half": 693000, "full": 694000}
CAL_SEEDS = (691000, 691001, 691002)


def fifth(k, n): return min(4, 5 * k // n)


def shuffled_base(L, seed):
    """Words from the second on exchanged within (page, fifth of the line); first words, line lengths and layout kept."""
    r = random.Random(seed); slots = collections.defaultdict(list)
    for i, l in enumerate(L):
        for k in range(1, len(l[2])): slots[(l[1], fifth(k, len(l[2])))].append((i, k))
    out = [(a, b, list(ws), g, s, e) for a, b, ws, g, s, e in L]
    for pos in slots.values():
        v = [L[i][2][k] for i, k in pos]; r.shuffle(v)
        for (i, k), w in zip(pos, v): out[i][2][k] = w
    return out


def fast_peak(L):
    """The item's peak with the null's exact expectation (sum over strata of n_up(a) n_lo(a) / n) in place of permutations."""
    pr = collect(L, random.Random(0)); oe = {}
    for d in (-2, 0, 2):
        p = pr[f"d{d}"]; st = collections.defaultdict(lambda: [collections.Counter(), collections.Counter(), 0])
        o = 0
        for s, u, w in p:
            x = st[s]; x[0][u[0]] += 1; x[1][w[0]] += 1; x[2] += 1; o += u[0] == w[0]
        e = sum(sum(c * x[1][g] for g, c in x[0].items()) / x[2] for x in st.values())
        oe[d] = o / e
    return oe[0] - (oe[-2] + oe[2]) / 2


def plant(L, frac, seed): return T549.plant_echo(L, random.Random(seed), frac) if frac > 0 else [tuple(l) for l in L]


def calibrate(L, target):
    """frac of plant_echo whose mean added peak over three calibration bases is closest to the target (bisection, 14 steps)."""
    bases = [shuffled_base(L, s) for s in CAL_SEEDS]; b0 = statistics.mean(fast_peak(b) for b in bases)
    def added(f): return statistics.mean(fast_peak(plant(b, f, 691500 + i)) for i, b in enumerate(bases)) - b0
    top = added(1.0)
    if top < target: return 1.0, top
    lo, hi, best = 0., 1., (9., 0., 0.)
    for _ in range(14):
        mid = (lo + hi) / 2; a = added(mid)
        if abs(a - target) < best[0]: best = (abs(a - target), mid, a)
        if a < target: lo = mid
        else: hi = mid
    return best[1], best[2]


def ms(x): return (x["peak"], x["z0"])


def measure(L):
    res, pk = VE.measure(L, random.Random(358)); return dict(peak=pk, z0=res[0][2], oe0=res[0][1], n=res[0][0], pos=bool(pk >= .05 and res[0][2] >= 4))


def run(repo, reading, group, kind, out):
    L = C.by_hand(repo, reading)[group]; row0 = dict(reading=reading, group=group, kind=kind, lines=len(L))
    if len(L) < MIN_LINES:
        out.write(json.dumps(dict(row0, note="under 50 lines, not gated")) + "\n"); out.flush(); return
    frac = cal = None
    if kind != "neg": frac, cal = calibrate(L, TARGET[kind])
    for i in range(NRUN):
        base = shuffled_base(L, SEEDS["neg"] + i)
        text = base if kind == "neg" else plant(base, frac, SEEDS[kind] + i)
        m = measure(text); m.update(row0, run=i, frac=frac, cal_added=cal, fast=fast_peak(text))
        out.write(json.dumps(m) + "\n"); out.flush()
        print(reading, group, kind, i, round(m["peak"], 3), round(m["z0"], 1), m["pos"], flush=True)


def fixture(repo):
    ok = True
    def chk(name, c, info=""):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name, info, flush=True)
    G = C.by_hand(repo, "ZL3b"); T668 = {"1": 1477, "2": 1227, "3": 1180, "5": 94, "A-1": 80}
    chk("hand line counts equal T668's", all(len(G[k]) == v for k, v in T668.items()), {k: len(G[k]) for k in T668})
    L = G["1"]; b = shuffled_base(L, 1)
    def per_page(T): return {pg: sorted(w for l in T if l[1] == pg for w in map(tuple, l[2])) for pg in {l[1] for l in T}}
    chk("base keeps page multisets", per_page(L) == per_page(b))
    chk("base keeps line lengths and first words", all(len(x[2]) == len(y[2]) and x[2][0] == y[2][0] for x, y in zip(L, b)))
    chk("base differs from the text", any(x[2] != y[2] for x, y in zip(L, b)))
    f = .5 if not MUTATE else 0.; pl = plant(b, f, 5)
    chk("plant keeps page multisets", per_page(b) == per_page(pl))
    chk("plant keeps first words", all(x[2][0] == y[2][0] for x, y in zip(b, pl)))
    chk("plant raises the peak", fast_peak(pl) > fast_peak(b) + .01, (round(fast_peak(b), 4), round(fast_peak(pl), 4)))
    chk("true text's fast peak is the pooled one", abs(fast_peak(G["all"]) - POOLED_PEAK) < .004, round(fast_peak(G["all"]), 4))
    frac, added = calibrate(G["all"], TARGET["half"]) if not MUTATE else (0., 0.)
    chk("calibration reaches its target on the pooled text", abs(added - TARGET["half"]) < .004, (round(frac, 3), round(added, 4)))
    m = measure(shuffled_base(G["all"], 7))
    chk("unplanted base is near zero", abs(m["peak"]) < .02 and m["z0"] < 3, (round(m["peak"], 3), round(m["z0"], 1)))
    print("FIXTURE", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)


if __name__ == "__main__":
    repo, outd = Path(ARGS[1]).resolve(), Path(ARGS[5]); P.setup(ARGS[1], ARGS[2], ARGS[4]); outd.mkdir(parents=True, exist_ok=True)
    if ARGS[6] == "fixture": fixture(repo)
    else:
        reading, group, kind = ARGS[7:10]
        with open(outd / f"gate_{reading}_{group}_{kind}.jsonl", "w") as out: run(repo, reading, group, kind, out)
