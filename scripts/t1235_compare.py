"""T1235: set every number in results/t802 and F904 against the replayed files. Writes results/t1235/compare.md.
Exit status 1 if any compared value differs.
Usage: t1235_compare.py"""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parent.parent
OLD, NEW, OUT = WORK / "results/t802", WORK / "results/t1235/replay", WORK / "results/t1235/compare.md"
ED = ("IT2a-n", "CD2a-n", "RF1b-e")

README = (OLD / "README.md").read_text()
items = {r["finding"]: r for r in csv.DictReader(open(NEW / "items.csv", newline=""))}
checks = json.loads((NEW / "checks.json").read_text())
zl = {r["finding"]: r for r in csv.DictReader(open(NEW / "zl_alone.csv", newline=""))}
flagged = {r["finding"] for r in csv.DictReader(open(WORK / "results/t793/flagged.csv", newline=""))}
rows = []


def add(where, what, old, new):
    rows.append((where, what, str(old), str(new), old == new))


def find(pattern, text=README):
    m = re.search(pattern, text)
    assert m, pattern
    return [int(x.replace(",", "")) for x in m.groups()]


def ids(text):
    return sorted(re.findall(r"F\d{3}", text))


def of(*arms):
    return sorted(f for f, r in items.items() if r["it2a_arm"] in arms)


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def table(heading):
    body = README.split(f"## {heading}", 1)[1].split("\n## ", 1)[0]
    return [cells(l) for l in body.splitlines() if re.match(r"\| F\d", l)]


def samples(finding):
    out = {}
    for part in zl[finding]["T793 all editions (changed/original)"].split("; "):
        edition, key, count = part.split(" ")
        out[edition, key] = count.replace("/", " / ")
    return out


own, mixed, at_zl, none = of("yes"), of("yes (mixed)"), of("yes (at ZL's positions)"), of("no", "partly")
alone = sorted(f for f, r in items.items() if r["zl_alone"] == "yes")
tasks = {r["task"] for r in items.values()}

for f in ("items.csv", "checks.json", "zl_alone.csv"):
    a, b = (OLD / f).read_bytes(), (NEW / f).read_bytes()
    add("file", f"{f} sha256", hashlib.sha256(a).hexdigest()[:16], hashlib.sha256(b).hexdigest()[:16])

add("README call", "own-marks findings, of", find(r"for (\d+) of (\d+) findings"), [len(own) + len(mixed), len(items)])
add("README call", "on ZL's gaps alone", find(r"(\d+) findings rest on ZL's gaps alone"), [len(alone)])
add("README counts", "T793 flagged findings", find(r"T793 flags (\d+) findings"), [len(flagged)])
add("README counts", "findings audited, producing tasks", find(r"other (\d+) come from (\d+) producing"), [len(items), len(tasks)])
for name, label, group in (("own marks", "IT2a arm on IT2a's own", own), ("mixed", "Mixed:", mixed),
                           ("ZL positions", "IT2a words read at", at_zl), ("no or partial arm", "No IT2a arm, or", none)):
    line = next(l for l in README.splitlines() if l.startswith(f"| {label}"))
    add("README counts table", f"{name}: count", int(cells(line)[2]), len(group))
    add("README counts table", f"{name}: findings", sorted(set(ids(cells(line)[1]))), group)
add("README counts table", "total", find(r"\| Total \| \| (\d+) \|"), [len(own + mixed + at_zl + none)])
m = re.search(r"\*\*(\d+)\*\* findings, ((?:F\d+, )+F\d+) \(list below\)\. The other (\d+)", README)
add("README counts", "ZL-alone count, rest", [int(m[1]), int(m[3])], [len(alone), len(items) - len(alone)])
add("README counts", "ZL-alone findings", ids(m[2]), alone)

L1, L2, L2c, L3 = (checks[k] for k in ("L1_t328_lines", "L2_t434_vlines_all", "L2_t434_vlines_clean_P0_P1", "L3_t418c_full_lines"))
add("README loaders", "L1 lines, agree, differ, one-sided", find(r"([\d,]+) paragraph lines: ([\d,]+) agree, (\d+) differ by one .*?, (\d+) one-sided"),
    [L1["lines"], L1["agree"], L1["differ"], L1["loader_only"] + L1["alignment_only"]])
add("README loaders", "L2 lines, agree, differ", find(r"\| ([\d,]+) lines: ([\d,]+) agree, (\d+) differ\. On the clean"),
    [L2["lines"], L2["agree"], L2["differ"]])
add("README loaders", "L2 clean P0/P1 agree, of", find(r"use: ([\d,]+) of ([\d,]+) agree"), [L2c["agree"], L2c["lines"]])
add("README loaders", "T793 lines covered by L2", find(r"All (\d+) T793 lines are covered"),
    [checks["alignment_lines"] - checks["alignment_outside_L2_lines"]])
add("README loaders", "L3 lines, agree, differ", find(r"\| ([\d,]+) lines: ([\d,]+) agree, (\d+) differ\. It keeps"),
    [L3["lines"], L3["agree"], L3["differ"]])
add("README loaders", "off-by-one lines", find(r"the (\d+) off-by-one lines"), [L1["differ"]])

