"""T819. Rerun four producers' own gates with a binomial plant. Plan: results/t819/plan.md.

Usage: t819_gate.py REPO BIBLES SCRIPTS DL OUTDIR TASK MODE [--reading=NAME] [--draws=N]
TASK: t653 | t661 | t679 | t765
Options: --reading=NAME, --seed=N (default 819, exploratory repeats), --cap=1 (T661: a goal above the ceiling is planted at the ceiling)
MODE: fixed      producer's own seed and fixed count (reproduction control)
      fixed819   Random(819), count as in the producer
      binomial   Random(819), count drawn per draw from a binomial with the producer's plant size
      weak       Random(819), binomial with mean at 30% of the plant (control, must fail)
Writes OUTDIR/TASK_MODE[_READING].json and prints the producer's own tables.
"""
import io
import json
import re
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
REPO, BIBLES, SCRIPTS, DL, OUT = (Path(a).resolve() for a in ARGS[1:6])
TASK, MODE = ARGS[6], ARGS[7]
OPT = dict(a[2:].split("=", 1) for a in ARGS[8:] if a.startswith("--") and "=" in a)
SEED = int(OPT.get("seed", 819))
CAP = OPT.get("cap") == "1"
TMP = OUT / "tmp"
TMP.mkdir(parents=True, exist_ok=True)


def binom(n, p, rng):
    p = min(1.0, max(0.0, p))
    return sum(rng.random() < p for _ in range(n))


def share():
    return {"binomial": 1.0, "weak": .3}.get(MODE, 1.0)


class CountRandom(Random):
    """Random whose sample() takes its size from a binomial with the requested size as mean."""

    def __init__(self, seed):
        super().__init__(seed)
        self.log = []

    def sample(self, population, k, **kw):
        n, asked = len(population), k
        if MODE in ("binomial", "weak"):
            k = binom(n, share() * k / n, self)
        self.log.append((n, asked, k))
        return super().sample(population, k, **kw)


def factory(table, plain=Random):
    """Random(seed) that returns the wrapper's generator for seeds named in table, else a plain Random."""
    made = []

    def make(seed=None):
        if seed in table:
            r = table[seed]()
            made.append(r)
            return r
        return plain(seed)
    make.made = made
    return make


def seeded(orig, mine):
    return (lambda: CountRandom(orig)) if MODE == "fixed" else (lambda: CountRandom(mine))


def save(name, data):
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(data, indent=1, default=str) + "\n")
    print("wrote", path)


def rows_of(text):
    return [[c.strip() for c in l.split("|")[1:-1]] for l in text.splitlines() if l.startswith("|")]


def t653():
    sys.argv = [ARGS[0], str(REPO), str(BIBLES), str(SCRIPTS), str(DL)]
    import t653_agreement as A
    A.gc.TemporaryDirectory = lambda dir=None: TemporaryDirectory(dir=TMP)
    fac = factory({653: seeded(653, SEED)})
    A.Random = fac
    A.gc.shares.old.vx.setup(REPO, DL)
    A.fixture("")
    headers, raw = A.read(REPO / "voynich_20261028/data/ZL3b-n.txt")
    zl = {k: v for k, v in raw.items() if headers[k[0]].get("L") in ("A", "B")}
    language = {k: headers[k[0]]["L"] for k in zl}
    buf = io.StringIO()
    status = "ran"
    t0 = time.time()
    with redirect_stdout(buf):
        try:
            A.controls(zl, language, "")
        except SystemExit as e:
            status = f"failed: {e}"
    text = buf.getvalue()
    print(text)
    gate = fac.made[0]
    table = {r[0]: r for r in rows_of(text)}
    sizes = {"opening": gate.log[0::2], "any": gate.log[1::2]}
    draws = {k: [x[2] for x in v] for k, v in sizes.items()}
    universe = {k: v[0][0] for k, v in sizes.items()}
    asked = {k: v[0][1] for k, v in sizes.items()}
    return dict(task=t, mode=MODE, status=status, seconds=time.time() - t0, rows=table,
                universe=universe, asked=asked, counts=draws, readings=["ZL3b"])


