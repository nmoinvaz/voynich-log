"""Compare each T727 number in its README and F816 with the replayed tables."""
import csv
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rows = {}
section = ""
for line in (root / "results/t1172/replay/tables.md").read_text().splitlines():
    if line.startswith("## "):
        section = line[3:]
    elif line.startswith(("| ZL3b", "| GC2a")):
        f = [s.strip() for s in line.split("|")[1:-1]]
        key = (section, f[0], f[1]) + ((f[2],) if section == "Uncertain shares" else ())
        rows[key] = f
share = lambda r, t: rows["Uncertain shares", r, t, "Groups"]
split = lambda r, t: rows["Split and joined lengths", r, t]
rest = lambda r, t: rows["Removing any-reading uncertainty", r, t]
old = (root / "results/t727/README.md").read_text().replace("−", "-")
with open(root / "findings.csv", newline="") as fh:
    f816 = next(r for r in csv.reader(fh) if r[0] == "F816")
finding = " ".join(f816).replace("−", "-")
out, bad = [], 0


def show(value, logged, scale=1):
    digits = len(logged.split(".")[1]) if "." in logged else 0
    text = f"{float(value) * scale:{'+' if logged[0] in '+-' else ''}.{digits}f}"
    if logged.lstrip("+-").startswith("."):
        text = text.replace("0.", ".", 1)
    return text


def add(source, what, logged, value, scale=1):
    global bad
    got = show(value, logged, scale)
    bad += got != logged
    out.append(f"| {source} | {what} | {logged} | {got} | {'yes' if got == logged else 'NO'} |")


def cells(line):
    return re.findall(r"[+-]?\d*\.?\d+", line.replace(",", ""))


targets = {"continuing last": "Main", "continuing first": "First", "paragraph last": "Final"}
for line in old.splitlines():
    m = re.match(r"\| ([AB]) (continuing last|continuing first|paragraph last) \|(.*)", line)
    if m:
        sec, name, tail = m.groups()
        r, t = "ZL3b-" + sec, targets[name]
        s, c = share(r, t), split(r, t)
        values = [c[3], s[6], s[7], s[8], c[7], c[10], c[13], c[14], c[15]]
        scales = [1, 100, 100, 100, 1, 1, 1, 1, 1]
        labels = "paired lines,gap difference,low,high,split D,joined D,change,low,high".split(",")
        logged = cells(tail.replace("−", "-"))
        assert len(logged) == len(values)
        for label, a, b, k in zip(labels, logged, values, scales):
            add("README", f"{r} {name}: {label}", a, b, k)
    m = re.match(r"\| (ZL|GC) ([AB]) (continuing first|paragraph last) \|(.*)", line)
    if m:
        reading, sec, name, tail = m.groups()
        r, t = {"ZL": "ZL3b-", "GC": "GC2a-"}[reading] + sec, targets[name]
        c = rest(r, t)
        values = [c[4], c[7], c[8], c[11], c[12], c[13], c[14]]
        labels = "D before removal,lines with marks,marked D,lines left,remaining D,low,high".split(",")
        logged = cells(tail)
        assert len(logged) == len(values)
        for label, a, b in zip(labels, logged, values):
            add("README", f"{r} {name}: {label}", a, b)

zm, gm = split("ZL3b-B", "Main"), split("GC2a-B", "Main")
prose = [
    ("README", "B continuing last joined low", "-.163", zm[11]),
    ("README", "B continuing last joined high", "-.024", zm[12]),
    ("README", "B continuing last half full D", "-.122", zm[6]),
    ("README", "GC B continuing last change", "+.009", gm[13]),
    ("README", "GC B continuing last change low", "-.029", gm[14]),
    ("README", "GC B continuing last change high", ".050", gm[15]),
]
zf, gf = split("ZL3b-B", "Final"), split("GC2a-B", "Final")
am = split("ZL3b-A", "Main")
prose += [
    ("F816", "ZL B paragraph last split D", "+.265", zf[7]),
    ("F816", "ZL B paragraph last joined D", "+.238", zf[10]),
    ("F816", "GC2a B paragraph last split D", "+.166", gf[7]),
    ("F816", "GC2a B paragraph last joined D", "+.145", gf[10]),
    ("F816", "ZL B continuing last joined D", "-.093", zm[10]),
    ("F816", "joined low", "-.163", zm[11]),
    ("F816", "joined high", "-.024", zm[12]),
    ("F816", "ZL B continuing last split D", "-.245", zm[7]),
    ("F816", "GC2a B continuing last change", "+.009", gm[13]),
    ("F816", "ZL A continuing last change", "+.143", am[13]),
    ("F816", "A change low", "+.084", am[14]),
    ("F816", "A change high", "+.204", am[15]),
    ("F816", "ZL B continuing last change", "+.153", zm[13]),
    ("F816", "B change low", "+.102", zm[14]),
    ("F816", "B change high", "+.199", zm[15]),
    ("F816", "ZL B paragraph last marked D", "+.441", rest("ZL3b-B", "Final")[8]),
    ("F816", "ZL B paragraph last unmarked D", "+.031", rest("ZL3b-B", "Final")[12]),
    ("F816", "GC2a B paragraph last marked D", "+.333", rest("GC2a-B", "Final")[8]),
    ("F816", "GC2a B paragraph last unmarked D", "-.064", rest("GC2a-B", "Final")[12]),
]
for source, what, logged, value in prose:
    assert logged in (old if source == "README" else finding), (source, logged)
    add(source, what, logged, value)
assert "+7.6 points" in finding
add("F816", "ZL B continuing last gap difference, points", "+7.6", share("ZL3b-B", "Main")[6], 100)
assert "under .03" in finding
for r in ("ZL3b-A", "ZL3b-B", "GC2a-A", "GC2a-B"):
    change = float(split(r, "First")[13])
    out.append(f"| F816 | {r} first word change under .03 | < .03 | {change:+.6f} | "
               f"{'yes' if abs(change) < .03 else 'NO'} |")
driven = [f for (s, *_), f in rows.items() if s == "Grouped rule"]
assert len(driven) == 12
out.append(f"| F816 | targets meeting the rule | 0 of 12 | {sum(f[4] == 'yes' for f in driven)} of 12 | "
           f"{'yes' if all(f[4] == 'no' for f in driven) else 'NO'} |")
print("| Source | Number | Logged | Replayed | Match |\n|---|---|---:|---:|---|")
print("\n".join(out))
print(f"{len(out)} rows, {sum(line.endswith('NO |') for line in out)} NO, "
      f"{bad} rounding mismatches", file=sys.stderr)
