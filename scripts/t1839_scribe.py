"""T1839: T1836's joining step, made weak, on a stricter four-table chart. Plan: results/t1839/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1839_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL control|hashseeds|fit|heldout"""
import json, os, shutil, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1836_scribe as T  # noqa: E402

P, S, SC = T.P, T.S, T.SC
J_GRID, Q_GRID, TABLES = (.05, .1, .15, .2), (.8, .9), 4
GRID = [("join", j, TABLES, q) for j in J_GRID for q in Q_GRID]
T535, T1835, T1836 = T.T535, T.T1835, ("join", .5, TABLES, .5)
BESIDE = [T535, T1835, T1836]
BARE = [("none", 0.0, TABLES, q) for q in Q_GRID]
CONTROL = (*T1836, "B", 700)
LEVER = [("none", 0.0, TABLES, .8), ("join", .05, TABLES, .8), ("join", .2, TABLES, .8), ("join", .05, TABLES, .9)]
WRONG = [("join", .05, TABLES, .8), ("join", .2, TABLES, .9)]
SET_ORDER = [("join", .2, TABLES, .8), ("join", .1, TABLES, .9)]
PASS = ("positive", "measure", "reach", "negative")
ZL_SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
RES = HERE.parent / "results"
load, plain, key, name = T.load, T.plain, T.key, T.name


def on690(c): return (*c, "B", 690)


def control():
    zl = [Path(sys.argv[1]) / "voynich_20261028/data/ZL3b-n.txt", Path(sys.argv[4]) / "ivtff/ZL3b-n.txt"]
    assert [S.sha(p) for p in zl] == [ZL_SHA] * 2, "ZL3b-n.txt is not the planned file"
    old = load(RES / "t1836/heldout.json")
    _, x, more = T.fresh(T.score_text, CONTROL)
    x, more, k = plain(x), plain(more), key(CONTROL)
    fields = {f: f in x and f in old["texts"][k] and x[f] == old["texts"][k][f] for f in sorted(x.keys() | old["texts"][k].keys())}
    voy = plain(S.voynich("B")) == old["voynich"]["B"]
    out = {"positive": all(fields.values()) and more == old["extra"][k] and voy, "fields": fields,
           "extra_equal": more == old["extra"][k], "voynich_B": voy, "text": x, "extra": more}
    if not out["positive"]:
        S.dump("control.json", out)
        sys.exit("positive control failed")
    print("positive control passed", flush=True)
    measure = {"latin": T.LATIN, **{L: T.excess(SC.structure(L)) / T.LATIN for L in "AB"}}
    measure_ok = f"{T.LATIN:+.4f}" == "+0.1018" and f"{measure['A']:.0%} {measure['B']:.0%}" == "27% 18%"
    lever = {name(*c): T.fresh(T.score_text, on690(c)) for c in LEVER}
    obey = {k: v[2]["obeys"]["join"] for k, v in lever.items()}
    hashes = {k: v[1]["lines_sha256"] for k, v in lever.items()}
    rising = [obey[name(*c)] for c in LEVER[:3]]
    reach = rising == sorted(set(rising)) and len(set(hashes.values())) == len(LEVER)
    wrong = {key(on690(c)): T.fresh(T.wrong_key, on690(c)) for c in WRONG}
    out |= {"measure": measure_ok, "junction_measure": measure, "reach": reach, "join_obeys": obey,
            "lever_lines_sha256": hashes, "negative": max(wrong.values()) < .5, "wrong_key_reader": wrong}
    S.dump("control.json", out)
    print(json.dumps({k: v for k, v in out.items() if k not in ("text", "extra", "fields")}, indent=1))
    sys.exit(0 if all(out[k] for k in PASS) else 1)


def passed():
    ctl = load(S.OUT / "control.json")
    assert all(ctl[k] for k in PASS), "a control failed"
    return ctl


def hashtext():
    """The two set-order texts written and scored under the caller's PYTHONHASHSEED."""
    res = {}
    for c in SET_ORDER:
        _, x, more = T.fresh(T.score_text, on690(c))
        res[key(on690(c))] = {"text": x, "extra": more}
    print(json.dumps({"texts": res, "voynich_B": S.voynich("B")}))


def hashseeds():
    ctl = passed()
    res = {}
    for k in "01234":
        args = [*sys.argv[1:3], str(T.BASE / f"hash{k}"), *sys.argv[4:7], "hashtext"]
        r = subprocess.run([sys.executable, "-P", "-s", "-B", __file__, *args], env=os.environ | {"PYTHONHASHSEED": k},
                           capture_output=True, text=True, check=True)
        res[k] = json.loads(r.stdout.splitlines()[-1])
        print("PYTHONHASHSEED", k, "identical" if res[k] == res["0"] else "DIFFERS", flush=True)
    c = SET_ORDER[0]
    assert res["0"]["texts"][key(on690(c))]["text"]["lines_sha256"] == ctl["lever_lines_sha256"][name(*c)]
    same = {k: res[k] == res["0"] for k in "1234"}
    S.dump("hashseeds.json", {"identical_to_seed_0": same, "texts": res["0"]["texts"],
                              "differing": {k: res[k] for k, v in same.items() if not v}})


