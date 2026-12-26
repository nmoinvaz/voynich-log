"""T1836: T1835's four-table scribe with a joining step and an ending table. Plan: results/t1836/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1836_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL control|hashseeds|fit|heldout"""
import collections, json, math, multiprocessing, os, random, shutil, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1835_scribe as P  # noqa: E402
import t215_217_218 as J  # noqa: E402
import t521_nearest_spelling as H  # noqa: E402
from t240_langs import tokens  # noqa: E402

S = P.S
F, N, SC, R = P.F, S.N, S.SC, S.R
ARMS, J_GRID, Q_GRID, TABLES = ("end", "join", "both"), (.5, 1.0), (.5, .7), 4
ENDINGS = ("y", "n", "r", "l", "s")
JOIN_GLYPHS = ("o", "e", "q", "d", "sh")
draw = random.Random(1836)
CHART = {k: draw.choice(JOIN_GLYPHS) for k in N.CLASSES}
T535, T1835 = ("none", 0.0, 6, .7), ("none", 0.0, 4, 1.0)
CONTROL, LEVER = (*T1835, "B", 700), ("both", 1.0, 4, .5, "B", 690)
OLD = HERE.parent / "results/t1835"
STEP = {"arm": "none", "j": 0.0}


def joining(): return STEP["arm"] in ("join", "both")


def ending(): return STEP["arm"] in ("end", "both")


def added():
    """Mean number of glyphs the steps add to a written word."""
    return STEP["j"] * (joining() + ending())


def place(units, q, seed, f):
    """t521's place, with the steps writing glyphs around each written word."""
    s = N.stream(units, "tab", q); scale = (SC.mean_len(s[:20000]) + added() * (1 - f)) / F.VM_[0] / (1 - f)
    sc, fuses = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
    sc.coin = random.Random(f"near {seed}")
    joins, ends = random.Random(f"join {seed}"), random.Random(f"end {seed}")
    T, truth, i, last = [], [], 0, None
    for sk in F.SK_[0]:
        pg = []
        sc.hist = collections.deque(maxlen=H.W)
        for n, w in sk:
            lines, cur, cl, count, tail = [], [], 0, 0, ()
            while True:
                fuse = bool(f and cur and fuses.random() < f)
                if count == n and not fuse: break
                if i == len(units): raise RuntimeError("plaintext used up")
                u = units[i]; i += 1
                if fuse:
                    x = N.glyphs(sc.word(u, last))
                    cur[-1] = cur[-1][:len(cur[-1]) - len(tail)] + x + tail; truth[-1] += u
                    cl += len(x); last = x[-1]
                else:
                    before = cur[-1][-1] if cur else None
                    x = N.glyphs(sc.word(u, before))
                    join = joining() and joins.random() < STEP["j"]
                    tail = (ends.choice(ENDINGS),) if ending() and ends.random() < STEP["j"] else ()
                    head = (CHART[N.cls(before)],) if join and before is not None else ()
                    if cur and cl + len(head) + len(x) + len(tail) > w * scale:
                        lines.append(cur); cur, cl, head = [], 0, ()
                        x = N.glyphs(sc.word(u, None))
                    cur.append(head + x + tail); truth.append(u); count += 1
                    cl += len(cur[-1]); last = x[-1]
                sc.hist.append(x)
            lines.append(cur); pg.append(lines)
        T.append(pg)
    return T, truth


def variants(tok, left):
    """(core, log prior) for each way the steps could have written tok after a word ending in left."""
    j = STEP["j"]
    heads, tails = [(0, 0.0)], [(len(tok), 0.0)]
    if joining() and left is not None:
        heads = [(0, math.log(1 - j))] if j < 1 else []
        if tok[0] == CHART[N.cls(left)]: heads.append((1, math.log(j)))
    if ending():
        tails = [(len(tok), math.log(1 - j))] if j < 1 else []
        if tok[-1] in ENDINGS: tails.append((len(tok) - 1, math.log(j / len(ENDINGS))))
    return [(tok[a:b], x + y) for a, x in heads for b, y in tails if a < b]


