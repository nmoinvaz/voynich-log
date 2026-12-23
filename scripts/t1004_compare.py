"""T1004: compare the T583 replay with results/t583 and findings rows F678, F679.
Usage: python3 -P -s -B t1004_compare.py REPLAYDIR, from the worktree root."""
import csv, difflib, json, re, sys
from pathlib import Path

new, old = Path(sys.argv[1]), Path("results/t583")
out = Path("results/t1004")
for f in ("controls.md", "run.log", "t583.json", "t583.md"):
    a, b = (old / f).read_text(), (new / f).read_text()
    print(f, "byte-identical" if a == b else "DIFFERS")
    for l in difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=0):
        print("  ", l)

num = lambda p: re.findall(r"\d+(?:\.\d+)?", re.sub(r"Controls passed \(.*?\)\.", "", p.read_text()))
x, y = num(old / "t583.md"), num(new / "t583.md")
print("t583.md numbers:", sum(a == b for a, b in zip(x, y)), "of", len(x), "equal; replay has", len(y))

j = json.loads((new / "t583.json").read_text())
p, S, L = j["pooled"], j["seeds"], j["line_start"]
tot, o = p["interior_y"], p["origin"]
mean, voy = tot / 5, j["voynich_B_interior_y"]
pc = lambda v: f"{100 * v:.1f}"
t535b = [L[f"T535 B {s}"]["all"] for s in range(610, 615)]
# ranked by join count; entries outside the top 10 hold at most 207, below the fifth here
join = sorted(((t["entry"], t["kind"]) for t in j["top10"] if "join" in t["origins"]),
              key=lambda e: -next(t["origins"]["join"] for t in j["top10"] if (t["entry"], t["kind"]) == e))
vb, va = L["Voynich B"], L["Voynich A"]
rows = [
    ("F678", "join share of interior y, %", "51.5", pc(o["join"] / tot)),
    ("F678", "seam share, %", "17.0", pc(o["seam"] / tot)),
    ("F678", "leading join spellings", "y dy ey edy eey", " ".join(e for e, k in join[:5])),
    ("F678", "interior y per text, with joins", "1579", f"{mean:.0f}"),
    ("F678", "Voynich B interior y", "227", str(voy)),
    ("F678", "ratio to Voynich B", "7.0", f"{mean / voy:.1f}"),
    ("F678", "per text without joins", "766", f"{(tot - o['join']) / 5:.0f}"),
    ("F678", "ratio without joins", "3.4", f"{(tot - o['join']) / 5 / voy:.1f}"),
    ("F678", "per seed, lowest", "1410", str(min(s["interior_y"] for s in S.values()))),
    ("F678", "per seed, highest", "1886", str(max(s["interior_y"] for s in S.values()))),
    ("F678", "words per text", "22996", " ".join(sorted({str(s["words"]) for s in S.values()}))),
    ("F679", "T535 B y-words opening a line, lowest %", "4.7", pc(min(v["y_share_open"] for v in t535b))),
    ("F679", "T535 B y-words opening a line, highest %", "6.2", pc(max(v["y_share_open"] for v in t535b))),
    ("F679", "T535 B all words opening a line, %", "11.3", " ".join(sorted({pc(v["all_open"]) for v in t535b}))),
    ("F679", "Voynich B y-words", "972", str(vb["all"]["y_words"])),
    ("F679", "Voynich B y-words open", "355", str(vb["all"]["y_open"])),
    ("F679", "Voynich B y share, %", "36.5", pc(vb["all"]["y_share_open"])),
    ("F679", "Voynich B all words, %", "10.7", pc(vb["all"]["all_open"])),
    ("F679", "Voynich B y over all", "3.4", f"{vb['all']['y_share_open'] / vb['all']['all_open']:.1f}"),
    ("F679", "Voynich A y-words", "704", str(va["all"]["y_words"])),
    ("F679", "Voynich A y-words open", "231", str(va["all"]["y_open"])),
    ("F679", "Voynich A y share, %", "32.8", pc(va["all"]["y_share_open"])),
    ("F679", "Voynich A all words, %", "13.9", pc(va["all"]["all_open"])),
    ("F679", "Voynich B y share, length 2+, %", "37.7", pc(vb["len2"]["y_share_open"])),
    ("F679", "Voynich A y share, length 2+, %", "35.6", pc(va["len2"]["y_share_open"])),
]
with (out / "numbers.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["row", "number", "logged", "replayed", "match"])
    w.writerows((*r, "yes" if r[2] == r[3] else "NO") for r in rows)
print(sum(r[2] == r[3] for r in rows), "of", len(rows), "findings numbers equal")
print("join-origin entries in top10:", join)
print("top entries:", [(t["entry"], t["kind"], t["interior_y"], t["origins"]) for t in j["top10"]])