def t661():
    sys.argv = [ARGS[0], str(REPO), str(BIBLES), str(SCRIPTS), str(DL)]
    import t661_runs as R
    import t661_load as Ld
    import t661_mass as mass
    Ld.TemporaryDirectory = lambda dir=None: TemporaryDirectory(dir=TMP)
    fac = factory({2661: (lambda: Random(2661)) if MODE == "fixed" else (lambda: Random(SEED))})
    R.Random = fac
    log = []
    orig_plant = R.plant

    def plant(samplers, laws, suffix, target, rng):
        pmf = suffix[0]
        total = sum(pmf.values())
        mu = sum(k * n for k, n in pmf.items()) / total
        if MODE == "fixed" or MODE == "fixed819":
            log.append(dict(goal=target, used=target))
            return orig_plant(samplers, laws, suffix, target, rng)
        n = sum(max(0, len(s.p) - 2) for s in samplers)
        mean = mu + share() * (target - mu) if MODE == "weak" else target
        goal = binom(n, mean / n, rng)
        if goal > max(pmf) and CAP:
            goal = max(pmf)
        if goal > max(pmf):
            log.append(dict(goal=goal, used=None, miss="goal above the attainable maximum"))
            return -1
        fits = [k for k in pmf if k <= goal]
        if not fits:
            value = int(R.series(samplers, 1, rng)[0, 0])
            log.append(dict(goal=goal, used="null draw", value=value))
            return value
        log.append(dict(goal=goal, used=max(fits)))
        return orig_plant(samplers, laws, suffix, max(fits), rng)

    R.plant = plant
    data = Ld.load(REPO, DL)
    names = [OPT["reading"]] if "reading" in OPT else list(data)
    out = {}
    for name in names:
        buf = io.StringIO()
        t0 = time.time()
        log.clear()
        with redirect_stdout(buf):
            prepared = R.prepare(name, data[name])
            ok = R.calibrate(name, *prepared)
        text = buf.getvalue()
        print(text)
        out[name] = dict(ok=ok, rows=rows_of(text), plants=list(log), seconds=time.time() - t0,
                         windows=sum(max(0, len(p) - 2) for p in data[name]))
    return dict(task=t, mode=MODE, readings=out)


def t679():
    sys.argv = [ARGS[0], str(REPO), str(BIBLES), str(SCRIPTS), str(DL)]
    import t679_pairs as P
    P.TemporaryDirectory = lambda dir=None: TemporaryDirectory(dir=TMP)
    P.gc.TemporaryDirectory = P.TemporaryDirectory
    made = []

    def main_stream():
        r = CountRandom(1679 if MODE == "fixed" else SEED)
        made.append(r)
        return r

    P.Random = factory({1679: main_stream, 2679: lambda: Random(2679 if MODE == "fixed" else SEED * 10)})
    P.checks("")
    P.gc.shares.old.vx.setup(REPO, DL)
    names = [OPT["reading"]] if "reading" in OPT else ["ZL3b", "IT2a", "GC2a"]
    out = {}
    with TemporaryDirectory(dir=TMP) as tmp:
        converted = Path(tmp) / "GC-eva.txt"
        P.gc.iv.render(DL / "ivtff/GC2a-n.txt", P.gc.mapping.tables()["GC"], converted)
        for name in names:
            path = converted if name == "GC2a" else REPO / f"voynich_20261028/data/{name}-n.txt"
            t0 = time.time()
            design = P.load(path, name)
            draws = design.draws()
            raw, _ = design.null(design.original, draws, design.expected())
            buf = io.StringIO()
            status = "ran"
            made.clear()
            with redirect_stdout(buf):
                try:
                    P.controls(name, design, draws, raw)
                except SystemExit as e:
                    status = f"failed: {e}"
            text = buf.getvalue()
            print(text)
            line = re.search(r"Formula calls.*clean (\d+)/20, planted (\d+)/20", text)
            gate = made[0]
            out[name] = dict(status=status, clean=int(line[1]), planted=int(line[2]), seconds=time.time() - t0,
                             edges=len(design.edges), asked=gate.log[0][1],
                             counts=[x[2] for x in gate.log if x[0] == len(design.edges)])
    return dict(task=t, mode=MODE, readings=out)


