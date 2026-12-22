"""T720 fixture, pooled calibration and gate runs. Plan: results/t720/plan.md.
Usage: t720_gate.py REPO BIBLES SCRIPTS DL OUTDIR fixture [--mutate=plant]
       t720_gate.py ... calib6 | calib10
       t720_gate.py ... g6 READING GROUP KIND      KIND: neg | half | full   -> gate6_READING_GROUP_KIND.jsonl
       t720_gate.py ... g10 READING CELL           -> gate10_READING_CELL.jsonl (neg and half rows)"""
import json, random, statistics, sys
from pathlib import Path
ARGS = sys.argv[:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t720_lib as T  # noqa: E402
GT, C, P = T.GT, T.C, T.P
MUTATE = any(a == "--mutate=plant" for a in ARGS)


def g6(repo, outd, reading, group, kind):
    L = C.by_hand(repo, reading)[group]; row0 = dict(item=6, reading=reading, group=group, kind=kind, lines=len(L))
    frac = cal = None
    if kind != "neg": frac, cal = GT.calibrate(L, GT.TARGET[kind])
    with open(outd / f"gate6_{reading}_{group}_{kind}.jsonl", "w") as out:
        for i in range(T.NRUN):
            base = GT.shuffled_base(L, T.SEED6["neg"] + i)
            text = base if kind == "neg" else GT.plant(base, frac, T.SEED6[kind] + i)
            m = GT.measure(text); m.update(row0, run=i, frac=frac, cal_added=cal)
            out.write(json.dumps(m) + "\n"); out.flush(); print(reading, group, kind, i, round(m["peak"], 3), round(m["z0"], 1), flush=True)


def g10(repo, outd, reading, cell):
    group, lg = T.CELLS10[cell]; ws = T.cell_words(C.by_hand(repo, reading)[group], lg); cal = json.loads((outd / "calib10.json").read_text())
    q = cal[lg]["q"]; row0 = dict(item=10, reading=reading, cell=cell, group=group, layout=lg, words=len(ws), q=q)
    if len(ws) <= T.EL.N:
        (outd / f"gate10_{reading}_{cell}.jsonl").write_text(json.dumps(dict(row0, note="151+ words needed")) + "\n"); return
    with open(outd / f"gate10_{reading}_{cell}.jsonl", "w") as out:
        for i in range(T.NRUN):
            base = T.shuffle_words(ws, T.SEED10["base"] + i); plant = T.restore(ws, base, q, T.SEED10["restore"] + i)
            out.write(json.dumps(dict(row0, run=i, base=T.value10(base), half=T.value10(plant))) + "\n"); out.flush()
            print(reading, cell, i, flush=True)


def pct_check():
    xs = [i * i for i in range(20)][::-1]
    return abs(T.pct95(xs) - 325.85) < 1e-9  # numpy.percentile(xs, 95) = 325.85


def fixture(repo):
    ok = True
    def chk(name, c, info=""):
        nonlocal ok; ok &= bool(c); print(("PASS " if c else "FAIL ") + name, info, flush=True)
    G = C.by_hand(repo, "ZL3b"); T668 = {"1": 1477, "2": 1227, "3": 1180, "5": 94, "A-1": 80}
    chk("hand line counts equal T668's", all(len(G[k]) == v for k, v in T668.items()), {k: len(G[k]) for k in T668})
    chk("percentile helper equals numpy's linear 95th", pct_check())
    ws = T.cell_words(G["2"], "B"); b = T.shuffle_words(ws, 1)
    chk("base keeps length and glyph multiset of every word", all(len(x) == len(y) and sorted(x) == sorted(y) for x, y in zip(ws, b)))
    chk("base differs from the text", any(x != y for x, y in zip(ws, b)))
    q = 0. if MUTATE else .5; pl = T.restore(ws, b, q, 2)
    chk("plant takes each word from the original or the base", all(p == o or p == s for p, o, s in zip(pl, ws, b)))
    share = sum(p == o for p, o, s in zip(pl, ws, b) if o != s) / max(1, sum(o != s for o, s in zip(ws, b)))
    chk("plant restores about the share q of changed words", abs(share - .5) < .03, round(share, 3))
    chk("q = 1 gives the text, q = 0 gives the base", T.restore(ws, b, 1., 3) == ws and T.restore(ws, b, 0., 3) == b)
    v0, v1, vq = T.value10(b), T.value10(ws), T.value10(pl)
    chk("planted value lies between base and real", v0 < vq < v1, (round(v0, 3), round(vq, 3), round(v1, 3)))
    L = G["1"]; bs = GT.shuffled_base(L, 1)
    chk("item 6 base keeps first words and lengths", all(len(x[2]) == len(y[2]) and x[2][0] == y[2][0] for x, y in zip(L, bs)))
    f = 0. if MUTATE else .006; pl6 = GT.plant(bs, f, 5)
    chk("item 6 plant raises the fast peak", GT.fast_peak(pl6) > GT.fast_peak(bs) + .005, (round(GT.fast_peak(bs), 4), round(GT.fast_peak(pl6), 4)))
    print("FIXTURE", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)


def calib6(repo, outd):
    L = C.by_hand(repo, "ZL3b")["all"]; bases = [GT.shuffled_base(L, 720500 + i) for i in range(6)]
    real = GT.measure(L); b = statistics.mean(GT.measure(x)["peak"] for x in bases)
    frac, added = GT.calibrate(L, GT.TARGET["half"])
    pl = [GT.measure(GT.plant(x, frac, 721500 + i))["peak"] for i, x in enumerate(bases)]
    half = (b + real["peak"]) / 2; v = statistics.mean(pl)
    res = dict(real_peak=real["peak"], real_z0=real["z0"], base=b, halfway=half, frac=frac, cal_added=added, planted=v, planted_each=pl,
               rel_err=abs(v - half) / half, ok=abs(v - half) <= .10 * half, repro=abs(real["peak"] - .0529) < .0006 and round(real["z0"], 1) == 7.1)
    (outd / "calib6.json").write_text(json.dumps(res, indent=1)); print(res)


def calib10(repo, outd):
    L = C.by_hand(repo, "ZL3b")["all"]; res = {}
    for lg in "AB":
        res[lg] = T.calibrate10(T.cell_words(L, lg)); res[lg]["repro"] = abs(res[lg]["real"] - T.LOGGED[lg]) < .0006
    (outd / "calib10.json").write_text(json.dumps(res, indent=1)); print(res)


if __name__ == "__main__":
    repo, outd = Path(ARGS[1]).resolve(), Path(ARGS[5]); P.setup(ARGS[1], ARGS[2], ARGS[4]); outd.mkdir(parents=True, exist_ok=True); mode = ARGS[6]
    if mode == "fixture": fixture(repo)
    elif mode == "calib6": calib6(repo, outd)
    elif mode == "calib10": calib10(repo, outd)
    elif mode == "g6": g6(repo, outd, *ARGS[7:10])
    elif mode == "g10": g10(repo, outd, *ARGS[7:9])
