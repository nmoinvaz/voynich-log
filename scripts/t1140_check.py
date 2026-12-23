"""T1140 checks on T451's claims about its name sources, and a post-hoc look at full IAU star names. Scores no Voynich label.
Usage: t1140_check.py SCRIPTS DL"""
import json, re, statistics, sys
from pathlib import Path
scripts, dl = sys.argv[1], Path(sys.argv[2])
sys.argv = ["x", ".", str(dl / "bible"), scripts, str(dl)]
sys.path.insert(0, scripts)
import t451_label_names as T  # noqa: E402

for f in ("macer.json", "hortulus.json"):
    txt = json.load(open(dl / "t451_plants" / f))["query"]["pages"][0]["revisions"][0]["slots"]["main"]["content"]
    heads = [m[1] for ln in txt.splitlines() if (m := re.match(r"==\s*[IVXL]+\.\s*(.+?)\s*\.?\s*==\s*$", ln))]
    print(f, "numbered headings", len(heads), "without initium", sum("initium" not in h for h in heads))


def signs(names):
    ws = [w for n in names for w in n]
    p = statistics.mean(map(len, ws)); light = statistics.mean(len(T.abbreviate(w, False)) for w in ws)
    heavy = statistics.mean(len(T.abbreviate(w, True)) for w in ws)
    return len(names), sum(len(n) > 1 for n in names), len(ws), p, light, heavy, 1 - light / p, 1 - heavy / p


plants, stars = T.plant_names(dl), T.star_names(dl)
print("two-word plants", [" ".join(n) for n in plants if len(n) > 1])
rows, full, multi = 0, set(), []
for ln in open(dl / "t451_stars" / "IAU-CSN.txt", encoding="utf-8"):
    if ln.startswith(("#", "$")) or not ln.strip(): continue
    d = re.search(r"\d{4}-\d\d-\d\d", ln)
    m = re.search(r"\sHR\s", ln)
    if not (m and d and d[0] <= "2017-09-05"): continue
    name = ln[:18].strip(); rows += 1
    full.add(tuple(w for w in map(T.norm, T.ascii_lat(name).split()) if w))
    if len(name.split()) > 1: multi.append(name)
full = sorted(full)
print("HR rows", rows, "rows with 2+ words", len(multi), multi)
print("set: names, 2+ words, words, mean plain, light, heavy, light cut, heavy cut")
for k, v in (("plants", plants), ("stars as T451", stars), ("stars full names (post hoc)", full)):
    n = signs(v)
    print(f"{k}: {n[0]}, {n[1]}, {n[2]}, {n[3]:.4f}, {n[4]:.4f}, {n[5]:.4f}, {n[6]:.2%}, {n[7]:.2%}")
