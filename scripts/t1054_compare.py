"""Compare results/t1054/replay with results/t478. Writes compare.tsv (every number) and compare.md (summaries).
Usage: python3.14 -I -B t1054_compare.py"""
import hashlib, json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD, NEW, OUT = ROOT / "results/t478", ROOT / "results/t1054/replay", ROOT / "results/t1054"
NUM = re.compile(r"(?<![A-Za-z_])[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?")


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{path}/{i}")
    else:
        yield path, x


def text_numbers(p):
    return {f"line {i}/{j}": m for i, line in enumerate(p.read_text().splitlines(), 1) for j, m in enumerate(NUM.findall(line))}


def same(a, b):
    return a == b or (isinstance(a, float) and isinstance(b, float) and math.isnan(a) and math.isnan(b))


rows, files = [], []
for old in sorted(OLD.rglob("*")):
    rel = old.relative_to(OLD).as_posix()
    if not old.is_file() or rel in ("plan.md", "text_hashes.txt"): continue
    new = NEW / rel
    if not new.exists(): files.append((rel, "MISSING", 0, 0, 0.0)); continue
    bytes_same = old.read_bytes() == new.read_bytes()
    if rel.endswith(".json"): a, b = (dict(leaves(json.loads(p.read_text()))) for p in (old, new))
    else: a, b = text_numbers(old), text_numbers(new)
    keys = list(a) + [k for k in b if k not in a]
    differ, worst = 0, 0.0
    for k in keys:
        u, v = a.get(k, "absent"), b.get(k, "absent")
        ok = k in a and k in b and same(u, v)
        if not ok:
            differ += 1
            if k in a and k in b and not rel.endswith(".svg"):
                x, y = float(u), float(v)
                worst = max(worst, abs(x - y) / max(abs(x), abs(y)))
        rows.append((rel, k, u, v, "yes" if ok else "NO"))
    files.append((rel, "identical" if bytes_same else "differs", len(keys), differ, worst))

hashes = []
for line in (OLD / "text_hashes.txt").read_text().split("\n"):
    if not line: continue
    want, path = line.split()
    p = NEW / Path(path).relative_to("results/t478")
    got = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "absent"
    hashes.append(want == got)
    rows.append(("text_hashes.txt", path, want, got, "yes" if want == got else "NO"))

(OUT / "compare.tsv").write_text("file\tkey\tT478\treplay\tequal\n" + "".join("\t".join(map(str, r)) + "\n" for r in rows))
md = ["| File | Bytes | Values compared | Differ | Largest relative difference |", "|---|---|---:|---:|---:|"]
md += [f"| `{f}` | {s} | {n} | {d} | {w:.1e} |" if w else f"| `{f}` | {s} | {n} | {d} | - |" for f, s, n, d, w in files]
md += ["", f"Text hashes: {sum(hashes)} of {len(hashes)} match.", f"Values in compare.tsv: {len(rows)}."]
(OUT / "compare.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
for r in [r for r in rows if r[4] == "NO"][:60]: print("DIFF", *r)

# F794 numbers, read from the replay
r = json.loads((NEW / "t478.json").read_text())
print("verdict", r["verdict"], "controls", r["controls"])
print("met", r["met"])
for t, st in r["state"].items():
    print(t, {s: sum(v == s for v in st.values()) for s in ("keeps", "slips", "loses")})
low = []
for p in sorted(NEW.glob("runs_*.json")):
    d = json.loads(p.read_text())
    low += [(x["recovered"], p.name, s) for s, x in d.items() if "recovered" in x]
print("lowest reader", min(low))
for L in "AB":
    d = json.loads((NEW / f"runs_{L}_p100_write.json").read_text())
    print(L, "p1 habit would change", sum(x["habit"]["habit would change the spelling"] for x in d.values()) / len(d))
lr = json.loads((NEW / "L.json").read_text())["latin"]
print("latin z", {L: {k: round(v["z"], 1) for k, v in lr[L].items()} for L in "AB"})
print((NEW / "control_t606_voynich.md").read_text().strip().splitlines()[-1])
