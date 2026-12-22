"""T580: T579's scribe stops a written word at two half-units, but with chance x runs on to three. Plan: results/t580/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t580_soft_cap_run_on.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|grid|verdict"""
import collections, inspect, json, multiprocessing, os, random, statistics, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t579_tables_lift_cap as E  # noqa: E402

M, V, F, T448, S22, W = E.M, E.V, E.F, E.T448, E.S22, E.W
XS, DOSES, FIT, SEEDS = (.1, .25, .5), (.05, .1), range(480, 483), range(900, 905)
RES = HERE.parent / "results"
BRANCH = "origin/agent/t579-tables-lift-cap"


class RunOn:
    """The limit of the word under the pen: 2, raised to 3 by at most one draw per word."""
    x, top, rng = 0.0, 2, None

    def reset(self, seed): self.rng, self.top = random.Random(f"run on {seed}"), 2

    def full(self, size):
        """Whether the open word cannot grow to this many half-units."""
        if size <= self.top: return False
        if size == 3 and self.top == 2:
            W.COUNT["limit bit"] += 1
            if self.x >= 1 or (self.x > 0 and self.rng.random() < self.x):
                self.top = 3; W.COUNT["ran on"] += 1
                return False
        return True


RUN = RunOn()


def words_expected(units):
    """E.words_expected under the run-on rule; a state is (half-units open, limit of that word)."""
    state, total = {(0, 2): 1.0}, 0.0
    for end, mid in units:
        for s, p in ((2, end),) if mid is None else ((1, mid), (1, end)):
            after = collections.defaultdict(float)
            for (c, k), q in state.items():
                if c and c + s > k:
                    g = RUN.x if k == 2 and c + s == 3 else 0.0
                    ways = ((False, q * g, 3), (True, q * (1 - g), 2))
                else:
                    ways = ((not c, q, k),)
                for new, m, k2 in ways:
                    if not m: continue
                    if new: total += m
                    c2 = s if new else c + s
                    g = RUN.x if k2 == 2 and c2 == 2 else 0.0
                    if c2 < k2:
                        after[0, 2] += m * p
                        after[c2, k2] += m * (1 - p)
                    else:
                        after[0, 2] += m * (1.0 - (1 - p) * g)
                        if g: after[c2, 3] += m * (1 - p) * g
            state = after
    return total


def compiled(fn, swaps, space):
    src = inspect.getsource(fn)
    for old, new in swaps:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    exec(compile(src, f"t579 {fn.__name__} with run-on", "exec"), space)


def patched():
    space = {**E.__dict__, "RUN": RUN}
    compiled(E.width, (), space)
    space["words_expected"] = words_expected
    compiled(E.place, (
        ("k_max = CAP[\"k\"] or 10**9\n", "RUN.reset(seed)\n"),
        ("and half[-1] + 2 > k_max:", "and RUN.full(half[-1] + 2):"),
        ("if down and half[-1] + weight > k_max: down = False", "if down and RUN.full(half[-1] + weight): down = False"),
        ("half.append(weight); count += 1\n", "half.append(weight); count += 1; RUN.top = 2\n"),
        ("if down and half[-1] >= k_max:", "if down and RUN.full(half[-1] + 1):")), space)
    return space["place"]


E.place = patched()


def make(x, L, ph, seed):
    RUN.x = x
    return E.make(("t572", 3 if x else 2, L, ph, seed))


def name(job):
    x, L, ph, seed = job
    return f"x{round(x * 100):03d}_h{round(ph * 1000):03d}_{L}_seed{seed}"


def run(item):
    job, folder = item
    x_, L, ph, seed = job
    try: X, truth = make(*job)
    except (RuntimeError, ValueError) as e: return job, {"undecodable": str(e)}
    pen = {**W.COUNT, "half_units": {str(a): b for a, b in sorted(E.HALF.items())}}
    ds = M.desks("revise", L, E.RATE, seed)[0]
    stem = E.OUT / folder / (f"{L}_seed{seed}" if folder == "." else name(job))
    Path(f"{stem}.lines.jsonl").write_text(F.dump(X)); Path(f"{stem}.layout.json").write_text(S22.layout(X))
    x = V.measure(X, L)
    words = E.SC.words(X)
    cap = 3 if x_ else 2
    x.update(recovered=E.read(X, truth, ("t572", cap, L, ph, seed), ds), mean_len=sum(map(len, words)) / len(words), pen=pen,
             **E.checks(("t572", cap, L, ph, seed), ds))
    return job, x


