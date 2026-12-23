"""T1145: compare the replay in results/t1145/replay with results/t457. Usage: python -I -B t1145_compare.py OLD NEW > compare.md"""
import hashlib, json, statistics as st, sys
from pathlib import Path
OLD, NEW = Path(sys.argv[1]), Path(sys.argv[2])
load = lambda d, n: json.loads((d / n).read_text())
rows, bad = [], []


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def item(name, quoted, old, new):
    ok = old == new
    rows.append((name, quoted, old, new, "same" if ok else "DIFFERS"))
    if not ok:
        bad.append(name)


print("## Every JSON file with a twin: all leaf values\n\n| File | Bytes identical | Leaf values | Differing |\n|---|---|---|---|")
for f in sorted(OLD.glob("*.json")):
    o, n = f.read_bytes(), (NEW / f.name).read_bytes()
    lo, ln = dict(leaves(json.loads(o))), dict(leaves(json.loads(n)))
    diff = [k for k in lo if lo[k] != ln.get(k)] + [k for k in ln if k not in lo]
    print(f"| {f.name} | {'yes' if o == n else 'no'} | {len(lo)} | {', '.join(diff) or 0} |")

C0, C1, V0, V1 = load(OLD, "controls.json"), load(NEW, "controls.json"), load(OLD, "score_voynich.json"), load(NEW, "score_voynich.json")
K = "hand x section"
for k, q in (("ari", ".6276"), ("against_released_topics", "1.0 (>= .95)"), ("equal_pages", "225"), ("released_ari", ".6276")):
    v0, v1 = C0["C1"][k], C1["C1"][k]
    item(f"C1 {k}", q, v0 if k != "ari" else v0[K], v1 if k != "ari" else v1[K])
for c, q in (("C3", ".198 / .132 to .284 / pass"), ("C4", ".188 / .039 to .634 / fail"), ("C5", ".507 / .118 to .638 / fail")):
    for k in ("median", "min", "max", "pass"):
        item(f"{c} {k}", q if k == "median" else "", C0[c][k], C1[c][k])
    item(f"{c} all 20 values", "", C0[c]["values"], C1[c]["values"])
for part, q in (("as published", ".6276"), ("line joins fixed", ".528")):
    item(f"Voynich {part} ARI", q, V0[part][K], V1[part][K])
    for k in ("mean", "q95", "max", "p"):
        item(f"Voynich {part} quire null {k}", {"as published": {"mean": ".057", "q95": ".147", "max": ".339", "p": ".0001"}}.get(part, {}).get(k, ""), V0[part]["null"][k], V1[part]["null"][k])
for a, q in (("D", ".052 / .014 to .157 / 0 / 8"), ("DX", ".028 / -.009 to .088 / 0 / 2"), ("C", ".003 / -.013 to .028 / 0 / 0"), ("Q", ".022 / -.002 to .051 / 0 / 5"),
             ("L", ".037 / -.015 to .086 / 0 / 12"), ("N", ".113 / .002 to .413 / 1 / 9"), ("V", ".110 / .057 to .181 / 0 / 18"), ("U", ".088 / -.012 to .285 / 0 / 7")):
    def stat(d):
        r = load(d, f"score_{a}.json")["runs"]
        v = [x[K] for x in r]
        return f"{st.median(v):.3f} / {min(v):.3f} to {max(v):.3f} / {sum(x >= .4 for x in v)} / {sum(x['null']['p'] < .05 for x in r)}"
    item(f"Arm {a}: median / range / runs >= .4 / null p < .05", q, stat(OLD), stat(NEW))
    item(f"Arm {a}: all 20 ARI values", "", [x[K] for x in load(OLD, f"score_{a}.json")["runs"]], [x[K] for x in load(NEW, f"score_{a}.json")["runs"]])
D0, D1 = load(OLD, "diagnose.json"), load(NEW, "diagnose.json")
for name, path, q in (("shared vocabulary Voynich", ("shared vocabulary", "Voynich"), ".244 / .123 / .092"), ("ideal clusters", ("ideal clusters",), ".749 / .514 / 1"),
                      ("D against DX", ("D against DX",), "74% / p .009"), ("C4 hand 1 herbal pages in main topic", ("C4", "hand 1 herbal pages in its main topic"), "48%"),
                      ("Voynich hand 1 herbal pages in main topic", ("Voynich", "hand 1 herbal pages in its main topic"), "84%"), ("C5 other pages in hand 1's topic", ("C5", "other pages in that topic"), "14%")):
    g = lambda d: __import__("functools").reduce(lambda x, k: x[k], path, d)
    item(name, q, g(D0), g(D1))
item("quire-null code equals scikit-learn on 200 orders", "", D0["null code equals scikit-learn on 200 orders"], D1["null code equals scikit-learn on 200 orders"])
item("t457.md results table (13 rows)", "", (OLD / "t457.md").read_text().split("| Text | Median")[1].split("\n\n")[0], (NEW / "table.md").read_text().split("| Text | Median")[1].strip("\n"))
sh = {}
for f in sorted(NEW.glob("generated_*.json")):
    o, n = load(OLD, f.name)["sha256"], load(NEW, f.name)["sha256"]
    sh[f.stem[10:]] = (o == n and len(o) == 20)
item("generated texts, 160 SHA-256 (8 arms x 20 seeds)", "160", sum(20 for v in sh.values() if True), sum(20 for v in sh.values() if v))
disk = {}
for line in (NEW / "texts.sha256").read_text().splitlines():
    h, n = line.split("  ")
    arm, seed = n.split(".")[0].rsplit("_seed", 1)
    disk[n] = h == load(NEW, f"generated_{arm}.json")["sha256"][int(seed)]
item("saved .lines.jsonl files equal their generated_<arm>.json hash", "", len(disk), sum(disk.values()))
print("\n## Named numbers\n\n| Number | Quoted in t457.md / F720 | T457 (results/t457) | Replay | |\n|---|---|---|---|---|")
for r in rows:
    f = lambda x: json.dumps(x) if isinstance(x, (list, str)) and len(str(x)) > 60 else x
    print("| " + " | ".join(str(f(x)).replace("\n", " ")[:90] if i in (2, 3) else str(x) for i, x in enumerate(r)) + " |")
print(f"\nCompared {len(rows)} named items; differing: {', '.join(bad) or 'none'}.")
