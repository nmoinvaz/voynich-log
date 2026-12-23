"""Compare the T1191 replay with T809's files and quoted numbers."""
import csv
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "results/t809"
OUT = ROOT / "results/t1191"
NEW = OUT / "replay"


def read(path):
    with path.open(newline="", encoding="utf8") as f:
        return list(csv.DictReader(f))


def cell(text):
    return [c.strip() for c in text.strip().strip("|").split("|")]


units = {(r["reading"], r["parser"], r["scope"], r["selection"], r["unit"]): r
         for r in read(NEW / "units.csv")}
producers = read(NEW / "producer_counts.csv")
inventory = read(NEW / "inventory.csv")
loaders = read(NEW / "loader_flags.csv")
readme = (OLD / "README.md").read_text(encoding="utf8").splitlines()
finding = next(line for line in (ROOT / "findings.csv").read_text(encoding="utf8").splitlines()
               if line.startswith("F902,"))
checks = []


def line_of(text, after=0):
    return next(i for i, line in enumerate(readme[after:], after + 1) if text in line)


def check(where, label, quoted, replayed):
    checks.append([where, label, str(quoted), str(replayed),
                   "yes" if str(quoted) == str(replayed) else "NO"])


def unit(reading, kind, scope="AB", selection="all", parser="plain"):
    return units[reading, parser, scope, selection, kind]


def num(text):
    return int(text.replace(",", ""))


SAMPLES = [
    ("T328 within lines", "pair", "AB", "all"),
    ("T328 drawing gaps", "gap", "AB", "all"),
    ("T328 line breaks", "break-para", "AB", "all"),
    ("T328 break refs on gap pages", "break-para", "AB", "gap-pages"),
    ("T790 triples", "triple", "AB", "phrase"),
    ("T799 triples B", "triple", "B", "phrase"),
    ("T806 rule B", "touch", "B", "all"),
]
start = line_of("| Sample | Reading |") + 1
for i, (label, kind, scope, selection) in enumerate(SAMPLES):
    for j, reading in enumerate(("ZL3b", "IT2a")):
        n = start + 2*i + j + 1
        quoted = cell(readme[n-1])
        row = unit(reading, kind, scope, selection)
        for column, field, value in zip(
                ("native", "emitted", "false", "lost", "blocked by ?", "false left"),
                ("native", "emitted", "false", "lost", "blocked_unknown", "unknown_false"),
                quoted[2:]):
            check(f"README:{n}", f"{label} {reading} {column}", num(value), row[field])

CAUSES = ["false_unreadable", "false_numeric", "false_mixed", "false_other"]
start = line_of("| T790 false triples by first") + 1
for i, field in enumerate(CAUSES, 1):
    n = start + i
    quoted = cell(readme[n-1])
    for reading, value in zip(("ZL3b", "IT2a"), quoted[1:]):
        check(f"README:{n}", f"T790 {reading} {field}", num(value),
              unit(reading, "triple", "AB", "phrase")[field])
check(f"README:{start+4}", "T790 ZL3b other, with apostrophe", 65,
      unit("ZL3b", "triple", "AB", "phrase")["apostrophe"])

check(f"README:{line_of('has no rows')}", "flagged.csv rows", 0, len(read(NEW / "flagged.csv")))
inputs = [r for r in producers if r["role"] == "input"]
for label, pct, count, quoted_row in (("False", "false_pct", "false", ("F414", "119", "3290", "3.6170")),
                                      ("Lost", "lost_pct", "lost", ("F071", "93", "1931", "4.8162"))):
    top = max((r for r in inputs if r[pct]), key=lambda r: float(r[pct]))
    n = line_of(f"| {label}, T")
    q = cell(readme[n-1])
    check(f"README:{n}", f"largest {label.lower()} share finding", quoted_row[0], top["finding"])
    check(f"README:{n}", f"largest {label.lower()} share count", num(q[2]), top[count])
    check(f"README:{n}", f"largest {label.lower()} share emitted", num(q[3]), top["emitted"])
    check(f"README:{n}", f"largest {label.lower()} share pct", q[4].rstrip("%"), top[pct])

check(f"README:{line_of('21 overlapping')}", "loader screens flagged", 21, len(loaders))
check(f"README:{line_of('21 overlapping')}", "loaders behind those flags", "t409_label_closers.words",
      " ".join(sorted({r["loader"] for r in loaders})))

start = line_of("| T409 filter applied") + 1
for i, reading in enumerate(("ZL3b", "IT2a"), 1):
    n = start + i
    q = cell(readme[n-1])
    row = unit(reading, "pair", parser="long")
    for column, field, value in zip(("emitted", "false", "lost", "blocked by ?"),
                                    ("emitted", "false", "lost", "blocked_unknown"), q[1:]):
        check(f"README:{n}", f"T409 {reading} {column}", num(value), row[field])

