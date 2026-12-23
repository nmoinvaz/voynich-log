"""Check each number in T745's README and finding F835 against the replayed reports."""
import csv
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT / "results/t745", ROOT / "results/t1178/replay"
tables = (NEW / "tables.md").read_text()
control = (NEW / "control.md").read_text()
readme = (OLD / "README.md").read_text()
with open(ROOT / "findings.csv", newline="") as f:
    finding, = [" | ".join(r) for r in csv.reader(f) if r and r[0] == "F835"]


def records(text, heading=None):
    part = text.split("## "+heading+"\n")[1] if heading else text
    part = part[part.index("\n|"):]
    return [[v.strip() for v in line.split("|")[1:-1]]
            for line in part.strip().split("\n\n")[0].splitlines()[2:]]


rank = {r[0]: r for r in records(tables, "Rank agreement")}
pairs = {tuple(r[:3]): r for r in records(tables, "All pairs")}
out = []


def compare(source, name, old, new):
    out.append((source, name, old, new, "yes" if old == new else "NO"))


def num(value, style):
    return format(float(value), style).replace("0.", ".", 1)


def found(pattern, text):
    return re.search(pattern, text, re.S).groups()


for sample, n, rho, mean, span, p in records(readme):
    r = rank[sample]
    compare("README", sample+" pairs", n, r[1])
    compare("README", sample+" Spearman", rho, num(r[2], ".3f"))
    compare("README", sample+" shuffle mean", mean, num(r[3], ".3f"))
    compare("README", sample+" middle 95%", span, f"[{num(r[5], '.3f')}, {num(r[6], '.3f')}]")
    compare("README", sample+" upper p", p, num(r[8], ".6f"))

for left, right, zl, gc in records(readme, "Where readers hesitate"):
    r = pairs["All", left, right]
    for reader, old, k in (("ZL", zl, 4), ("GC2a", gc, 7)):
        compare("README", f"{left}>{right} {reader}", old.replace(",", ""), f"{r[k]}/{r[k+1]}")

compare("F835", "glyph-class pairs", found(r"over (\d+) glyph", finding)[0], rank["All"][1])
compare("F835", "Spearman", found(r"Spearman (\.\d+)", finding)[0], num(rank["All"][2], ".3f"))
compare("F835", "shuffle range", found(r"shuffles (\.\d+-\.\d+)", finding)[0],
        num(rank["All"][5], ".3f")+"-"+num(rank["All"][6], ".3f"))
compare("F835", "p", found(r"p (\.\d+)", finding)[0], num(rank["All"][8], ".4f"))
for sample in "AB":
    compare("F835", sample+" Spearman", found(sample+r" (\.\d+)", finding)[0], num(rank[sample][2], ".3f"))
compare("F835", "shuffles at or above observed", "0", rank["All"][7])

after_o = pairs["All", "o", "gallows"]
for reader, old, k in zip(("ZL", "GC2a"), found(r"doubted (\d+)% and (\d+)%", finding), (4, 7)):
    compare("F835", f"o>gallows {reader} percent", old,
            f"{100*int(after_o[k])/int(after_o[k+1]):.0f}")

for left, right, a, b, c, d in re.findall(
        r"([a-z])>([a-z]+) ([\d,]+)/([\d,]+)(?: \(ZL\))?(?:,| and) ([\d,]+)/([\d,]+)", finding):
    r = pairs["All", left, right]
    for reader, old, k in (("ZL", a+"/"+b, 4), ("GC2a", c+"/"+d, 7)):
        compare("F835", f"{left}>{right} {reader}", old.replace(",", ""), f"{r[k]}/{r[k+1]}")

compare("F835", "gate detections", "/".join(found(r"gate (\d+) of (\d+)", finding)),
        "/".join(found(r"(\d+)/(\d+) detections", control)))

if sum(v[0] == "F835" and ">" in v[1] and "percent" not in v[1] for v in out) != 10:
    raise ValueError("F835 pair counts not all read")

print("| Source | Number | T745 | Replay | Match |\n| --- | --- | --- | --- | --- |")
for row in out:
    print("| " + " | ".join(v.replace(">", " → ") for v in row) + " |")

print("\nAfter n, all right classes together:")
for reader, k in (("ZL", 4), ("GC2a", 7)):
    cells = [r for key, r in pairs.items() if key[:2] == ("All", "n")]
    marked, total = (sum(int(r[j]) for r in cells) for j in (k, k+1))
    print(f"{reader} {marked}/{total} ({100*marked/total:.1f}%)")

for name in ("control.md", "tables.md"):
    count = len(re.findall(r"\d+(?:\.\d+)?", (OLD / name).read_text()))
    same = (OLD / name).read_bytes() == (NEW / name).read_bytes()
    print(f"\n{name}: {count} numbers, byte-identical: {'yes' if same else 'NO'}")
print(f"\n{sum(v[-1] == 'yes' for v in out)} of {len(out)} listed numbers match.")
