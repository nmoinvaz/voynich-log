"""Compares replayed T389 rows with T389's on every field but secs, then rebuilds T389's tables from the replayed rows plus
T389's rows for the texts not replayed. Writes results/t1000/compare.txt."""
import filecmp, glob, json, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(d):
    return {(r["stage"], r["text"], r["item"]): r for f in sorted(glob.glob(str(d / "*.jsonl")))
            for r in map(json.loads, Path(f).read_text().splitlines())}


old, new = load(ROOT / "results/t389"), load(ROOT / "results/t1000/replay")
out, same = [], 0
for k, r in new.items():
    a, b = ({x: v for x, v in d.items() if x != "secs"} for d in (old[k], r))
    if json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True): same += 1
    else: out.append(f"differs {k}\n  logged   {json.dumps(a)}\n  replayed {json.dumps(b)}")
missing = [k for k in old if k not in new]
out.insert(0, f"rows replayed {len(new)}, identical {same}, differing {len(new) - same}, not replayed {len(missing)}")
out += [f"not replayed {k}" for k in missing]
with tempfile.TemporaryDirectory() as tmp:
    rows = [json.loads(l) for f in ("stage1_a", "stage1_b", "stage2_a", "stage2_b")
            for l in (ROOT / f"results/t389/{f}.jsonl").read_text().splitlines()]
    (Path(tmp) / "all.jsonl").write_text("".join(json.dumps(new.get(k, r)) + "\n" for r in rows for k in [(r["stage"], r["text"], r["item"])]))
    subprocess.run([sys.executable, "-I", "-B", str(ROOT / "scripts/t389_report.py"), tmp, str(Path(tmp) / "all.jsonl")], check=True, capture_output=True)
    for f in ("stage1.md", "stage2.md", "verdicts.md"):
        out.append(f"{f} rebuilt with logged rows for the texts not replayed: {'identical' if filecmp.cmp(Path(tmp) / f, ROOT / 'results/t389' / f, shallow=False) else 'differs'}")
(ROOT / "results/t1000/compare.txt").write_text("\n".join(out) + "\n")
print(out[0])
