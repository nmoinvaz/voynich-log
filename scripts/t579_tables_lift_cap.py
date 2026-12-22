"""T579: T572's four-table scribe with T547's cap on half-word units per written word. Plan: results/t579/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t579_tables_lift_cap.py REPO BIBLES WORK DL OUTDIR SLOTDL controls|grid|verdict"""
import collections, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t572_tables_lift as P  # noqa: E402
import t547_unit_cap as Q  # noqa: E402

T, B, LIFT, W, V, F, T448 = P.T, P.B, P.LIFT, P.W, P.V, P.F, P.T448
M, K, SC, S22 = V.M, V.K, V.SC, V.S22
N, H = LIFT.N, LIFT.P
TABLES, PF, PO, RATE, BAR = P.TABLES, P.PF, P.PO, P.RATE, P.BAR
CAPS, DOSES, FIT, SEEDS = (2, 3), (.05, .1, .2), range(480, 483), range(890, 895)
CAP = {"k": 0}  # 0 is unbounded
HALF = collections.Counter()  # written words by half-units, a whole word counting 2
FIXED = LIFT.chance  # T544's chance of a space, before P.setup replaces it
RES = HERE.parent / "results"


def words_expected(units):
    """Written words in these (end glyph or None, meeting glyph or None) units, forced spaces included."""
    k, state, total = CAP["k"], {0: 1.0}, 0.0
    for end, mid in units:
        for s, p in ((2, end),) if mid is None else ((1, mid), (1, end)):
            after = collections.defaultdict(float)
            for c, q in state.items():
                new = not c or c + s > k
                total += q * new
                c2 = s if new else c + s
                after[0] += q * (p if c2 < k else 1.0)
                if c2 < k: after[c2] += q * (1 - p)
            state = after
    return total


def width(units, s):
    """Cipher units per written word."""
    if LIFT.PEN["arm"] == "off":
        a, b = LIFT.PEN["a"], LIFT.PEN["b"]
        uni = sum(len(u) == 1 for u in units)
        if CAP["k"]: return len(units) / Q.words_expected(units, CAP["k"], a, b)
        return len(units) / (uni * a + (len(units) - uni) * (b + a))
    spaces, chances = 0.0, []
    for u, x in zip(units[:LIFT.EST], s[:LIFT.EST]):
        end = LIFT.chance(x[-1], False)
        spaces += end
        m = W.halves(u, x) if len(u) == 2 else None
        mid = None if m is None else LIFT.chance(x[m - 1], True)
        if m is not None: spaces += mid
        chances.append((end, mid))
    if CAP["k"]: spaces = words_expected(chances)
    return min(LIFT.EST, len(units)) / spaces


def place(units, q, seed, f):
    """t546.place with T547's cap: the pen is forced up once the word under it holds k half-units."""
    if LIFT.PEN["arm"] != "off": LIFT.PEN.update(arm="half", a=B.LIFT["f"], b=B.LIFT["o"])
    k_max = CAP["k"] or 10**9
    s = N.stream(units, "tab", q)
    scale = SC.mean_len(s[:20000]) / F.VM_[0] * width(units, s)
    sc, pen = N.Scribe("tab", q, seed), random.Random(f"pen {seed}")
    sc.coin = random.Random(f"near {seed}")
    Out, truth, i, last = [], [], 0, None
    W.COUNT.clear(); W.SIZES.clear(); HALF.clear()
    for sk in F.SK_[0]:
        pg = []
        sc.hist = collections.deque(maxlen=H.W)
        for n, w in sk:
            lines, cur, size, half, cl, count, down = [], [], [], [], 0, 0, False
            while True:
                if down and i < len(units) and len(units[i]) == 1 and half[-1] + 2 > k_max:
                    down = False; W.COUNT["forced before a whole word"] += 1
                if count >= n and not down: break
                if i == len(units): raise RuntimeError("plaintext used up")
                u = units[i]; i += 1
                if not cur: last = None
                x = N.glyphs(sc.word(u, last))
                if not down and cur and cl + len(x) > w * scale:
                    lines.append(cur); W.SIZES.update(size); HALF.update(half); cur, size, half, cl = [], [], [], 0
                    x = N.glyphs(sc.word(u, None))
                m = W.halves(u, x) if len(u) == 2 else None
                parts = [(x, u, False, 2)] if m is None else [(x[:m], u, True, 1), (x[m:], "", False, 1)]
                for n_part, (part, letters, prefix, weight) in enumerate(parts):
                    if down and half[-1] + weight > k_max: down = False
                    if down:
                        cur[-1] += part; truth[-1] += letters; size[-1] += 1; half[-1] += weight; W.COUNT["no space"] += 1
                    else:
                        cur.append(part); truth.append(letters); size.append(1); half.append(weight); count += 1
                        W.COUNT["pair split"] += bool(n_part)
                    down = not pen.random() < LIFT.chance(part[-1], prefix)
                    if down and half[-1] >= k_max: down = False; W.COUNT["forced"] += 1
                sc.hist.append(x)
                cl += len(x); last = x[-1]
            lines.append(cur); W.SIZES.update(size); HALF.update(half); pg.append(lines)
        Out.append(pg)
    return Out, truth


