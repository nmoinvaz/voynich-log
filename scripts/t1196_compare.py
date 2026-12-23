"""Compare T899's saved and replayed numbers and write the T1196 README."""
import csv
import gzip
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT/"results/t899"
NEW = ROOT/"results/t1196/replay"
NAMES = "margins gate trials coverage agreement score decision".split()


def rows(folder, name):
    with (folder/(name+".csv")).open(newline="") as handle:
        return list(csv.reader(handle))


def number(text):
    try:
        float(text)
    except ValueError:
        return False
    return True


files, cells = [], []
for name in NAMES:
    a, b = rows(OLD, name), rows(NEW, name)
    assert len(a) == len(b) and a[0] == b[0], name
    count = differ = 0
    for i, (x, y) in enumerate(zip(a[1:], b[1:], strict=True), 2):
        for column, u, v in zip(a[0], x, y, strict=True):
            count += number(u)
            differ += u != v
            cells.append((name+".csv", i, column, u, v, int(u == v)))
    same = (OLD/(name+".csv")).read_bytes() == (NEW/(name+".csv")).read_bytes()
    files.append((name+".csv", len(a)-1, count, differ, "identical" if same else "differs"))

buf = io.StringIO()
writer = csv.writer(buf, lineterminator="\n")
writer.writerow("file line column old replay same".split())
writer.writerows(cells)
(ROOT/"results/t1196/compare.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))


def records(name):
    head, *body = rows(NEW, name)
    return [dict(zip(head, r)) for r in body]


score = {r["reading"]: r for r in records("score")}
gate = {(r["reading"], r["odds"]): r for r in records("gate")}
agree = {r["family"]: r for r in records("agreement")}
# the header names two columns "family": the locus family, then the mismatch count
cover = {(r[0], r[1]): r for r in rows(NEW, "coverage")[1:]}
z, it = score["ZL3b"], score["IT2a"]


def short(value, places):
    return f"{float(value):.{places}f}".removeprefix("0")


quoted = []
for name, s, label in (("ZL3b", z, "ZL"), ("IT2a", it, "IT2a")):
    odds = "MH odds " if name == "ZL3b" else ""
    quoted.append(("F988", f"{label} {s['matched_label_flags']} of {s['matched_labels']} against "
                   f"{float(s['expected']):.1f}" + (" expected, " if name == "ZL3b" else ", ")
                   + f"{odds}{float(s['MH']):.2f}, p {short(s['upper_p'], 3)}"))
shared = sum(int(agree["L"][k]) for k in ("both", "ZL_only", "IT_only"))
quoted += [
    ("F988", f"{z['informative']} and {it['informative']} informative strata"),
    ("F988", f"only {agree['L']['both']} of {shared} shared label slots marked by either file"),
]
for name, s in score.items():
    quoted.append(("README", f"| {name} | {s['informative']} | {s['matched_label_flags']}/"
                   f"{s['matched_labels']} | {s['matched_running_flags']}/{s['matched_running']} | "
                   f"{float(s['expected']):.2f} | {float(s['MH']):.2f} | {short(s['upper_p'], 5)} |"))
for family, text in (("L", "Labels"), ("P", "Running")):
    a = agree[family]
    quoted.append(("README", "| " + " | ".join(
        [text] + [f"{int(a[k]):,}" for k in "slots both ZL_only IT_only neither".split()]) + " |"))
for family, text in (("L", "Labels"), ("P", "Running")):
    for name in ("ZL3b", "IT2a"):
        c = cover[name, family]
        eligible, absent, duplicate, mismatch, count, invalid, kept = map(int, c[3:])
        values = [eligible, absent, count, duplicate+mismatch+invalid, kept]
        quoted.append(("README", f"| {name} | {text} | "
                       + " | ".join(f"{v:,}" for v in values) + " |"))
for name in ("ZL3b", "IT2a"):
    one, six = gate[name, "1"], gate[name, "6"]
    quoted.append(("README", f"| {name} | {one['cutoff']} | {short(one['exact_probability'], 4)} | "
                   f"{one['calls']} | {short(six['exact_probability'], 4)} | {six['calls']} |"))

with (ROOT/"findings.csv").open(newline="") as handle:
    finding = next(",".join(r) for r in csv.reader(handle) if r and r[0] == "F988")
sources = {"F988": finding, "README": (OLD/"README.md").read_text()}
found = [(source, text, text in sources[source]) for source, text in quoted]
exits = (NEW/"exits.txt").read_text().split("\n")[:-1]
ok = (all(f[3] == 0 and f[4] == "identical" for f in files) and all(f[2] for f in found)
      and [e.split()[1] for e in exits[:5]] == ["exit=0"]*4 + ["exit=1"]
      and exits[5].endswith("written=0")
      and "ValueError: paired index" in (NEW/"mutate_index.log").read_text())


def table(header, body):
    out = ["| " + " | ".join(header) + " |", "|" + "---|"*len(header)]
    out += ["| " + " | ".join(str(v).replace("|", "\\|") for v in r) + " |" for r in body]
    return "\n".join(out)


def every(name, keys):
    head, *body = rows(OLD, name)
    new = rows(NEW, name)[1:]
    out = []
    for x, y in zip(body, new, strict=True):
        label = " ".join(x[:keys])
        for column, u, v in zip(head[keys:], x[keys:], y[keys:], strict=True):
            out.append((label, column, u, v, "yes" if u == v else "NO"))
    return table(("row", "column", "T899", "replay", "same"), out)


calls = {}
for folder in (OLD, NEW):
    head, *body = rows(folder, "trials")
    for name, odds, _, x, call in body:
        t = calls.setdefault((name, odds), {}).setdefault(folder, [0, 0, 0])
        t[0] += 1
        t[1] += int(x)
        t[2] += int(call)
trials = [(f"{name} {odds}x", column, t[OLD][i], t[NEW][i], "yes" if t[OLD][i] == t[NEW][i] else "NO")
          for (name, odds), t in calls.items()
          for i, column in enumerate(("trials", "sum of synthetic_X", "calls"))]
pages = rows(OLD, "margins")[1:]

verdict = "supported" if ok else "refuted"
text = f"""# T1196 · Replay of T899

**{verdict.capitalize()}.** T899's gate and score were rerun unchanged. All seven CSVs are
byte-identical to results/t899, and all {len(found)} quoted strings from F988 and T899's README
follow from the replayed values. F988 stands as logged: undecided by T899's own rule, with only
ZL3b at p ≤ .05.

This is a replay. It runs the same code on the same files, so it does not test the method or add
evidence about the manuscript. [Plan](plan.md), [issue 799](https://github.com/nmoinvaz/voynich-log/issues/799).

## Files

{table(("file", "rows", "numbers", "cells differing", "cmp"), files)}

[compare.csv.gz](compare.csv.gz) lists every cell, old beside replayed.

## Quoted numbers

Each string is rebuilt from the replayed CSVs and searched for in the old text.

{table(("source", "string", "found"), [(s, t, "yes" if f else "NO") for s, t, f in found])}

## Every compared number

### score.csv

{every("score", 1)}

### gate.csv

{every("gate", 3).replace("| row |", "| reading cells odds |")}

### coverage.csv

{every("coverage", 2)}

### agreement.csv

{every("agreement", 1)}

### decision.csv

{every("decision", 1)}

### trials.csv

800 rows, identical line by line. Totals per arm:

{table(("arm", "total", "T899", "replay", "same"), trials)}

### margins.csv

{len(pages)} page and length cells, identical line by line:

{table(("reading", "page", "length", "labels", "running", "flags"), pages)}

## Commands

From the worktree root: `bash scripts/t1196_run.sh`, then
`python3.14 -I -B scripts/t1196_compare.py`. [plan.md](plan.md) spells out each step.

{table(("step", "exit", "seconds"), [[e.split()[0]] + [p.split("=")[1] for p in e.split()[1:]] for e in exits[:5]])}

mutate_index must exit 1: it stops at the paired-index fixture and wrote no file.

## Notes

- `scripts/t1196_run.py` only moves the output folder. No old script was changed or patched.
- The solver was not called.
- coverage.csv names two columns `family`: the locus family, then the count lost to a family
  mismatch. The values are right; a reader by column name gets the second.
- T899's plan says power at fourfold odds was insufficient. No script or output of T899 holds
  those pilot numbers, so they were not compared.
"""
(ROOT/"results/t1196/README.md").write_text(text)
print(verdict, *files, sum(f[2] for f in files), *[f for f in found if not f[2]], len(found), sep="\n")
