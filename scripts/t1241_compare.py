"""Compare T816's logged numbers and files with the T1241 replay. Writes compare.csv, the README's
tables and replay/texts.sha256 under results/t1241."""
import csv
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT/"results/t816", ROOT/"results/t1241/replay"
OUT = ROOT/"results/t1241"
SEEDED = ("pilot.txt", "machine.txt")
NAMES = ["ZL V0", "ZL V1", "ZL V2", "ZL V3", "ZL V4", "IT V0, V1", "IT V2, V3, V4"]

rows = []


def add(source, item, old, new):
    rows.append([source, item, str(old), str(new), "yes" if str(old) == str(new) else "NO"])


def line_of(path, text):
    found = [i for i, line in enumerate(path.read_text().splitlines(), 1) if text in line]
    assert len(found) == 1, (path.name, text, found)
    return f"{path.relative_to(ROOT)}:{found[0]}"


def table(path):
    with path.open() as handle:
        return list(csv.DictReader(handle))


def files():
    out = []
    names = sorted(str(f.relative_to(NEW)) for f in NEW.rglob("*") if f.is_file()
                   and f.name != "texts.sha256")
    archived = sorted(str(f.relative_to(OLD)) for f in OLD.rglob("*") if f.is_file()
                      and f.name not in (*SEEDED, "README.md", "plan.md"))
    assert archived == [n for n in names if n not in SEEDED], "file sets"
    sums = []
    for name in names:
        blob = (NEW/name).read_bytes()
        sums.append(f"{hashlib.sha256(blob).hexdigest()}  {name}\n")
        if name not in SEEDED:
            out.append((name, len(blob), blob == (OLD/name).read_bytes()))
    (NEW/"texts.sha256").write_text("".join(sums))
    return out


def every_value():
    keys = ("variant", "reading", "cell")
    old, new = table(OLD/"cells.csv"), table(NEW/"cells.csv")
    assert len(old) == len(new), "cells.csv length"
    for i, (a, b) in enumerate(zip(old, new), 2):
        item = " ".join(a[k] for k in keys)
        assert item == " ".join(b[k] for k in keys), "row order"
        for col in a:
            if col not in keys:
                add(f"results/t816/cells.csv:{i}", f"{item} {col}", a[col], b[col])


def readme(cells):
    path = OLD/"README.md"
    lines = path.read_text().splitlines()
    for name in NAMES:
        number = next(i for i, x in enumerate(lines, 1) if x.startswith(f"| {name} |"))
        old = [c.strip() for c in lines[number-1].strip("|").split("|")][1:]
        short, variants = name.split(" ", 1)
        for variant in variants.split(", "):
            r = cells[variant, {"ZL": "ZL3b", "IT": "IT2a"}[short], "B"]
            f = {k: float(v) for k, v in r.items() if k not in ("variant", "reading", "cell",
                                                                 "label")}
            new = [f"{f['X']:.0f}", f"{f['original_bar']:.2f}", f"{f['batch50']:.2f}",
                   f"{f['batch05']:.2f}–{f['batch95']:.2f}", f"{f['long95']:.2f}",
                   f"{f['boot05']:.0f}–{f['boot95']:.0f}", f"{f['wins']:.0f}/25",
                   r["label"].capitalize()]
            heads = ("X", "original bar", "batch median", "batch p5–p95", "long bar",
                     "bootstrap 90%", "X above", "label")
            for head, a, b in zip(heads, old, new):
                add(f"results/t816/README.md:{number}", f"B {short} {variant} {head}", a, b)