mapped = {r["finding"] for r in inventory if r["status"] == "mapped"}
with_input = {r["finding"] for r in producers if r["role"] == "input"} & mapped
status = {"Mapped, input": len(with_input), "Mapped, parent only": len(mapped - with_input)}
for name, key in (("Helper candidate", "helper candidate"), ("Static candidate", "static candidate"),
                  ("No direct site assigned", "no direct site assigned")):
    status[name] = sum(r["status"] == key for r in inventory)
for name, got in status.items():
    n = line_of(f"| {name} |")
    check(f"README:{n}", f"findings: {name}", num(cell(readme[n-1])[1]), got)


def f902(text, label, quoted, replayed):
    if text not in finding:
        raise ValueError("F902 does not say " + text)
    check("F902", label, quoted, replayed)


zl, it = (unit(r, "break-four") for r in ("ZL3b", "IT2a"))
f902("119 of 3,290", "T386 false windows", 119, zl["false"])
f902("119 of 3,290", "T386 emitted", 3290, zl["emitted"])
f902("3.6%", "T386 share", "3.6", f"{float(zl['false_pct']):.1f}")
pos = unit("ZL3b", "pos-6", "A", "all", "braceless")
f902("93 of 1,931", "T060 lost", 93, pos["lost"])
f902("93 of 1,931", "T060 emitted", 1931, pos["emitted"])
f902("4.8%", "T060 share", "4.8", f"{float(pos['lost_pct']):.1f}")
zl, it = (unit(r, "triple", "AB", "phrase") for r in ("ZL3b", "IT2a"))
f902("195 false windows in ZL", "T790 ZL false", 195, zl["false"])
f902("69 in IT2a", "T790 IT2a false", 69, it["false"])
f902("removes 62", "T790 ZL blocked", 62, zl["blocked_unknown"])
f902("all 69", "T790 IT2a blocked", 69, it["blocked_unknown"])
f902("leaving 133", "T790 ZL left", 133, zl["unknown_false"])
zl, it = (unit(r, "pair") for r in ("ZL3b", "IT2a"))
f902("ZL 164 of 30,167", "T328 ZL false", 164, zl["false"])
f902("ZL 164 of 30,167", "T328 ZL emitted", 30167, zl["emitted"])
f902("IT2a 49 of 29,855", "T328 IT2a false", 49, it["false"])
f902("IT2a 49 of 29,855", "T328 IT2a emitted", 29855, it["emitted"])
zl, it = (unit(r, "triple", "B", "phrase") for r in ("ZL3b", "IT2a"))
f902("B triples 68 and 18", "T799 ZL false", 68, zl["false"])
f902("B triples 68 and 18", "T799 IT2a false", 18, it["false"])
zl, it = (unit(r, "touch", "B") for r in ("ZL3b", "IT2a"))
f902("in B 44 and 7", "T806 rule ZL false", 44, zl["false"])
f902("in B 44 and 7", "T806 rule IT2a false", 7, it["false"])
f902("12,725 B pairs", "T806 rule ZL emitted", 12725, zl["emitted"])
zl, it = (unit(r, "pair", parser="long") for r in ("ZL3b", "IT2a"))
f902("964 and 442", "T409 ZL false", 964, zl["false"])
f902("964 and 442", "T409 IT2a false", 442, it["false"])
f902("21 loader screens", "loader screens flagged", 21, len(loaders))
f902("44 findings with", "findings with input", 44, status["Mapped, input"])
f902("36 parent only", "findings parent only", 36, status["Mapped, parent only"])
f902("169 helper candidates", "helper candidates", 169, status["Helper candidate"])
f902("224 static candidates", "static candidates", 224, status["Static candidate"])
f902("421 no direct site", "no direct site", 421, status["No direct site assigned"])
f902("11 tables", "CSV tables", 11, len(list(NEW.glob("*.csv"))))
f902("24 independent checks", "independent rows", 24, len(read(NEW / "independent.csv")))

with (OUT / "compare.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["where", "number", "quoted", "replayed", "match"])
    w.writerows(checks)

files, digests = [], []
for old in sorted(OLD.glob("*.csv")):
    new, now = NEW / old.name, NEW / "current_map" / old.name
    today = "-"
    if now.exists() and old.name not in ("units.csv",):
        today = "identical" if now.read_bytes() == old.read_bytes() else "differs"
    files.append([old.name, old.stat().st_size,
                  "identical" if new.read_bytes() == old.read_bytes() else "DIFFERS", today])
for new in sorted(NEW.rglob("*.csv")):
    digests.append(f"{sha256(new.read_bytes()).hexdigest()}  {new.relative_to(NEW)}")
(NEW / "texts.sha256").write_text("\n".join(digests) + "\n")

with (OUT / "files.csv").open("w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["file", "bytes", "replay", "map_on_todays_ledger"])
    w.writerows(files)

for row in files:
    print(*row)
print(len(checks), "numbers,", sum(c[-1] == "NO" for c in checks), "differ")