def read_line(line, f, q):
    """t504's read_line over every core each written word could hold."""
    states, left = {"   ": (0.0, ())}, None
    for tok in line:
        out = {}
        for core, start in variants(tok, left):
            at = [dict() for _ in range(len(core) + 1)]
            at[0] = {c: (v + start, path, "") for c, (v, path) in states.items()}
            for i in range(len(core)):
                if not at[i]: continue
                g = core[i - 1] if i else left; k = None if g is None else N.cls(g)
                for ctx, (v, path, got) in at[i].items():
                    for j in range(i + 1, min(len(core), i + R.F.LONGEST) + 1):
                        if not f and (i or j < len(core)): continue
                        for a, prior in R.readings(core[i:j], k, q):
                            p, c2 = R.lp(ctx, a.translate(R.F.NORM))
                            w = v + p + prior + (math.log(f if j < len(core) else 1 - f) if f else 0)
                            if c2 not in at[j] or w > at[j][c2][0]: at[j][c2] = (w, path, got + a)
            for c, x in at[-1].items():
                if c not in out or x[0] > out[c][0]: out[c] = x
        if out: states = {c: (v, path + (got,)) for c, (v, path, got) in out.items()}
        else: states = {c: (v, path + ("",)) for c, (v, path) in states.items()}
        left = tok[-1]
    return max(states.values())[1]


def excess(T): return J.prevword(T)[0]


def setup():
    global BASE, LATIN
    P.setup()
    BASE = S.WORK
    assert F.place is H.place
    F.place, R.read_line = place, read_line
    words = tokens(Path(sys.argv[2]) / "Latin.xml")[30000:60000]
    vB = SC.structure("B")
    LATIN = excess(SC.wrap_into(words, SC.skeleton(vB), SC.mean_len(words[:20000]) / SC.mean_len(SC.words(vB))))


def obeys(T):
    """Share of words after a line's first that open with the chart's glyph, and of words closing on an ending glyph."""
    lines = N.flat(T)
    pairs = [(a, b) for ln in lines for a, b in zip(ln, ln[1:])]
    ws = [w for ln in lines for w in ln]
    return {"join": sum(b[0] == CHART[N.cls(a[-1])] for a, b in pairs) / len(pairs),
            "end": sum(w[-1] in ENDINGS for w in ws) / len(ws)}


def key(job):
    arm, j, n, q, L, seed = job
    return f"{L}_{name(arm, j, n, q)}_seed{seed}"


def name(arm, j, n, q):
    return f"{arm}_j{round(j * 100):03d}_n{n}_q{round(q * 100):03d}"


def put(job):
    arm, j, n, q, L, seed = job
    STEP.update(arm=arm, j=j)
    F.Q[L] = P.q_of(L, q)
    S.WORK = BASE / name(arm, j, n, q)
    return n, P.f_RATE, L, seed


def score_text(job):
    """S.score_text's record, and this task's extra measures beside it."""
    x = S.score_text(put(job))[1]
    if "undecodable" in x: return job, x, {}
    T = S.LAST[0][0][0]
    e = excess(T)
    return job, x, {"excess": e, "junction_share": e / LATIN, "obeys": obeys(T)}


def wrong_key(job): return S.wrong_key(put(job))


def fresh(fn, job): return P.fresh(fn, job)


def pooled(jobs):
    res, extra = {}, {}
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        for job, x, more in pool.imap_unordered(score_text, jobs, 1):
            res[key(job)], extra[key(job)] = x, more
            print(len(res), "/", len(jobs), key(job), x.get("undecodable") or (round(x["recovered"], 4), x["misses"],
                  round(x["t448"]["edge"], 3), round(x["t448"]["wordmi"], 3), round(more["junction_share"], 2)), flush=True)
    return res, extra


def plain(x): return json.loads(json.dumps(x))


def load(path): return json.loads(path.read_text())


def control():
    old = load(OLD / "heldout.json")
    _, x, more = fresh(score_text, CONTROL)
    x = plain(x)
    want = old["texts"]["B_n4_q100_seed700"]
    fields = {k: k in x and k in want and x[k] == want[k] for k in sorted(x.keys() | want.keys())}
    voy = plain(S.voynich("B")) == old["voynich"]["B"]
    measure = {"latin": LATIN, **{L: excess(SC.structure(L)) / LATIN for L in "AB"}}
    measure_ok = f"{LATIN:+.4f}" == "+0.1018" and f"{measure['A']:.0%} {measure['B']:.0%}" == "27% 18%"
    lever = {f"j{round(j * 100):03d}": fresh(score_text, (LEVER[0] if j else "none", j, *LEVER[2:])) for j in (1.0, .5, 0.0)}
    obey = {k: v[2]["obeys"] for k, v in lever.items()}
    hashes = {k: v[1]["lines_sha256"] for k, v in lever.items()}
    reach = obey["j100"] == {"join": 1.0, "end": 1.0} and len(set(hashes.values())) == 3
    wrong = {key(j): fresh(wrong_key, j) for j in (CONTROL, LEVER)}
    out = {"positive": all(fields.values()) and voy, "fields": fields, "voynich_B": voy,
           "measure": measure_ok, "junction_measure": measure,
           "reach": reach, "obeys": obey, "lever_lines_sha256": hashes,
           "negative": max(wrong.values()) < .5, "wrong_key_reader": wrong, "text": x, "extra": more}
    S.dump("control.json", out)
    print(json.dumps({k: v for k, v in out.items() if k not in ("text", "fields")}, indent=1))
    sys.exit(0 if all(out[k] for k in ("positive", "measure", "reach", "negative")) else 1)


