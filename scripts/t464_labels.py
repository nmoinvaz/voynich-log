"""T464(a): Timm-style self-citation filling the real label slots of ZL3b. Plan: results/t464/plan.md. Runs only if
controls.json says the controls passed. Work is a list of jobs split over parts.
Usage: t464_labels.py REPO BIBLES WORK DL OUT_DIR STAGE PART NPARTS [exploratory]   (STAGE: grid | product | rerun | running)"""
import json, random, statistics, sys, itertools
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import t464_lib as L  # noqa: E402
from t464_controls import slots_of, setup_gen  # noqa: E402

REAL_M1 = None

def score(fill, slots):
    """Hapax measures over generated labels (list of word lists), aligned with slots."""
    whole = [L.lab_str(ws) for ws in fill]; words = ["".join(w) for ws in fill for w in ws]
    a, b = L.hapax(whole), L.hapax(words)
    return {"M1": a["type"], "tok": a["tok"], "word": b["type"], "N": a["N"], "V": a["V"]}

def run_setting(tab, cf, base, over, slots, seeds, seed0):
    st = dict(base); st.update(over); st["force_len"] = over.get("force_len", True)
    outs = []
    for s in range(seeds):
        g = L.Gen(tab, cf, random.Random(seed0 + s), **st)
        outs.append(score(g.fill(slots), slots))
    m = {k: statistics.mean(o[k] for o in outs) for k in outs[0]}
    m["M1_min"] = min(o["M1"] for o in outs); m["M1_max"] = max(o["M1"] for o in outs); m["M1_sd"] = statistics.stdev(o["M1"] for o in outs) if seeds > 1 else 0
    return m

MIX = {"default": (.5, .2, .3), "replace only": (1, 0, 0), "add/remove only": (0, 1, 0), "combine/split only": (0, 0, 1), "equal thirds": (1, 1, 1)}
KEYS = dict(
    p_suggest=[0, .2, .3, .4, .6, .8], mix=list(MIX), p_reuse_last=[0, .1, .3], max_repeat=[1, 3, 0],
    can_follow=["curveline", None], source=["page", "uniform", "text"], force_len=[True, False])

def to_over(d):
    o = {}
    for k, v in d.items():
        if k == "mix": o["p_replace"], o["p_addrem"], o["p_combsplit"] = MIX[v]
        elif k == "source":
            if v == "uniform": o["source"] = "page"; o["lam"] = None
            else: o["source"] = v
        else: o[k] = v
    return o

DEFAULT = dict(p_suggest=.4, mix="default", p_reuse_last=None, max_repeat=3, can_follow="curveline", source="page", force_len=True)

if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5])
    stage, part, nparts = sys.argv[6], int(sys.argv[7]), int(sys.argv[8])
    vx.setup(repo, dl)
    expl = len(sys.argv) > 9 and sys.argv[9] == "exploratory"
    if not json.load(open(out / "controls.json"))["ok"] and not expl: sys.exit("controls failed: labels not scored")
    if expl: out = out / "exploratory"; out.mkdir(exist_ok=True)
    frozen = json.load(open(out.parent / "frozen.json" if expl else out / "frozen.json"))
    loci = L.load(dl / "ivtff/ZL3b-n.txt"); run = [x for x in loci if x["typ"][0] == "P" and x["ok"]]
    words = [w for x in run for w in x["words"]]
    tab, cf, base = setup_gen(frozen, words, [x["words"] for x in run])
    # documented keys sit at header values unless the calibration moved them
    for k, v in dict(p_suggest=.4, p_replace=.5, p_addrem=.2, p_combsplit=.3, max_repeat=3, can_follow="curveline", source="page").items(): base.setdefault(k, v)
    DEFAULT["p_reuse_last"] = base["p_reuse_last"]; DEFAULT["p_suggest"] = base["p_suggest"]
    lab = slots_of(loci, "label"); ring = [s for s in slots_of(loci, "label") + slots_of(loci, "ring")]
    jobs = []
    if stage == "grid":
        jobs.append(("default", dict(DEFAULT), 100))
        for k, vals in KEYS.items():
            for v in vals:
                if v == DEFAULT[k]: continue
                jobs.append((f"{k}={v}", dict(DEFAULT, **{k: v}), 30))
    elif stage == "product":
        rs = random.Random(6464)
        for i in range(300):
            d = {k: rs.choice(v) for k, v in KEYS.items()}; jobs.append((f"prod{i}", d, 4))
    elif stage == "rerun":
        best = []
        for f in sorted(out.glob("product_*.json")): best += json.load(open(f))
        best.sort(key=lambda r: -r["M1"]); jobs = [(r["name"] + "_rerun", r["setting"], 30) for r in best[:5]]
    elif stage == "running":
        pass
    res = []
    if stage == "running":
        rslots = slots_of(loci, "run"); real_w = ["".join(w) for s in rslots for w in s["words"]]
        cands = {"default": dict(DEFAULT)}
        for f in sorted(out.glob("rerun_*.json")):
            for r in json.load(open(f)): cands[r["name"]] = r["setting"]
        jl = sorted(cands.items()); jl = [j for i, j in enumerate(jl) if i % nparts == part]
        for name, d in jl:
            st = dict(base); st.update(to_over(d)); st["force_len"] = True
            vals = []
            for seed in range(5):
                g = L.Gen(tab, cf, random.Random(900 + seed), **st); fl = g.fill(rslots); ws = ["".join(w) for x in fl for w in x]
                vals.append((L.hapax(ws)["type"], statistics.mean(L.hapax(random.Random(i).sample(ws, 860))["type"] for i in range(100))))
            res.append({"name": name, "setting": d, "whole": statistics.mean(v[0] for v in vals), "r860": statistics.mean(v[1] for v in vals)})
    else:
        for i, (name, d, seeds) in enumerate(jobs):
            if i % nparts != part: continue
            m = run_setting(tab, cf, base, to_over(d), lab, seeds, 5000 + 97 * i)
            m.update(name=name, setting=d, seeds=seeds); res.append(m)
            print(name, round(m["M1"], 3), flush=True)
        if stage == "grid" and part == 0:
            mm = run_setting(tab, cf, base, to_over(dict(DEFAULT)), ring, 30, 777)
            res.append(dict(name="label+ring fill, default", setting=DEFAULT, **mm, seeds=30))
    json.dump(res, open(out / f"{stage}_{part}.json", "w"), indent=1)
