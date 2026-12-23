"""T1206: every number in results/t657/t657.md and F737 against the replayed files.
Usage: t1206_compare.py WORKTREE   (prints a markdown table)"""
import csv, hashlib, json, subprocess, sys
from pathlib import Path

wt = Path(sys.argv[1])
old, new = wt / "results/t657", wt / "results/t1206/replay"
C = json.loads((new / "controls.json").read_text())
D = json.loads((new / "c2_diagnosis.json").read_text())
S = json.loads((new / "samples.json").read_text())
T = json.loads((new / "t458_stored.json").read_text())
report = (old / "t657.md").read_text()
rows = []


def row(where, what, quoted, got):
    rows.append((where, what, str(quoted), str(got), str(quoted) == str(got)))


def span(xs, fmt):
    lo, hi = fmt(min(xs)), fmt(max(xs))
    return lo if lo == hi else f"{lo}-{hi}"


def table(after):
    lines = report[report.index(after):].split("\n")
    start = next(i for i, l in enumerate(lines) if l.startswith("|"))
    body = []
    for l in lines[start + 2:]:
        if not l.startswith("|"): break
        body.append([c.strip() for c in l.strip("|").split("|")])
    return body


def like(quoted, value):
    places = len(quoted.split(".")[1]) if "." in quoted else 0
    text = f"{value:.{places}f}"
    return "0" if quoted == "0" and value == 0 else text


for name in ("controls.json", "c2_diagnosis.json", "samples.json", "t458_stored.json"):
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    row("file", f"{name} sha256", digest(old / name), digest(new / name))

source = json.loads(subprocess.run(["git", "-C", str(wt), "show", "8d5e781:results/t458/signatures.json"],
                                   capture_output=True, check=True, text=True).stdout)
def es(node):
    """Keep only the end-to-start rate, the one value T657 copied from each entry."""
    if "es" in node: return node["es"]
    return {k: es(v) for k, v in node.items() if k not in ("english", "passed")}


for key in ("S0", "refs", "shuffled", "languages", "one_piece"):
    stored = T[key]
    mine = es({k: source[key][k] for k in stored})
    row("t458_stored", f"{key} equals T458's signatures.json at 8d5e781", True, mine == stored)

c1, c2 = C["C1"]["rows"], C["C2"]["rows"]
rates = [r for r in c1 if not r["check"].endswith(("words", "vs Parisel"))]
row("t657.md", "C1 checks passed", "29 of 29", f"{sum(r['passed'] for r in c1)} of {len(c1)}")
row("F737", "T458 rates reproduced to 1e-9", 25, sum(abs(r["mine"] - r["stored"]) <= 1e-9 for r in rates))
for L, published in (("A", "71.0"), ("B", "64.3")):
    got = next(r["mine"] for r in c1 if r["check"] == f"RF1b-e {L} native vs Parisel")
    row("t657.md, F737", f"Parisel {L} native", published, f"{got:.1f}")
row("t657.md, F737", "C2 falls below bound", "12 of 12", f"{sum(r['fall'] for r in c2)} of {len(c2)}")
row("t657.md, F737", "C2 table and text within 1 point", "8 of 12", f"{sum(r['agree'] for r in c2)} of {len(c2)}")
p2 = [r for r in c2 if r["p"] == .2]
row("t657.md", "p .2 agreement failures", "4 of 6", f"{sum(not r['agree'] for r in p2)} of {len(p2)}")

latin = D["p 0"]
row("t657.md", "Latin words, verses", "21003, 1296", f"{latin['words']}, {latin['lines']}")
for p, seed, *cells in table("Planted Latin (21,003"):
    if p == "0":
        base1000 = next(r["base"] for r in c2 if r["size"] == "1000")
        got = [like(cells[0], latin["text"]), like(cells[1], latin["table"]), like(cells[2], abs(latin["text"] - latin["table"])), like(cells[3], base1000)]
        for label, q, g in zip(("one piece text", "one piece table", "one piece gap", "1,000 text"), cells, got):
            row("t657.md", f"p 0 {label}", q, g)
        continue
    for size, part in (("one piece", cells[:3]), ("1000", cells[3:])):
        r = next(r for r in c2 if r["p"] == float(p) and r["seed"] == int(seed) and r["size"] == size)
        for label, q, v in zip(("text", "table", "gap"), part, (r["text"], r["table"], abs(r["text"] - r["table"]))):
            row("t657.md", f"p {p} seed {seed} {size} {label}", q, like(q, v))
for p, quoted in ((.2, ("18.6", "17.2")), (.5, ("12.0", "11.1"))):
    for size, q in zip(("one piece", "1000"), quoted):
        row("t657.md", f"bound p {p} {size}", q, span([r["bound"] for r in c2 if r["p"] == p and r["size"] == size], lambda x: f"{x:.1f}"))

one = lambda x: f"{x:.1f}"
row("F737", "unaltered Latin rate (one piece)", "22.1", one(latin["text"]))
row("F737", "p .2 text rate, all six values", "11.5-12.0", span([r["text"] for r in p2], one))
row("F737, t657.md", "p .5 text rate, all six values", "0.0-0.2", span([r["text"] for r in c2 if r["p"] == .5], one))

flips = [D[f"p 0.2 seed {s}"]["flips"] for s in (657, 658, 659)]
row("t657.md", "units that change class at p .2", "d", ", ".join(sorted({g for f in flips for g in f})))
whole = lambda x: f"{x:,}"
for label, quoted, key in (("d starts", "1,331-1,353", "starts"), ("d ends", "609", "ends"),
                           ("d table starts", "1,175-1,197", "table_starts"), ("d table ends", "604", "table_ends")):
    row("t657.md", label, quoted, span([f["d"][key] for f in flips], whole))
row("t657.md", "verse-first d words", "156", span([f["d"]["starts"] - f["d"]["table_starts"] for f in flips], whole))
row("t657.md", "gap from the flip, one piece", "2", span([r["text"] - r["table"] for r in p2 if r["size"] == "one piece"], lambda x: f"{x:.0f}"))
row("t657.md", "unaltered Latin flips", 0, len(latin["flips"]))

for L, before, after, drop in (("A", "69.8", "67.6", "2.1"), ("B", "62.7", "62.1", "0.6")):
    a, b = T["refs"][L]["1000"], T["shuffled"][L]["1000"]
    row("t657.md", f"{L} 1,000 words, unshuffled and shuffled", f"{before}, {after}", f"{one(a)}, {one(b)}")
    row("t657.md, F737", f"{L} fall on shuffling", drop, one(a - b))

for label, lines, words, samples in table("## Disjoint 1,000-word samples"):
    if label.startswith("Voynich"):
        keys = [label.replace(" paragraphs", "")]
    else:
        keys = [f"{n}, {'whole' if '21,000' in label else label.split(', ')[1]}" for n in ("Latin", "Italian", "German")]
    for col, quoted in (("lines", lines), ("words", words), ("samples", samples)):
        row("t657.md", f"{label}: {col}", quoted, span([S[k][col] for k in keys], whole))
for L, q in (("A", 10), ("B", 22)):
    row("F737", f"ZL {L} disjoint samples", q, S[f"Voynich {L}, ZL"]["samples"])

print(f"{sum(r[4] for r in rows)} of {len(rows)} match.\n")
print("| Source | Quantity | T657 | Replay | Match |\n|---|---|---|---|---|")
for a, b, c, d, m in rows:
    print(f"| {a} | {b} | {c} | {d} | {'yes' if m else '**no**'} |")
