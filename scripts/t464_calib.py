"""T464 calibration of the undocumented knobs of the reimplemented generator against Timm's saved running text only.
No label slot is used. Random search; each setting scored by the largest deviation over four hapax numbers.
Usage: t464_calib.py REPO BIBLES WORK DL OUT_DIR PART NPARTS [ROUND]"""
import json, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
import t464_lib as L  # noqa: E402

TARGET = None
def targets(tw, rnd):
    h = L.hapax(tw); pg = [tw[i:i + 300] for i in range(0, len(tw) - 299, 300)]
    return (h["type"], h["tok"], statistics.mean(L.hapax(p)["type"] for p in pg), statistics.mean(L.hapax(rnd.sample(tw, 860))["type"] for _ in range(200)))

def measure(ws, rnd):
    h = L.hapax(ws); pg = [ws[i:i + 300] for i in range(0, len(ws) - 299, 300)]
    return (h["type"], h["tok"], statistics.mean(L.hapax(p)["type"] for p in pg), statistics.mean(L.hapax(rnd.sample(ws, 860))["type"] for _ in range(100)))

SPACE = dict(p_novel=[1, .6, .4, .3, .2, .12, .08], p_copy=[0, .05, .1, .2, .3], lam=[3, 8, 20, 60], p_global=[0, .2, .5],
             top_n=[10, 20, 40, 100], flat=[False, True], tokw=[False, True], p_reuse_last=[0, .1, .3])
SPACE2 = dict(p_novel=[.5, .4, .3, .25, .2, .15, .12], p_copy=[0, .05, .1, .15, .2, .3], lam=[3, 8, 20, 60], p_global=[0, .2, .5, .8],
              top_n=[10, 20, 30, 60], flat=[False, True], tokw=[False, True], p_reuse_last=[0, .1, .3, .5], max_glyphs=[6, 7, 8, 10, 12],
              p_suggest=[.4, .3, .5], max_repeat=[3])

if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    part, nparts = int(sys.argv[6]), int(sys.argv[7])
    vx.setup(repo, dl)
    loci = L.load(dl / "ivtff/ZL3b-n.txt"); run = [x for x in loci if x["typ"][0] == "P" and x["ok"]]
    words = [w for x in run for w in x["words"]]; cf = L.CanFollow([x["words"] for x in run])
    tgt = targets(vx.timm(), random.Random(0)); rows = []
    rnd_no = int(sys.argv[8]) if len(sys.argv) > 8 else 1
    rs = random.Random(1000 * rnd_no)
    settings = [{k: rs.choice(v) for k, v in (SPACE if rnd_no == 1 else SPACE2).items()} for _ in range(240)]
    if rnd_no == 3:
        import glob
        prev = sorted((r for f in glob.glob(str(out / "calib_r2_*.json")) for r in json.load(open(f))["rows"]), key=lambda r: r["maxdev"])[:8]
        EXT = dict(SPACE2, p_novel=[.5, .4, .35, .3, .25, .2, .15], p_copy=[.1, .15, .2, .25, .3, .4], lam=[2, 3, 5, 8, 20], p_global=[.2, .35, .5, .65, .8],
                   top_n=[10, 15, 20, 30], max_glyphs=[5, 6, 7, 8], p_reuse_last=[0, .1, .3])
        settings = []
        for _ in range(240):
            b = dict(rs.choice(prev)["setting"])
            for k in b:
                if rs.random() < .35: b[k] = rs.choice(EXT[k])
            settings.append(b)
    tabs = {}
    for i, st in enumerate(settings):
        if i % nparts != part: continue
        key = (st["top_n"], st["tokw"])
        if key not in tabs: tabs[key] = L.Tables(words, top_n=st["top_n"], tokw=st["tokw"])
        res = []
        for seed in range(3):
            g = L.Gen(tabs[key], cf, random.Random(seed), **{k: v for k, v in st.items() if k not in ("top_n", "tokw")})
            ws = ["".join(w) for l in g.text(2200) for w in l][:10832]
            res.append(measure(ws, random.Random(seed + 7)))
        m = tuple(statistics.mean(r[j] for r in res) for j in range(4))
        rows.append({"setting": st, "stats": m, "maxdev": max(abs(a - b) for a, b in zip(m, tgt))})
    rows.sort(key=lambda r: r["maxdev"])
    json.dump({"target": tgt, "rows": rows}, open(out / (f"calib_{part}.json" if rnd_no == 1 else f"calib_r{rnd_no}_{part}.json"), "w"), indent=1)
    print("target", [round(x, 3) for x in tgt]); [print(round(r["maxdev"], 3), [round(x, 3) for x in r["stats"]], r["setting"]) for r in rows[:5]]