SET_ORDER = (CONTROL, ("both", .5, 4, .5, "B", 690))


def hashtext():
    """The two set-order texts written and scored under the caller's PYTHONHASHSEED."""
    res = {}
    for job in SET_ORDER:
        _, x, more = fresh(score_text, job)
        res[key(job)] = {"text": x, "extra": more}
    print(json.dumps({"texts": res, "voynich_B": S.voynich("B")}))


def hashseeds():
    res = {}
    for k in "01234":
        args = [*sys.argv[1:3], str(BASE / f"hash{k}"), *sys.argv[4:7], "hashtext"]
        r = subprocess.run([sys.executable, "-P", "-s", "-B", __file__, *args], env=os.environ | {"PYTHONHASHSEED": k},
                           capture_output=True, text=True, check=True)
        res[k] = json.loads(r.stdout.splitlines()[-1])
        print("PYTHONHASHSEED", k, "identical" if res[k] == res["0"] else "DIFFERS", flush=True)
    assert res["0"]["texts"][key(CONTROL)]["text"] == load(S.OUT / "control.json")["text"]
    same = {k: res[k] == res["0"] for k in "1234"}
    S.dump("hashseeds.json", {"identical_to_seed_0": same, "texts": res["0"]["texts"],
                              "differing": {k: res[k] for k, v in same.items() if not v}})


def bands():
    """Voynich B value and half-width of the band for the two tie-break measures."""
    v = S.E.VOY["B"]["t448"]
    return {k: (v[k], max(.25 * v[k], SC.FLOOR[k])) for k in ("wordmi", "edge")}


def cell(c, L, texts, extra, seeds):
    """Medians of one cell over its seeds."""
    keys = [key((*c, L, s)) for s in seeds]
    xs = [texts[k] for k in keys]
    out = dict(zip(("arm", "j", "n", "q"), c), eligible=False)
    if any("undecodable" in x for x in xs): return out
    med = statistics.median
    out.update(reader=min(x["recovered"] for x in xs), shared=max(x["shared"] for x in xs),
               edges_changed=max(x["edges_changed"] for x in xs), misses=med(len(x["misses"]) for x in xs),
               missed=sorted(collections.Counter(t for x in xs for t in x["misses"]).items()),
               types=med(x["t448"]["types"] for x in xs), singletons=med(x["gates"]["single"] for x in xs),
               split=med(x["split_full"] for x in xs), h2=med(x["gates"]["h2c"] for x in xs),
               edge=med(x["t448"]["edge"] for x in xs), edge_gates=med(x["gates"]["edge"] for x in xs),
               R=med(x["t448"]["R"] for x in xs), wordmi=med(x["t448"]["wordmi"] for x in xs),
               near=med(x["t448"]["near"] for x in xs), junction_share=med(extra[k]["junction_share"] for k in keys))
    b = bands()
    out["outside"] = sum(max(0, abs(out[k] - v) - w) / v for k, (v, w) in b.items())
    out["off"] = sum(abs(out[k] - v) / v for k, (v, w) in b.items())
    out["in_band"] = {k: abs(out[k] - v) <= w for k, (v, w) in b.items()}
    out["eligible"] = out["reader"] >= .99 and not out["shared"] and not out["edges_changed"]
    return out


def rank(c): return c["misses"], c["outside"], c["off"], ARMS.index(c["arm"]), c["j"], c["q"]


def pick(cells, names): return min(names, key=lambda k: rank(cells[k])) if names else None


STEPPED = [(arm, j, TABLES, q) for arm in ARMS for j in J_GRID for q in Q_GRID]


