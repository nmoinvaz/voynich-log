"""Compare T756's committed numbers with the replayed files and write compare.md."""
from hashlib import sha256
from pathlib import Path
import csv
import re

root = Path(__file__).resolve().parents[1]
old, mine, out = root / "results/t756", root / "results/t1223/replay", root / "results/t1223"


def tables(path):
    """Yield (line number, heading, cells) for every data row."""
    heading, seen = "", 0
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("## "):
            heading, seen = line[3:], 0
        elif line.startswith("|"):
            seen += 1
            cells = [c.strip() for c in line.split("|")[1:-1]]
            if seen > 2:
                yield n, heading, cells
        else:
            seen = 0


def numeric(cell):
    try:
        float(cell.replace(",", ""))
        return True
    except ValueError:
        return False


doc = ["# T1223 · Every compared number", "",
       "Each row of T756's tables beside its replay. Line numbers are in the old file.", ""]
bad = []
for name in ("gate.md", "tables.md"):
    a, b = list(tables(old / name)), list(tables(mine / name))
    if len(a) != len(b):
        bad.append(f"{name}: row count {len(a)} != {len(b)}")
    doc += [f"## {name}", "", "| Line | Table | T756 row | Replay |", "|---|---|---|---|"]
    count = 0
    for (n, heading, x), (m, _, y) in zip(a, b):
        count += sum(map(numeric, x))
        if x != y:
            bad.append(f"results/t756/{name}:{n} {x} != results/t1223/replay/{name}:{m} {y}")
        doc.append(f"| {n} | {heading} | {' · '.join(x)} | {'equal' if x == y else ' · '.join(y)} |")
    doc.append("")
    print(f"{name}: {len(a)} rows, {count} numbers, byte-identical "
          f"{(old / name).read_bytes() == (mine / name).read_bytes()}")

pooled = {(c[0], c[1]): c for _, h, c in tables(mine / "tables.md") if h == "Pooled estimates"}
contrib = {(c[0], c[1]): c for _, h, c in tables(mine / "tables.md") if h == "Contributions"}
gates = {(c[0], c[1]): c for _, h, c in tables(mine / "gate.md") if h == "Gate"}
t755 = {(c[0], c[1]): c for _, h, c in tables(root / "results/t755/tables.md") if h == "Support"}
t749 = {(c[0], c[1]): c for _, h, c in tables(root / "results/t749/tables.md") if h == "Doubtful marks"}
keys = [("Older", "FG2a"), ("Older", "CD2a"), ("Length", "ZL"), ("Length", "GC")]

readme = (old / "README.md").read_text().splitlines()
finding = next(r for r in csv.reader((root / "findings.csv").open()) if r[0] == "F848")
finding = " ".join(finding)
quoted = []  # (where, what, quoted text, replayed value)


def line_of(text):
    hits = [n for n, line in enumerate(readme, 1) if text in line]
    return f"README.md:{hits[0]}" if hits else None


def check(source, what, text, value):
    where = line_of(text) if source == "README" else ("findings.csv F848" if text in finding else None)
    if where is None:
        bad.append(f"{source} does not hold {text!r} ({what}), replay gives {value}")
    quoted.append((where or source, what, text, value))


for key in keys:
    hits, need = gates[key][2], gates[key][3]
    mh, low, high = map(float, pooled[key][8:11])
    label = "GC2a" if key[1] == "GC" else key[1]
    row = next(line for line in readme if line.startswith("| ") and "/20" in line
               and {"FG2a": "First Study Group", "CD2a": "Currier", "ZL": "| ZL", "GC": "GC2a"}[key[1]] in line)
    for what, text in (("detections", f"{hits}/20"), ("required", f"{need}/20"),
                       ("odds", f"{mh:.2f}"), ("interval", f"{low:.2f}–{high:.2f}")):
        if text not in row:
            bad.append(f"README.md result row for {label}: {what} {text} missing in {row}")
        quoted.append((line_of(row), f"{label} {what}", text, text if text in row else "absent"))
    if key[0] == "Older":
        check("F848", f"{label} odds, rounded", f"{label} odds {mh:.0f}" if label == "FG2a" else f"{label} {mh:.0f}", f"{mh:.6f}")
        check("F848", f"{label} interval, rounded", f"{low:.0f}-{high:.0f}" if label == "FG2a" else f"{low:.0f}-{high:.0f}", f"{low:.6f} to {high:.6f}")
    else:
        check("F848", f"{label} odds", f"{label} {'odds ' if label == 'ZL' else ''}{mh:.2f}", f"{mh:.6f}")
        check("F848", f"{label} interval", f"{low:.2f}-{high:.2f}", f"{low:.6f} to {high:.6f}")

check("F848", "older gates", f"gates {gates[keys[0]][2]} and {gates[keys[1]][2]} of 20", "gate.md Gate")
check("F848", "length gates", f"length gates {gates[keys[2]][2]} and {gates[keys[3]][2]} of 20", "gate.md Gate")
for key in keys[:2]:
    c = pooled[key]
    text = f"| {key[1]} | {c[2]}/{c[3]} | {c[5]}/{int(c[6]):,} | {contrib[key][5]} |"
    check("README", f"{key[1]} raw counts and denominator strata", text, text)
infinite = int(pooled[keys[1]][12])
check("README", "Currier infinite draws", {5: "Five Currier bootstrap draws"}.get(infinite, "?"), str(infinite))
one, none = t755["FG2a", "Both"][8], t755["CD2a", "Both"][8]
if (one, none) != ("1", "0"):
    bad.append(f"T755 denominator strata {one}, {none}")
check("README", "T755 FSG denominator strata (quoted)", "just one stratum", one)
check("README", "T755 Currier denominator strata (quoted)", "and none for Currier", none)
for key in keys[2:]:
    mh, then = float(pooled[key][8]), float(t749["All", key[1]][8])
    if not mh < then:
        bad.append(f"{key[1]} {mh} is not below T749 {then}")
    quoted.append(("findings.csv F848", f"{key[1]} odds below T749 (quoted)", "smaller than T749's",
                   f"{mh:.6f} < {then:.6f}"))
exits = (mine / "exits.txt").read_text()
stopped = len(re.findall(r"--mutate=\w+ 1 ", exits))
check("README", "planted faults that stopped", {6: "All six intentional errors"}.get(stopped, "?"), str(stopped))

doc += ["## Numbers quoted in the README and F848", "", "| Where | Number | Quoted | Replay |", "|---|---|---|---|"]
doc += [f"| {w} | {what} | {t.replace('|', '/')} | {v.replace('|', '/')} |" for w, what, t, v in quoted]
(out / "compare.md").write_text("\n".join(doc) + "\n")

lines = []
for path in sorted(mine.glob("*")):
    if path.suffix in (".md", ".svg"):
        lines.append(f"{sha256(path.read_bytes()).hexdigest()}  results/t1223/replay/{path.name}")
(mine / "texts.sha256").write_text("\n".join(lines) + "\n")
print(f"quoted numbers checked: {len(quoted)}")
print(f"mismatches: {len(bad)}")
print("\n".join(bad))
