"""Compare T929's files and stated numbers with the replayed CSVs. Run from the worktree root."""
import csv
import gzip
import hashlib
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT / "results/t929", ROOT / "results/t1134/replay"
OUT = ROOT / "results/t1134"


def rows(path):
    with path.open(newline="") as f:
        return list(csv.reader(f))


def write(name, header, body):
    with (OUT / name).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(body)


def table(name):
    head, *body = rows(NEW / (name + ".csv"))
    return [dict(zip(head, r)) for r in body]


files, cells = [], []
for path in sorted(OLD.glob("*.csv")):
    a, b = path.read_bytes(), (NEW / path.name).read_bytes()
    old, new = rows(path), rows(NEW / path.name)
    numbers = 0
    for i, (x, y) in enumerate(zip(old, new, strict=True)):
        for j, (u, v) in enumerate(zip(x, y, strict=True)):
            if i and re.fullmatch(r"-?[\d.]+%?", u):
                numbers += 1
                cells.append((path.name, i, old[0][j], u, v, int(u == v)))
    files.append((path.name, len(old) - 1, numbers, hashlib.sha256(a).hexdigest()[:12],
                  hashlib.sha256(b).hexdigest()[:12], int(a == b)))
write("files.csv", "file rows numeric_cells sha256_t929 sha256_replay identical".split(), files)
with (OUT / "compare.csv.gz").open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as z:
    text = "file,row,column,t929,replay,match\n"
    z.write((text + "".join(",".join(map(str, c)) + "\n" for c in cells)).encode())

summary = {r["id"]: r for r in table("summary")}
allw = {r["scope"]: r for r in table("totals")}["all"]
causes = {(r["native_reason"], r["own_reason"]): int(r["moves"]) for r in table("causes")}
changes, moves = table("changes"), table("transitions")
over = {k: r for k, r in summary.items() if r["within_limit"] == "0"}
crossed = [k for k, r in summary.items() if r["crossing"] != "none"]


def n(v):
    return f"{int(v):,}"


def pct(k, digits=2):
    r = summary[k]
    return f"{100 * int(r['moved']) / int(r['total']):.{digits}f}%"


WORDS = {6: "six", 0: "no", 21: "21"}
six, herne = WORDS[len(over)], all(r["pool"] == "Herne" for r in over.values())
assert herne and not crossed
top = max(summary, key=lambda k: int(summary[k]["moved"]) / int(summary[k]["total"]))
h12 = summary["H12"]
quiet = [k for k, r in summary.items() if r["pool"] in ("explicit", "Paris")]
assert not [c for c in changes if c["id"] in quiet]
assert all((m["native_reason"] == "marked") == (m["own_reason"] == "marked") for m in moves)

readme = (OLD / "README.md").read_text()
finding = next(r for r in rows(ROOT / "findings.csv") if r[0] == "F1018")
t652 = next(r for r in rows(ROOT / "findings.csv") if r[0] == "F736")
task = next(r for r in rows(ROOT / "tasks.csv") if r[0] == "T929")
sources = {
    "README": readme,
    "F1018": " || ".join(finding[4:8]),
    "F736 caveat": t652[7],
    "T929 rule": task[6],
}
checks = []


def check(source, what, sentence):
    checks.append((source, what, sentence))


s = "README"
check(s, "breaching witnesses", f"on more than 5% of later lines in {six} of T652's {len(summary)} admitted manuscripts")
check(s, "all Herne", f"All {six} belong to the Herne collection.")
check(s, "highest share", f"{top} has the highest share.")
check(s, "crossings", "No witness crosses the 1,000 retained-line threshold.")
for k in over:
    r = summary[k]
    check(s, f"table row {k}", f"| {k} | {n(r['total'])} | {r['moved']} | {pct(k)} | {n(r['before'])} | {n(r['after'])} |")
check(s, "H12", f"It has {h12['moved']} moves among {n(h12['total'])} later lines, one below the largest passing count of {int(h12['total']) * 5 // 100}.")
panel = f"{100 * int(allw['moved']) / int(allw['total']):.2f}%"
check(s, "panel share", f"is {panel}.")
for label, key in (("First token to second", "first_to_second"), ("Second token to first", "second_to_first"),
                   ("Loss of a one-token line", "loss"), ("Recovery of a one-token line", "recovery")):
    check(s, label, f"| {label} | {n(allw[key])} |")