t797 = json.loads((WORK / "results/t797/source.json").read_text())
add("T797 source.json", "L1 lines, first-gap lines, agree, differ, one-sided",
    [t797["lines"], t797["first_gap_lines"], t797["agree"], t797["differ_by_count"], t797["loader_only"] + t797["alignment_only"]],
    [L1["lines"], L1["first_gap_lines"], L1["agree"], L1["differ"], L1["loader_only"] + L1["alignment_only"]])
add("T797 source.json", "differing loci", sorted(t797["differ_by_count_loci"]), L1["differ_loci"])

zt = table("Findings on ZL's gaps alone")
add("README ZL-alone table", "findings", [r[0] for r in zt], sorted(zl))
for f, task, _why, it, cd, rf, sample in zt:
    key = sample.replace(", ", "/")
    got = samples(f)
    # README names the sub-experiment (T422b) where zl_alone.csv names the task (T422)
    add("README ZL-alone table", f"{f} task number", task.rstrip("abcdefg"), zl[f]["task"])
    add("README ZL-alone table", f"{f} {key} IT2a, CD2a, RF1b-e", [it, cd, rf], [got[e, key] for e in ED])
tri = find(r"F822 also has changes of (\d+) / (\d+) \(IT2a\), (\d+) / (\d+) \(CD2a\) and (\d+) / (\d+) \(RF1b-e\)")
# T793's counts.csv, since IT2a's 3.3% is under the flag level and so absent from flagged.csv and zl_alone.csv
counts = {r["edition"]: r for r in csv.DictReader(open(WORK / "results/t793/counts.csv", newline=""))
          if r["finding"] == "F822" and r["sample"] == "mapped-three"}
add("README ZL-alone notes (T793 counts.csv)", "F822 mapped-three IT2a, CD2a, RF1b-e", tri,
    [int(counts[e][k]) for e in ED for k in ("changed", "original")])
marg = find(r"F478 also has margin (\d+) / (\d+) \(CD2a\)")
got = [v for k, v in samples("F478").items() if k[0] == "CD2a-n" and k[1].startswith("margin/")]
add("README ZL-alone notes", "F478 margin CD2a", marg, [int(x) for v in got for x in v.split(" / ")])

pt = table("Per-item table")
add("README per-item table", "findings in order", [r[0] for r in pt], list(items))
for r in pt:
    f, task, arm, loader, chain, changed = r[0], r[1], r[3], r[5], r[6], r[7]
    n = items[f]
    add("README per-item table", f"{f} task, arm, loader", [task, arm, loader], [n["task"], n["it2a_arm"], n["loader_class"]])
    add("README per-item table", f"{f} file:line chain", chain, n["loader_chain"])
    add("README per-item table", f"{f} T793 IT2a changed", changed, f"{n['t793_IT2a_changed']} ({n['t793_IT2a_sample']})")

claim = next(r for r in csv.DictReader(open(WORK / "findings.csv", newline="")) if r["id"] == "F904")
text = list(claim.values())
c, nums = next(v for v in text if v.startswith("T802:")), next(v for v in text if v.startswith("26 producing"))
add("F904 claim", "findings audited", find(r"of the (\d+) findings", c), [len(items)])
add("F904 claim", "own-marks findings", find(r"four, (\d+) have", c), [len(own)])
add("F904 claim", "rest on ZL's gaps alone", "nine" if "but nine rest" in c else None, "nine" if len(alone) == 9 else str(len(alone)))
m = re.search(r"alone: (.*?) have no IT2a arm on gaps, and (F\d+) reads", c)
add("F904 claim", "no or partial arm findings", ids(m[1]), none)
add("F904 claim", "read at ZL's positions", [m[2]], at_zl)
add("F904 claim", "F462 is the mixed finding", ["F462"], mixed)
add("F904 numbers", "producing tasks, own marks", find(r"(\d+) producing tasks; own marks (\d+)", nums), [len(tasks), len(own)])
add("F904 numbers", "own-marks findings", ids(re.search(r"own marks \d+ \((.*?)\)", nums)[1]), own)
m = re.search(r"F462 mixed \(items ([\d, ]+) own marks; ([\d, ]+) read", nums)
n = re.search(r"for items ([\d, ]+); gaps discarded for items ([\d, ]+)", items["F462"]["gap_source"])
add("F904 numbers", "F462 own-mark items, space items", [m[1], m[2]], [n[1], n[2]])

bad = [r for r in rows if not r[4]]
with open(OUT, "w") as out:
    out.write(f"# T1235 compared values\n\n{len(rows)} compared, {len(rows) - len(bad)} equal, {len(bad)} differ.\n\n")
    out.write("| Where | Value | T802 | Replay | Equal |\n|---|---|---|---|---|\n")
    for where, what, old, new, ok in rows:
        out.write("| " + " | ".join(x.replace("|", "\\|") for x in (where, what, old, new)) + f" | {'yes' if ok else 'NO'} |\n")
print(f"{len(rows)} compared, {len(bad)} differ")
for r in bad:
    print("DIFF", r[:4])
sys.exit(1 if bad else 0)
