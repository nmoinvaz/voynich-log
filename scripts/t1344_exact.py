"""T1344, after the blind pass: full-precision comparison with T689's .json outputs and its plan hash.

Usage: t1344_exact.py RECOUNT_DIR
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "results/t689"
src = Path(sys.argv[1])
R = {k: json.loads((src / f"{k}.json").read_text()) for k in ("cells", "draws", "loqo")}
n, diffs = 0, []


def same(name, a, b):
    global n
    n += 1
    if (abs(a - b) > 1e-9) if isinstance(a, float) else a != b:
        diffs.append((name, a, b))


for r in ("ZL3b", "IT2a"):
    for cell, v in json.loads((ROOT / f"score_{r}.json").read_text()).items():
        m, i1, i3 = R["cells"][f"{r} {cell}"], v["items"]["1"], v["items"]["3"]
        same(f"{r} {cell} gain", i1["gain"], m["item1"]["gain"])
        same(f"{r} {cell} best", i1["best"], [m["item1"]["a"], m["item1"]["b"]])
        same(f"{r} {cell} bits", i1["best_v"], m["item1"]["bits"])
        same(f"{r} {cell} z", i3["f_given_rest"], m["item3"]["z"])
        same(f"{r} {cell} reverse z", i3["rest_given_f"], m["item3"]["rz"])
    for f in sorted(ROOT.glob(f"resample_{r}_*.json")):
        for cell, v in json.loads(f.read_text()).items():
            for k, (t, m) in enumerate(zip(v["rows"], R["draws"][f"{r} {cell}"], strict=True)):
                name = f"{r} {cell} draw {k}"
                same(name + " words", t["words"], m["words"])
                same(name + " gain", t["gain"], m["item1"]["gain"])
                same(name + " z", t["f"], m["item3"]["z"])
                same(name + " item1 positive", t["p1"], m["item1"]["pos"])
                same(name + " item3 positive", t["p3"], m["item3"]["pos"])
    for f in sorted(ROOT.glob(f"loqo_{r}_*.json")):
        for cell, v in json.loads(f.read_text()).items():
            for q, t in v.items():
                m = R["loqo"][f"{r} {cell} {q}"]
                same(f"{r} {cell} drop {q} gain", t["gain"], m["item1"]["gain"])
                same(f"{r} {cell} drop {q} z", t["f"], m["item3"]["z"])
print(f"{n} values compared, {len(diffs)} differ")
for d in diffs:
    print(*d)
frozen = (ROOT / "plan.sha256").read_text().split()[0]
print("plan.md hash matches plan.sha256:", frozen == hashlib.sha256((ROOT / "plan.md").read_bytes()).hexdigest())