check(s, "total moves", f"| **Total moves** | **{n(allw['moved'])}** |")
check(s, "reason change only", f"| Same slot, different exclusion reason | {allw['reclassified']} |")
check(s, "cause keep to rare", f"| Kept before, excluded as rare with own vocabulary | {n(causes['keep', 'rare'])} |")
check(s, "cause keep to joined", f"| Kept before, excluded by the join comparison | {causes['keep', 'joined']} |")
check(s, "cause joined to keep", f"| Excluded by the join comparison before, now kept | {causes['joined', 'keep']} |")
check(s, "explicit splits", f"| Explicit split | {n(allw['marked'])} | {n(allw['marked'])} |")
for label, a, b in (("Inferred join", "old_joined", "own_joined"), ("Rare token excluded", "old_rare", "own_rare"),
                    ("Nonempty later lines", "before", "after")):
    check(s, label, f"| {label} | {n(allw[a])} | {n(allw[b])} |")
check(s, "denominator", f"The denominator is {n(allw['total'])} alphabetic physical later lines")
check(s, "unchanged collections", "For each of those three collections, the two passes agreed on every line.")
check(s, "explicit precedence", "Explicit marks take precedence in both passes across the entire panel.")
mutant = (OUT / "mutate_join.out").read_text().strip().splitlines()[-1]
check(s, "join mutation", f"`{mutant}`")

s = "F1018"
shares = ", ".join(f"{k} {pct(k)}" for k in ("H2", "H3", "H11", "H9", "H5", "H4"))  # F1018's own order
assert set(over) == {"H2", "H3", "H11", "H9", "H5", "H4"}
check(s, "finding", f"more than 5% of later lines move in {six} of the {len(summary)} admitted witnesses, all from the Herne collection ({shares})")
check(s, "moves", f"{n(allw['moved'])} moves over {n(allw['total'])} physical later lines ({panel} of the panel): {n(allw['first_to_second'])} first to second token, {allw['second_to_first']} second to first, {allw['loss']} one-token losses, {allw['recovery']} recovery")
check(s, "rare and H12", f"{n(causes['keep', 'rare'])} kept to rare decisions; H12 {h12['moved']} of {n(h12['total'])}, one below the largest passing count; no witness crosses 1,000 retained lines")
gate = (OUT / "gate_replay.out").read_text().split()
check(s, "gate", f"native gate reproduces {gate[1]} witnesses and {n(gate[2])} later lines")
check("F736 caveat", "T929 note", f"over 5% of later lines change their first retained token in {six} Herne witnesses (up to {pct(top, 1)})")
check("T929 rule", "admitted", f"Freeze T652's {gate[1]} admitted IDs")
check("T929 rule", "selected total", f"the selected later total {n(allw['before'])}")

flat = {k: " ".join(v.split()) for k, v in sources.items()}
quoted = [(src, what, sentence, int(sentence in flat[src])) for src, what, sentence in checks]
write("quoted.csv", "source item rebuilt_from_replay found_in_old_text".split(), quoted)

frozen = subprocess.run(["git", "show", "73172d79:results/t929/gate.csv"], cwd=ROOT, capture_output=True, check=True).stdout
print("gate.csv at 73172d79 equals replay:", frozen == (NEW / "gate.csv").read_bytes())
print(f"files identical: {sum(f[-1] for f in files)}/{len(files)}")
print(f"numeric cells equal: {sum(c[-1] for c in cells)}/{len(cells)}")
print(f"quoted items found: {sum(q[-1] for q in quoted)}/{len(quoted)}")
for q in quoted:
    if not q[-1]:
        print("MISSING", q[:3])

for name in ("README", "F1018"):
    text = flat[name].split(" ## Replay ")[0]
    spans = []
    for src, _, sentence in checks:
        if src == name:
            spans += [m.span() for m in re.finditer(re.escape(sentence), text)]
    text = re.sub(r"\]\([^)]*\)", lambda m: " " * len(m[0]), text)
    left = [text[max(0, m.start() - 30):m.end() + 15] for m in re.finditer(r"(?<![\w.])\d[\d,.]*", text)
            if not any(a <= m.start() < b for a, b in spans)]
    print(name, "numbers outside a checked item:", len(left))
    for x in left:
        print("   ", x)

print("| source | item | rebuilt from the replay | in old text |\n|---|---|---|---|")
for src, what, sentence, ok in quoted:
    print(f"| {src} | {what} | {sentence.strip('| ').replace('|', '·')} | {'yes' if ok else 'NO'} |")
print("\n| witness | later lines | T929 moves | replay moves | T929 share | replay share |\n|---|---:|---:|---:|---:|---:|")
head, *old = rows(OLD / "summary.csv")
for r in (dict(zip(head, x)) for x in old):
    b = summary[r["id"]]
    print(f"| {r['id']} | {n(b['total'])} | {r['moved']} | {b['moved']} | {r['share']} | {b['share']} |")