def make(job):
    """A job is (base, cap, section, p_h, seed)."""
    base, cap, L, ph, seed = job
    CAP["k"] = cap; F.place = place
    if base == "t547":
        T.desk(6); LIFT.chance = FIXED
        LIFT.PEN.update(arm="off", a=Q.CELL[0], b=Q.CELL[1])
        return W.generate(L, seed, *Q.CELL)
    T.desk(TABLES); LIFT.chance = B.chance
    LIFT.PEN.update(arm="half")
    return B.generate("between", L, PF, PO, seed, ph)


def read(X, truth, job, ds):
    base, cap, L, ph, seed = job
    return W.recover(X, truth, L, ds, *Q.CELL) if base == "t547" else LIFT.recover(X, truth, L, ds)


def checks(job, ds):
    return {"shared": S22.shared(ds), "edges_changed": sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
            "over_cap": sum(v for n, v in HALF.items() if job[1] and n > job[1])}


def key(job):
    _, cap, L, ph, seed = job
    return f"k{cap}_h{round(ph * 1000):03d}_{L}_seed{seed}"


def run(item):
    job, folder = item
    try: X, truth = make(job)
    except (RuntimeError, ValueError) as e: return job, {"undecodable": str(e)}
    base, cap, L, ph, seed = job
    pen = {**W.COUNT, "half_units": {str(a): b for a, b in sorted(HALF.items())}}
    ds = M.desks("revise", L, RATE, seed)[0]
    stem = OUT / folder / (f"{L}_seed{seed}" if folder == "." else key(job))
    Path(f"{stem}.lines.jsonl").write_text(F.dump(X)); Path(f"{stem}.layout.json").write_text(S22.layout(X))
    x = V.measure(X, L)
    words = SC.words(X)
    x.update(recovered=read(X, truth, job, ds), mean_len=sum(map(len, words)) / len(words), pen=pen, **checks(job, ds))
    return job, x


def control(item):
    job, ref, was = item
    X, truth = make(job)
    same = [F.dump(X) == Path(f"{ref}.lines.jsonl").read_text(), S22.layout(X) == Path(f"{ref}.layout.json").read_text()]
    ds = M.desks("revise", job[2], RATE, job[4])[0]
    return job, {"identical": same, "recovered": read(X, truth, job, ds), "then": was, **checks(job, ds)}


def setup(out):
    global OUT
    OUT = Path(out)
    P.setup(out)


def load(name): return json.loads((OUT / name).read_text())
def save(name, x): (OUT / name).write_text(json.dumps(x, indent=1) + "\n")


def sound(x):
    return "undecodable" in x or (x["recovered"] >= BAR and not (x["shared"] or x["edges_changed"] or x["over_cap"]))


def pooled(pool, jobs, folder, out, voy):
    (OUT / folder).mkdir(exist_ok=True)
    res = {}
    for job, x in pool.imap_unordered(run, [(j, folder) for j in jobs], 1):
        if "undecodable" not in x: x["misses"] = T448.misses(x["t448"], voy[job[2]]["t448"])
        res[key(job)] = x
        save(out, dict(sorted(res.items())))
        print(len(res), "/", len(jobs), key(job), x.get("undecodable") or (round(x["recovered"], 4), round(x["split"], 3),
              round(x["t448"]["types"]), round(x["gates"]["edge"], 3), round(x["t448"]["CV"], 3), x["misses"]), flush=True)
    return res


def errors(c, voy):
    """Relative errors of types, edge excess and split share."""
    return (abs(c["types"] - voy["t448"]["types"]) / voy["t448"]["types"], *P.off(c, voy))