def control(item):
    x, ph, seed, ref, was = item
    X, truth = make(x, "B", ph, seed)
    same = [F.dump(X) == Path(f"{ref}.lines.jsonl").read_text(), S22.layout(X) == Path(f"{ref}.layout.json").read_text()]
    ds = M.desks("revise", "B", E.RATE, seed)[0]
    job = ("t572", 3 if x else 2, "B", ph, seed)
    return item, {"identical": same, "recovered": E.read(X, truth, job, ds), "then": was, **E.checks(job, ds)}


def setup(out): E.setup(out)
def load(n): return json.loads((E.OUT / n).read_text())
def save(n, x): (E.OUT / n).write_text(json.dumps(x, indent=1) + "\n")


def pooled(pool, jobs, folder, out, voy):
    (E.OUT / folder).mkdir(exist_ok=True)
    res = {}
    for job, x in pool.imap_unordered(run, [(j, folder) for j in jobs], 1):
        if "undecodable" not in x: x["misses"] = T448.misses(x["t448"], voy[job[1]]["t448"])
        res[name(job)] = x
        save(out, dict(sorted(res.items())))
        print(len(res), "/", len(jobs), name(job), x.get("undecodable") or (round(x["recovered"], 4), round(x["split"], 3),
              round(x["t448"]["types"]), round(x["gates"]["single"], 3), round(x["gates"]["edge"], 3),
              round(x["t448"]["CV"], 3), x["misses"]), flush=True)
    return res


def errors(c, voy):
    """Relative errors of types, edge excess, split share and singletons."""
    single = voy["gates"]["single"]
    return (*E.errors(c, voy), abs(c["singletons"] - single) / single)


def choose(grid, voy):
    med = statistics.median
    cells = {}
    for x_ in XS:
        for ph in DOSES:
            xs = [grid[name((x_, "B", ph, s))] for s in FIT]
            key = f"{x_}|{ph}"
            if any("undecodable" in x for x in xs):
                cells[key] = {"x": x_, "ph": ph, "undecodable": True, "eligible": False, "near": False, "near_all": False}; continue
            c = {"x": x_, "ph": ph, "reader": min(x["recovered"] for x in xs), "misses": med(len(x["misses"]) for x in xs),
                 "edge": med(x["gates"]["edge"] for x in xs), "split": med(x["split"] for x in xs),
                 "types": med(x["t448"]["types"] for x in xs), "CV": med(x["t448"]["CV"] for x in xs),
                 "singletons": med(x["gates"]["single"] for x in xs)}
            c["off_types"], c["off_edge"], c["off_split"], c["off_singletons"] = errors(c, voy)
            c["eligible"] = c["off_edge"] <= .2 and c["off_split"] <= .15
            c["near"] = max(errors(c, voy)[:3]) <= .25
            c["near_all"] = max(errors(c, voy)) <= .25
            cells[key] = c
    order = lambda n: (cells[n]["misses"], cells[n]["off_edge"] + cells[n]["off_split"], cells[n]["ph"], cells[n]["x"])
    for tier in ("eligible", "near"):
        pool = [n for n, c in cells.items() if c[tier]]
        if pool: return cells, min(pool, key=order), tier
    ran = [n for n, c in cells.items() if "misses" in c]
    return cells, min(ran, key=lambda n: (max(errors(cells[n], voy)[:3]), cells[n]["ph"], cells[n]["x"])), "none"


def references(folder):
    """T579's cap 3 grid texts, read from its branch."""
    out = []
    grid = json.loads((RES / "t579/grid.json").read_text())
    for ph, seed in ((.05, 480), (.1, 481)):
        stem = f"k3_h{round(ph * 1000):03d}_B_seed{seed}"
        for end in ("lines.jsonl", "layout.json"):
            blob = subprocess.run(["git", "-C", str(HERE.parent), "show", f"{BRANCH}:results/t579/grid/{stem}.{end}"],
                                  check=True, capture_output=True).stdout
            (Path(folder) / f"{stem}.{end}").write_bytes(blob)
        out.append((1.0, ph, seed, str(Path(folder) / stem), grid[stem]["recovered"]))
    return out


