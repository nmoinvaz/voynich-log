"""T1214: compare the replay with results/t739 and recompute F829's numbers. Writes texts.sha256 and compare.md (folded into README.md)."""
import hashlib
import json
from pathlib import Path

W = Path(__file__).resolve().parents[1]
OLD, NEW, OUT = W / "results/t739", W / "results/t1214/replay", W / "results/t1214"
D = ("fixed", "binomial", "midp")


def leaves(x):
    if isinstance(x, dict):
        return sum(leaves(v) for v in x.values())
    if isinstance(x, list):
        return sum(leaves(v) for v in x)
    return int(isinstance(x, (int, float)) and not isinstance(x, bool))


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows] + [""]


files, shas, numbers = [], [], 0
for old in sorted(OLD.iterdir()):
    if old.name == "plan.md":
        continue
    new = NEW / old.name
    same = old.read_bytes() == new.read_bytes()
    n = leaves(json.loads(new.read_text())) if new.suffix == ".json" else "-"
    numbers += n if n != "-" else 0
    role = "copied input" if old.name == "notes.md" else "replayed"
    files.append((old.name, role, old.stat().st_size, new.stat().st_size, n, "yes" if same else "NO"))
    shas.append(f"{hashlib.sha256(new.read_bytes()).hexdigest()}  results/t1214/replay/{old.name}")
(NEW / "texts.sha256").write_text("\n".join(shas) + "\n")


def grid(root):
    return sorted((p for i in range(4) for p in json.loads((root / f"sweep_{i}.json").read_text())), key=lambda p: p["E"])


pts, was = grid(NEW), grid(OLD)
rec = json.loads((NEW / "recommendation.json").read_text())
crit = rec["criteria"]
real = json.loads((NEW / "real_base.json").read_text())[0]
rg = json.loads((NEW / "regate.json").read_text())
pct = lambda p, d="binomial": p["detect"][d] / 2
at = lambda e: min(pts, key=lambda p: abs(p["E"] - e))
passed = [x for x in rg if ": testable" in x["logged"]]
band = [pct(p) for p in pts if 4.9 <= p["E"] <= 15]
t721 = json.loads((W / "results/t721/score_ZL3b.json").read_text())["post"]

claims = [
    ("Opener subsets", "16", len(pts)),
    ("E range", "3.9 to 124", f"{pts[0]['E']:.2f} to {pts[-1]['E']:.2f}"),
    ("Recommended design", "binomial", rec["recommended"]),
    ("Binomial largest step (points)", "26", f"{crit['binomial']['max_rise']:.1f}"),
    ("Binomial 80% from E", "45.9", f"{crit['binomial']['e80']:.2f}"),
    ("Binomial max false-positive rate", "at most .050", f"{crit['binomial']['max_fp']:.4f}"),
    ("Fixed jump between E 15 and 20", "1% to 100%", f"{pct(at(14.87), 'fixed'):.0f}% to {pct(at(19.57), 'fixed'):.0f}%"),
    ("Mid-p max false-positive rate", ".070", f"{crit['midp']['max_fp']:.4f}"),
    ("Binomial detection at E 3.9", "14%", f"{pct(at(3.9)):.1f}%"),
    ("Binomial detection, E 5 to 15", "about 40%", f"{min(band):.1f}% to {max(band):.1f}%"),
    ("Binomial detection at E 20", "67%", f"{pct(at(20)):.1f}%"),
    ("Binomial detection at E 46", "86%", f"{pct(at(46)):.1f}%"),
    ("Binomial detection at E 64", "98%", f"{pct(at(64)):.1f}%"),
    ("T732 and T736 units", "18", len(rg)),
    ("Of those, untestable under binomial", "18", sum(x["detect"]["binomial"] < 160 for x in rg)),
    ("Of those, passed by the fixed gate", "8", len(passed)),
    ("Subsets below E 10 with binomial mean above 1.37 E", "all", f"{sum(p['mean_planted']['binomial'] > 1.37 * p['E'] for p in pts if p['E'] < 10)} of {sum(p['E'] < 10 for p in pts)}"),
    ("T721 E (p .0001 is T721's stored score, not rerun)", "31", f"{real['E']:.2f} (stored p {t721['p']:.4f})"),
]

sweep = []
for a, b in zip(was, pts):
    row = [f"{b['E']:.2f}", b["pairs"], b["cut"], b["goal"], *[b["detect"][d] for d in D], *[b["fp200"][d] for d in D], *[f"{b['size'][d]:.4f}" for d in D]]
    sweep.append((*row, "yes" if a == b else "NO"))
old_units = json.loads((OLD / "real_base.json").read_text()) + json.loads((OLD / "regate.json").read_text())
units = [(b["label"].replace("|", " "), b["pairs"], f"{b['E']:.2f}", b["cut"], b["goal"], *[b["detect"][d] for d in D], f"{b['size']['binomial']:.4f}",
          "yes" if a == b else "NO") for a, b in zip(old_units, [real] + rg)]

md = ["## Files (cmp against results/t739)", ""] + table(["File", "Role", "T739 bytes", "Replay bytes", "Numbers", "Identical"], files)
md += [f"{numbers} numbers in the replayed JSON files.", "", "## F829 numbers recomputed from the replay", ""] + table(["Quantity", "F829 says", "Replay"], claims)
md += ["## 16 opener subsets (T739 and replay)", "", "Detected and FP are out of 200. Rate is over 10,000 unplanted draws.", ""]
md += table(["E", "Pairs", "Cut", "Plant", *[f"{d} det" for d in D], *[f"{d} FP" for d in D], *[f"{d} rate" for d in D], "Same"], sweep)
md += ["## Real units (T739 and replay)", ""] + table(["Unit", "Pairs", "E", "Cut", "Plant", *[f"{d} det" for d in D], "binomial rate", "Same"], units)
(OUT / "compare.md").write_text("\n".join(md))
print("\n".join(md))