def fit():
    ctl = load(S.OUT / "control.json")
    assert all(ctl[k] for k in ("positive", "measure", "reach", "negative"))
    texts, extra = pooled([(*c, "B", s) for c in (*STEPPED, T535, T1835) for s in P.FIT])
    cells = {name(*c): cell(c, "B", texts, extra, P.FIT) for c in (*STEPPED, T535, T1835)}
    committed = {T535: (HERE.parent / "results/t1834/fit.json", "B_n6_f08"), T1835: (OLD / "fit.json", "B_n4_q100")}
    same = {}
    for c, (path, stem) in committed.items():
        old = load(path)["texts"]
        same.update({key((*c, "B", s)): plain(texts[key((*c, "B", s))]) == old[f"{stem}_seed{s}"] for s in P.FIT})
    elig = [name(*c) for c in STEPPED if cells[name(*c)]["eligible"]]
    best = {arm: pick(cells, [k for k in elig if cells[k]["arm"] == arm]) for arm in ARMS}
    S.dump("fit.json", {"voynich": {L: S.voynich(L) for L in "AB"}, "bands": bands(), "texts": texts, "extra": extra,
                        "cells": cells, "reproduced": same, "eligible": elig, "best": best, "chosen": pick(cells, elig)})
    print("eligible", len(elig), "chosen", pick(cells, elig), "best", best)
    assert all(same.values()), "a cell without steps differs from its committed values"


def parts(k):
    """The cell tuple a fit.json name stands for."""
    arm, j, n, q = k.split("_")
    return arm, int(j[1:]) / 100, int(n[1:]), int(q[1:]) / 100


def verdict(res, extra, chosen, best):
    mine = [res[key((*chosen, "B", s))] for s in P.SEEDS]
    if any("undecodable" in x or x["recovered"] < .99 for x in mine): return {"verdict": "undecided"}
    cells = {name(*c): cell(c, "B", res, extra, P.SEEDS) for c in {chosen, *best, T1835}}
    both = lambda c: all(cells[name(*c)].get("in_band", {"x": False}).values())
    mc, base = cells[name(*chosen)]["misses"], cells[name(*T1835)]["misses"]
    if both(chosen) and mc <= base: v = "supported"
    elif not any(both(c) for c in (chosen, *best)): v = "refuted"
    else: v = "mixed"
    return {"verdict": v, "chosen_misses": mc, "t1835_misses": base, "in_band": {k: c.get("in_band") for k, c in cells.items()}}


def heldout():
    fit_ = load(S.OUT / "fit.json")
    assert fit_["chosen"], "no eligible cell"
    chosen = parts(fit_["chosen"])
    best = [parts(k) for k in fit_["best"].values() if k]
    cells = list(dict.fromkeys([chosen, *best, T535, T1835]))
    jobs = [(*c, L, s) for c in cells for L in "BA" for s in P.SEEDS]
    res, extra = pooled(jobs)
    old = load(OLD / "heldout.json")["texts"]
    same = {}
    for c, stem in ((T535, "n6_q070"), (T1835, "n4_q100")):
        same.update({key((*c, L, s)): plain(res[key((*c, L, s))]) == old[f"{L}_{stem}_seed{s}"] for L in "BA" for s in P.SEEDS})
    meds = {L: {name(*c): cell(c, L, res, extra, P.SEEDS) for c in cells} for L in "AB"}
    S.dump("heldout.json", {"chosen": fit_["chosen"], "best": fit_["best"], "voynich": {L: S.voynich(L) for L in "AB"},
                            "texts": res, "extra": extra, "cells": meds, "reproduced": same,
                            "verdict": verdict(res, extra, chosen, best)})
    assert all(same.values()), "a cell without steps differs from T1835's committed values"
    (S.OUT / "texts").mkdir(exist_ok=True)
    for L in "BA":
        for s in P.SEEDS:
            for ext in ("lines.jsonl", "layout.json"):
                shutil.copyfile(BASE / f"{fit_['chosen']}/n{chosen[2]}_f08/{L}_seed{s}.{ext}", S.OUT / f"texts/{L}_seed{s}.{ext}")


if __name__ == "__main__":
    stage = sys.argv[7]
    if stage != "hashtext": assert os.environ.get("PYTHONHASHSEED") == "0"
    assert not sys.flags.ignore_environment
    setup()
    {"control": control, "hashtext": hashtext, "hashseeds": hashseeds, "fit": fit, "heldout": heldout}[stage]()