def expected_agrees():
    r = random.Random(580)
    units = [(r.random(), r.random() if r.random() < .7 else None) for _ in range(5000)]
    got = {}
    for x, cap in ((0.0, 2), (1.0, 3)):
        RUN.x, E.CAP["k"] = x, cap
        got[cap] = [words_expected(units), E.words_expected(units)]
    return got


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    (out / "grid").mkdir(parents=True, exist_ok=True)
    setup(out)
    voy = {L: V.voynich(L) for L in "BA"} if stage != "controls" else None
    pool = multiprocessing.get_context("spawn").Pool(2, setup, (out,))

    if stage == "controls":
        was = json.loads((RES / "t579/verdict.json").read_text())["k2_h050_B_seed890"]["recovered"]
        with tempfile.TemporaryDirectory() as tmp:
            jobs = [(0.0, .05, 890, str(RES / "t579/B_seed890"), was), *references(tmp)]
            got = dict(pool.map(control, jobs, 1))
        md = ["## T580 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", ""]
        rows, ok = [], True
        for job in jobs:
            x_, ph, seed, ref, then = job; x = got[job]
            good = (all(x["identical"]) and x["recovered"] == then and then >= E.BAR
                    and not (x["shared"] or x["edges_changed"] or x["over_cap"]))
            ok &= good; rows.append({"x": x_, "ph": ph, "seed": seed, "reference": Path(ref).name, **x, "pass": good})
            md.append(f"{1 if not x_ else 2}. x {x_:g}, p_h {ph}, B seed {seed}, against T579 `{Path(ref).name}`: lines "
                      f"{'byte-identical' if x['identical'][0] else 'DIFFER'}, layout "
                      f"{'byte-identical' if x['identical'][1] else 'DIFFERS'}; reader {x['recovered']:.4%}, recorded {then:.4%}; "
                      f"shared {x['shared']}, edges changed {x['edges_changed']}, over limit {x['over_cap']} "
                      f"({'pass' if good else 'FAIL'}).")
        exp = expected_agrees()
        same = all(abs(a - b) < 1e-9 for a, b in exp.values())
        ok &= same
        md.append(f"3. Expected written words on 5,000 random units, this script against T579's: cap 2 {exp[2][0]:.6f} / {exp[2][1]:.6f}, "
                  f"cap 3 {exp[3][0]:.6f} / {exp[3][1]:.6f} ({'pass' if same else 'FAIL'}).")
        (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        save("controls.json", {"pass": ok, "rows": rows, "expected": exp})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert load("controls.json")["pass"]
        res = pooled(pool, [(x, "B", ph, s) for x in XS for ph in DOSES for s in FIT], "grid", "grid.json", voy)
        bad = [n for n, x in res.items() if not E.sound(x)]
        print("unsound:", bad)
        if bad: sys.exit("control-failed")

    elif stage == "verdict":
        grid = load("grid.json")
        assert load("controls.json")["pass"] and all(map(E.sound, grid.values()))
        cells, pick, tier = choose(grid, voy["B"])
        refuted = not any(c["near_all"] for c in cells.values())
        x_, ph = cells[pick]["x"], cells[pick]["ph"]
        res = {"voynich": voy, "cells": cells, "chosen": {"x": x_, "ph": ph}, "tier": tier}
        save("t580.json", res)
        print("chosen", pick, tier, "refuted on fit" if refuted else "", flush=True)
        ver = pooled(pool, [(x_, L, ph, s) for L in "BA" for s in SEEDS], ".", "verdict.json", voy)
        med, meds, ok = statistics.median, {}, True
        for L in "BA":
            xs = [ver[name((x_, L, ph, s))] for s in SEEDS]
            if any("undecodable" in x for x in xs): meds[L] = {"undecodable": True}; ok = False; continue
            c = {"edge_trait": sum("edge" not in x["misses"] for x in xs), "R_trait": sum("R" not in x["misses"] for x in xs),
                 "types": med(x["t448"]["types"] for x in xs), "singletons": med(x["gates"]["single"] for x in xs),
                 "split": med(x["split"] for x in xs), "edge": med(x["gates"]["edge"] for x in xs),
                 "misses": med(len(x["misses"]) for x in xs), "reader": min(x["recovered"] for x in xs)}
            types, single = voy[L]["t448"]["types"], voy[L]["gates"]["single"]
            c["holds"] = {"edge": c["edge_trait"] >= 4, "R": c["R_trait"] >= 4, "types": abs(c["types"] - types) <= .10 * types,
                          "singletons": abs(c["singletons"] - single) <= .10 * single,
                          "split": abs(c["split"] - voy[L]["split"]) <= .25 * voy[L]["split"],
                          "misses": c["misses"] <= {"B": 1, "A": 2}[L]}
            ok &= all(c["holds"].values())
            meds[L] = c
        res["medians"] = meds
        res["misses"] = {n: x.get("misses") for n, x in sorted({**grid, **ver}.items())}
        low = not all(map(E.sound, ver.values()))
        res["verdict"] = "control-failed" if low else "refuted" if refuted else "favored" if ok else "undecided"
        save("t580.json", res)
        print("verdict:", res["verdict"], meds, flush=True)

    pool.close(); pool.join()