def choose(grid, voy):
    med = statistics.median
    cells = {}
    for cap in CAPS:
        for ph in DOSES:
            xs = [grid[key(("t572", cap, "B", ph, s))] for s in FIT]
            name = f"{cap}|{ph}"
            if any("undecodable" in x for x in xs):
                cells[name] = {"cap": cap, "ph": ph, "undecodable": True, "eligible": False, "near": False}; continue
            c = {"cap": cap, "ph": ph, "reader": min(x["recovered"] for x in xs), "misses": med(len(x["misses"]) for x in xs),
                 "edge": med(x["gates"]["edge"] for x in xs), "split": med(x["split"] for x in xs),
                 "types": med(x["t448"]["types"] for x in xs), "CV": med(x["t448"]["CV"] for x in xs)}
            c["off_types"], c["off_edge"], c["off_split"] = errors(c, voy)
            c["eligible"] = c["off_edge"] <= .2 and c["off_split"] <= .15
            c["near"] = max(errors(c, voy)) <= .25
            cells[name] = c
    order = lambda n: (cells[n]["misses"], cells[n]["off_edge"] + cells[n]["off_split"], cells[n]["ph"], cells[n]["cap"])
    for tier in ("eligible", "near"):
        pool = [n for n, c in cells.items() if c[tier]]
        if pool: return cells, min(pool, key=order), tier
    ran = [n for n, c in cells.items() if "misses" in c]
    return cells, min(ran, key=lambda n: (max(errors(cells[n], voy)), cells[n]["ph"], cells[n]["cap"])), "none"


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out = Path(sys.argv[5]).resolve(); stage = sys.argv[7]
    (out / "grid").mkdir(parents=True, exist_ok=True)
    setup(out)
    voy = {L: V.voynich(L) for L in "BA"} if stage != "controls" else None
    pool = multiprocessing.get_context("spawn").Pool(2, setup, (out,))

    if stage == "controls":
        old72, old47 = json.loads((RES / "t572/verdict.json").read_text()), json.loads((RES / "t547/t547.json").read_text())["runs"]
        jobs = [(("t572", 0, L, .1, 850), str(RES / f"t572/{L}_seed850"), old72[f"h100_{L}_seed850"]["recovered"]) for L in "BA"]
        jobs += [(("t547", 2, L, .1, 690), str(RES / f"t547/{L}_seed690"), old47[f"verdict|{L}|2|690"]["recovered"]) for L in "BA"]
        got = dict(pool.map(control, jobs, 1))
        md = ["## T579 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", ""]
        rows, ok = [], True
        for job, ref, was in jobs:
            base, cap, L, ph, seed = job; x = got[job]
            good = all(x["identical"]) and x["recovered"] == was and was >= BAR and sound(x)
            ok &= good; rows.append({"job": job, **x, "pass": good})
            md.append(f"{1 if base == 't572' else 2}. {'T572' if base == 't572' else 'T547'} base, cap {cap}, section {L}, seed {seed}, "
                      f"against `{Path(ref).relative_to(RES.parent)}`: lines {'byte-identical' if x['identical'][0] else 'DIFFER'}, "
                      f"layout {'byte-identical' if x['identical'][1] else 'DIFFERS'}; reader {x['recovered']:.4%}, recorded "
                      f"{was:.4%}; shared {x['shared']}, edges changed {x['edges_changed']}, over cap {x['over_cap']} "
                      f"({'pass' if good else 'FAIL'}).")
        (out / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
        save("controls.json", {"pass": ok, "rows": rows})
        if not ok: sys.exit("control-failed")

    elif stage == "grid":
        assert load("controls.json")["pass"]
        res = pooled(pool, [("t572", cap, "B", ph, s) for cap in CAPS for ph in DOSES for s in FIT], "grid", "grid.json", voy)
        bad = [n for n, x in res.items() if not sound(x)]
        print("unsound:", bad)
        if bad: sys.exit("control-failed")

    elif stage == "verdict":
        grid = load("grid.json")
        assert load("controls.json")["pass"] and all(map(sound, grid.values()))
        cells, pick, tier = choose(grid, voy["B"])
        refuted = not any(c["near"] for c in cells.values())
        cap, ph = cells[pick]["cap"], cells[pick]["ph"]
        res = {"voynich": voy, "cells": cells, "chosen": {"cap": cap, "ph": ph}, "tier": tier}
        save("t579.json", res)
        print("chosen", pick, tier, "refuted on fit" if refuted else "", flush=True)
        ver = pooled(pool, [("t572", cap, L, ph, s) for L in "BA" for s in SEEDS], ".", "verdict.json", voy)
        med, meds, ok = statistics.median, {}, True
        for L in "BA":
            xs = [ver[key(("t572", cap, L, ph, s))] for s in SEEDS]
            if any("undecodable" in x for x in xs): meds[L] = {"undecodable": True}; ok = False; continue
            c = {"edge_trait": sum("edge" not in x["misses"] for x in xs), "R_trait": sum("R" not in x["misses"] for x in xs),
                 "types": med(x["t448"]["types"] for x in xs), "split": med(x["split"] for x in xs),
                 "edge": med(x["gates"]["edge"] for x in xs), "misses": med(len(x["misses"]) for x in xs),
                 "reader": min(x["recovered"] for x in xs)}
            want = voy[L]["t448"]["types"]
            c["holds"] = {"edge": c["edge_trait"] >= 4, "R": c["R_trait"] >= 4, "types": abs(c["types"] - want) <= .10 * want,
                          "split": abs(c["split"] - voy[L]["split"]) <= .25 * voy[L]["split"],
                          "misses": c["misses"] <= {"B": 1, "A": 2}[L]}
            ok &= all(c["holds"].values())
            meds[L] = c
        res["medians"] = meds
        res["misses"] = {n: x.get("misses") for n, x in sorted({**grid, **ver}.items())}
        low = not all(map(sound, ver.values()))
        res["verdict"] = "control-failed" if low else "refuted" if refuted else "favored" if ok else "undecided"
        save("t579.json", res)
        print("verdict:", res["verdict"], meds, flush=True)

    pool.close(); pool.join()