def t765():
    sys.argv = [ARGS[0], str(REPO), str(BIBLES), str(DL), "gate", str(OUT)]
    import numpy as np
    import t765_len as L
    fac = factory({765: lambda: Random(765 if MODE == "fixed" else SEED)})
    L.Random = fac
    orig = L.Test.plant
    state = dict(swaps=None, log=[])

    def run(self, v, rng, goal=None, count=None):
        """Test.plant's proposal and acceptance, stopping on a goal or after count accepted swaps."""
        v, s = v[:], self.total(v)
        stop = s + goal * self.scale if goal is not None else None
        pool = [(i, idx) for idx in self.moving for i in idx]
        done = 0
        for _ in range(2_000_000):
            if (stop is not None and s >= stop) or (count is not None and done >= count):
                return v, s, done
            i, idx = rng.choice(pool)
            j = rng.choice(idx)
            gain = (self.rx[i] - self.rx[j]) * (v[j] - v[i])
            if gain > 0:
                v[i], v[j] = v[j], v[i]
                s += gain
                done += 1
        raise ValueError("plant target out of reach")

    def plant(self, v, add, rng):
        if MODE in ("fixed", "fixed819"):
            return orig(self, v, add, rng)
        movable = sum(len(s) for s in self.moving)
        m = state["swaps"][id(self)]
        k = binom(movable, share() * m / movable, rng)
        state["log"].append(k)
        v2, s, _ = run(self, v, rng, count=k)
        return v2, s

    L.Test.plant = plant
    readings = [OPT["reading"]] if "reading" in OPT else list(L.READINGS)
    out = {}
    for reading in readings:
        pairs = L.load(REPO, reading)
        out[reading] = {}
        for sec in L.SECTIONS:
            part = [p for p in pairs if p[0] == sec]
            t0 = time.time()
            t = L.build(part, 1)
            cal = Random(SEED)
            swaps, same = [], 0
            for _ in range(200):
                v = t.draw(cal)
                b, sb, k = run(t, v, Random(cal.random()), goal=L.PLANT)
                swaps.append(k)
            r1, r2 = Random(5), Random(5)
            v = t.draw(Random(6))
            same = orig(t, v, L.PLANT, r1)[1] == run(t, v, r2, goal=L.PLANT)[1]
            m = sum(swaps) / len(swaps)
            state["swaps"] = {id(t): m}
            real_build = L.build
            L.build = lambda pairs_, level, _t=t: _t
            state["log"].clear()
            try:
                res = L.gate_section(part)
            finally:
                L.build = real_build
            res.update(task=TASK, mode=MODE, mean_swaps=m, sd_swaps=float(np.std(swaps)), movable=sum(len(s) for s in t.moving),
                       reimplementation_matches=bool(same), counts=list(state["log"]), seconds=time.time() - t0)
            out[reading][sec] = res
            print(reading, sec, f"{res['detected']}/{L.COPIES} detected, false {res['false']}, mean swaps {m:.1f}", flush=True)
    return dict(task="t765", mode=MODE, readings=out)


if __name__ == "__main__":
    t = TASK
    result = dict(t653=t653, t661=t661, t679=t679, t765=t765)[TASK]()
    suffix = "".join(f"_{k}{v}" for k, v in OPT.items())
    save(f"{TASK}_{MODE}{suffix}", result)