def share_band():
    """Voynich B whole-word share of the link and half-width of its band."""
    v = T.excess(SC.structure("B")) / T.LATIN
    return v, .25 * v


def cell(c, L, texts, extra, seeds):
    out = T.cell(c, L, texts, extra, seeds)
    if "in_band" in out:
        v, w = share_band()
        out["in_band"]["share"] = abs(out["junction_share"] - v) <= w
    return out


def rank(c): return c["misses"], c["outside"], c["off"], c["j"], c["q"]


def both(c): return c["eligible"] and c["in_band"]["edge"] and c["in_band"]["wordmi"]


def same_as(path, texts, extra, cells, L, seeds):
    """Which texts of these cells equal the committed run's, extra measures included where it has them."""
    old = load(path)
    same = {}
    for c in cells:
        for s in seeds:
            k = key((*c, L, s))
            stem = k if k in old["texts"] else f"{L}_n{c[2]}_q{round(c[3] * 100):03d}_seed{s}"
            same[k] = plain(texts[k]) == old["texts"][stem] and ("extra" not in old or plain(extra[k]) == old["extra"][stem])
    return same


def fit():
    passed()
    cells_ = [*GRID, *BESIDE, *BARE]
    texts, extra = T.pooled([(*c, "B", s) for c in cells_ for s in P.FIT])
    cells = {name(*c): cell(c, "B", texts, extra, P.FIT) for c in cells_}
    same = same_as(RES / "t1836/fit.json", texts, extra, BESIDE, "B", P.FIT)
    same |= same_as(RES / "t1835/fit.json", texts, extra, BARE, "B", P.FIT)
    elig = [name(*c) for c in GRID if cells[name(*c)]["eligible"]]
    chosen = min(elig, key=lambda k: rank(cells[k])) if elig else None
    S.dump("fit.json", {"voynich": {L: S.voynich(L) for L in "AB"}, "bands": {**T.bands(), "share": share_band()},
                        "texts": texts, "extra": extra, "cells": cells, "reproduced": same, "eligible": elig,
                        "both_in_band": [k for k in elig if both(cells[k])], "chosen": chosen})
    print("eligible", len(elig), "chosen", chosen)
    assert all(same.values()), "a cell beside the grid differs from its committed values"


def parts(k):
    """The cell tuple a fit.json name stands for."""
    arm, j, n, q = k.split("_")
    return arm, int(j[1:]) / 100, int(n[1:]), int(q[1:]) / 100


def verdict(res, extra, chosen, fit_both):
    mine = [res[key((*chosen, "B", s))] for s in P.SEEDS]
    if any("undecodable" in x or x["recovered"] < .99 for x in mine): return {"verdict": "undecided"}
    c, base = (cell(x, "B", res, extra, P.SEEDS) for x in (chosen, T1835))
    core = c["in_band"]["edge"] and c["in_band"]["wordmi"]
    fewer = c["misses"] <= base["misses"]
    other = "refuted" if not core and not fit_both else "mixed"
    return {"verdict": "supported" if core and fewer and c["in_band"]["share"] else other,
            "verdict_without_share": "supported" if core and fewer else other,
            "in_band": c["in_band"], "chosen_misses": c["misses"], "t1835_misses": base["misses"],
            "fit_cells_with_both_in_band": fit_both}


def heldout():
    passed()
    fit_ = load(S.OUT / "fit.json")
    assert fit_["chosen"], "no eligible cell"
    chosen = parts(fit_["chosen"])
    cells = [chosen, *BESIDE]
    res, extra = T.pooled([(*c, L, s) for c in cells for L in "BA" for s in P.SEEDS])
    same = {}
    for L in "BA": same |= same_as(RES / "t1836/heldout.json", res, extra, BESIDE, L, P.SEEDS)
    meds = {L: {name(*c): cell(c, L, res, extra, P.SEEDS) for c in cells} for L in "AB"}
    S.dump("heldout.json", {"chosen": fit_["chosen"], "voynich": {L: S.voynich(L) for L in "AB"}, "texts": res,
                            "extra": extra, "cells": meds, "reproduced": same,
                            "verdict": verdict(res, extra, chosen, fit_["both_in_band"])})
    assert all(same.values()), "a cell beside the grid differs from T1836's committed values"
    (S.OUT / "texts").mkdir(exist_ok=True)
    for L in "BA":
        for s in P.SEEDS:
            for ext in ("lines.jsonl", "layout.json"):
                shutil.copyfile(T.BASE / f"{fit_['chosen']}/n{TABLES}_f08/{L}_seed{s}.{ext}", S.OUT / f"texts/{L}_seed{s}.{ext}")


if __name__ == "__main__":
    stage = sys.argv[7]
    if stage != "hashtext": assert os.environ.get("PYTHONHASHSEED") == "0"
    assert not sys.flags.ignore_environment
    T.setup()
    {"control": control, "hashtext": hashtext, "hashseeds": hashseeds, "fit": fit, "heldout": heldout}[stage]()
