"""T719: expected detection per hand and half before the gate runs, from T690's gate files (shuffled text only) and the calibrated strengths.
Model: a half's planted value in base i = its unplanted value + T690's paired plant shift scaled to the new strength
(same-glyph: linear in q; MI: by the pooled ratio of planted MI z at the calibrated mix to that at mix .5).
Usage: python3 -I -B t719_expect.py RESULTS_DIR   (writes expect.md)"""
import json, sys
from pathlib import Path
R = Path(sys.argv[1]); T690 = R.parent / "t690"
sys.path.insert(0, str(Path(__file__).resolve().parent))
CELLS = {"1": "A", "2": "B", "3": "B", "5": "B", "A-1": "A"}


def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p / 100; f = int(k)
    return v[f] + (v[min(f + 1, len(v) - 1)] - v[f]) * (k - f)


md = ["| Reading | Hand | MI bar | Expected MI plant found /20 | Same bar | Expected same plant found /20 |", "|---|---|---:|---:|---:|---:|"]
for rd in ("ZL3b", "IT2a"):
    for c, lang in CELLS.items():
        g = json.loads((T690 / f"gate_{rd}_{c}.json").read_text())
        cm = json.loads((R / f"calib_{rd}_{lang}_mi.json").read_text()); cs = json.loads((R / f"calib_{rd}_{lang}_same.json").read_text())
        fr = g["fresh"]
        un_mi = [f["unplanted"]["mi_z"] for f in fr]; un_s = [f["unplanted"]["same_z"] for f in fr]
        bm, bs = pct(un_mi, 95), pct(un_s, 5)
        r_mi = (cm["planted_mean"] - cm["base_mean"]) / (cm["log"][0]["mean"] - cm["base_mean"])
        r_s = cs["strength"] / g["q_avoid"]
        mi = [u + (f["table"]["mi_z"] - u) * r_mi for u, f in zip(un_mi, fr)]
        sm = [u + (f["avoid"]["same_z"] - u) * r_s for u, f in zip(un_s, fr)]
        md.append(f"| {rd} | {c} | {bm:.2f} | {sum(x > bm for x in mi)} | {bs:.2f} | {sum(x < bs for x in sm)} |")
(R / "expect.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