def claims(cells):
    frozen = json.loads((NEW/"frozen.json").read_text())
    check = (OUT/"logs/check.log").read_text()
    readme_path, findings = OLD/"README.md", ROOT/"findings.csv"
    f909 = line_of(findings, "F909,T816,")

    def b(variant, rd, col):
        return float(cells[variant, rd, "B"][col])

    def every(rd, col):
        return ", ".join(sorted({"{:.2f}".format(b(f"V{i}", rd, col)) for i in range(5)}))

    def f(item, old, new):
        add(f909, item, old, new)

    def r(text, item, old, new):
        add(line_of(readme_path, text), item, old, new)

    f("verdict", "supported", (NEW/"decision.txt").read_text().strip())
    for rd, wins, x, long in (("ZL3b", 23, 120, "116.05"), ("IT2a", 19, 112, "110.00")):
        f(f"{rd} V0 B fresh batches cleared, of 25", wins, int(b("V0", rd, "wins")))
        f(f"{rd} V0 B X", x, int(b("V0", rd, "X")))
        f(f"{rd} V0 B 1,000-draw bar", long, f"{b('V0', rd, 'long95'):.2f}")
        f(f"{rd} V0 B label", "draw-dependent", cells["V0", rd, "B"]["label"])
    f("B layouts with X above the 1,000-draw bar, of 10", 10,
      sum(b(f"V{i}", rd, "X") > b(f"V{i}", rd, "long95") for i in range(5)
          for rd in ("ZL3b", "IT2a")))
    f("B layouts with X above the bootstrap upper end, of 10", 10,
      sum(b(f"V{i}", rd, "X") > b(f"V{i}", rd, "boot95") for i in range(5)
          for rd in ("ZL3b", "IT2a")))
    f("V1 ZL3b B X", 122, int(b("V1", "ZL3b", "X")))
    f("V1 ZL3b B original bar", "129.35", f"{b('V1', 'ZL3b', 'original_bar'):.2f}")
    f("V1 ZL3b B fresh batches cleared, of 25", 25, int(b("V1", "ZL3b", "wins")))
    f("V1 ZL3b B long bar", "116.00", f"{b('V1', 'ZL3b', 'long95'):.2f}")
    for i, old in enumerate(("116.05", "116.00", "115.00", "114.00", "117.00")):
        f(f"ZL3b B V{i} 1,000-draw bar", old, f"{b(f'V{i}', 'ZL3b', 'long95'):.2f}")
    f("ZL3b V0 B 20-draw bar p5, rounded", 107, round(b("V0", "ZL3b", "batch05")))
    f("ZL3b V0 B 20-draw bar p95, rounded", 121, round(b("V0", "ZL3b", "batch95")))
    f("IT2a B long bar in every layout", "110.00", every("IT2a", "long95"))
    draws = [json.loads(p.read_text()) for p in sorted((NEW/"draws").glob("*.json"))]
    f("batches per input", 25, *{len(d["batches"]) for d in draws})
    f("draws per batch", 20, *{len(z) for d in draws for z in d["batches"]})
    f("draws in the long run", 1000, *{len(d["long"]) for d in draws})
    source = (ROOT/"scripts/t1241_summary.py").read_text()
    f("bootstrap resamples (read from the script)", 2000,
      int(re.search(r"range\((\d+)\)\]", source)[1]))
    f("V0 outputs reproduced", 21, int(re.search(r"baseline identical files (\d+)", check)[1]))
    f("A and B draw files", 14,
      sum(p.stem.endswith(("_A", "_B")) for p in (NEW/"draws").glob("*.json")))

    r("**Supported", "both V0 B readings draw-dependent", 2,
      sum(cells["V0", rd, "B"]["label"] == "draw-dependent" for rd in ("ZL3b", "IT2a")))
    r("V4 has the same", "V4 ZL3b B X equals V1's", int(b("V1", "ZL3b", "X")),
      int(b("V4", "ZL3b", "X")))
    r("by only one window", "V4 minus V1 long bar, ZL3b B", 1,
      int(round(b("V4", "ZL3b", "long95")-b("V1", "ZL3b", "long95"))))
    r("21 archived V0", "archived V0 outputs matched", 21,
      int(re.search(r"baseline identical files (\d+)", check)[1]))
    r("to 21 distinct", "requested cells", 30, len(frozen["cells"]))
    r("to 21 distinct", "distinct ordered inputs", 21, len({c[5] for c in frozen["cells"]}))


def main():
    checked = files()
    cells = {(r["variant"], r["reading"], r["cell"]): r for r in table(NEW/"cells.csv")}
    every_value()
    readme(cells)
    claims(cells)
    with (OUT/"compare.csv").open("w", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow("source item logged replayed match".split())
        w.writerows(rows)
    text = ["### Files", "",
            "| File | Bytes | Identical |", "|---|---:|---|"]
    text += [f"| {n} | {size} | {'yes' if same else 'NO'} |" for n, size, same in checked]
    for title, key in (("F909", "findings.csv"), ("T816 README", "results/t816/README.md")):
        text += ["", "### "+title, "", "| Source | Number | Logged | Replayed | Match |",
                 "|---|---|---:|---:|---|"]
        text += ["| "+" | ".join(x)+" |" for x in rows if x[0].startswith(key)]
    text += ["", "Every value in `cells.csv` is also listed in [compare.csv](compare.csv). The",
             "per-batch values in `batches.csv` are covered by the byte comparison above."]
    readme_out = OUT/"README.md"
    head = readme_out.read_text().split("## Every compared number\n")[0]
    readme_out.write_text(head+"## Every compared number\n\n"+"\n".join(text)+"\n")
    bad = [x for x in rows if x[4] == "NO"]
    print("files", len(checked), "identical", sum(x[2] for x in checked))
    print("numbers", len(rows), "mismatched", len(bad))
    for x in bad:
        print(*x, sep=" | ")


if __name__ == "__main__":
    main()
