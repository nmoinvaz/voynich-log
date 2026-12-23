"""T1251: compare the replayed T932 files and recompute the numbers T932's README and F1019 quote.
Usage: t1251_compare.py DL REPO (from the worktree root)"""
import csv, re, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t859_surprisal as B
from t918_run import parse

dl, repo = Path(sys.argv[1]), sys.argv[2]
old, new = Path("results/t932"), Path("results/t1251/replay")

for name in ("counts.csv", "controls.csv", "gate.csv", "posthoc.csv", "verdict.txt"):
    a, b = (old / name).read_bytes(), (new / name).read_bytes()
    print("file", name, len(a.splitlines()), "lines", "identical" if a == b else "DIFFERS")

controls = {r["text"]: r for r in csv.DictReader(open(new / "controls.csv"))}
post = list(csv.DictReader(open(new / "posthoc.csv")))
b = np.array([float(r["b"]) for r in post]); nat = np.array([float(r["natural_like"]) for r in post])
one = controls["chain1-latin"]
print("chain1 b", one["b"], "se", one["se"])
print(f"posthoc b mean {b.mean():+.4f} sd {b.std():.4f}; natural-like mean {nat.mean():.4f}; above .10: {(nat > .10).sum()} of {len(nat)}")
print(f"chain1 b distance in sd {(float(one['b']) - b.mean()) / b.std():+.2f}")

naibbe = [w for l in B.naibbe(repo) for w in l]
print("naibbe words", len(naibbe), "second stretch", len(naibbe[int(.4 * len(naibbe)):][:23039]))
print("bible languages", len(B.NAT), "bible texts", sum(r["row"] == "bible" for r in controls.values()))

for reading in ("ZL3b", "IT2a"):
    text = (dl / f"ivtff/{reading}-n.txt").read_text(encoding="utf-8")
    meta = {h[1]: dict(re.findall(r"\$(\w)=(\w+)", h[2])) for h in re.finditer(r"^<(f\w+)>\s*<!(.*)>", text, re.M)}
    ploci = {m[1] for m in re.finditer(r"^<(f\w+)\.\d+,[@+*=~&]?P\w*>", text, re.M)}
    out = sorted(p for p in ploci if meta.get(p, {}).get("L") not in ("A", "B"))
    kept = parse(text)[1]
    print(reading, "P-locus pages with no A/B tag", len(out), "fRos kept", "fRos" in kept, " ".join(out))
