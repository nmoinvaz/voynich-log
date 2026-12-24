"""Compare T434b's reported values with the recount. Usage: t1737_check.py SEED_DIR RESULTS_DIR
SEED_DIR holds seed0.tsv .. seed19.tsv from t1737_count.py; checks.csv goes to RESULTS_DIR/t1737."""
import csv, math, re, statistics, sys
from pathlib import Path

seeds_dir, results = Path(sys.argv[1]), Path(sys.argv[2])
runs = [dict(l.rstrip("\n").split("\t") for l in open(seeds_dir / f"seed{s}.tsv")) for s in range(20)]
NUM = r"([+-]?\d*\.?\d+)"
CI = rf"{NUM} \({NUM} to {NUM}\)"
checks = []


def check(name, key, target, deciding):
    """target is the printed string; the tolerance follows plan.md."""
    vals = [float(r[key]) for r in runs]
    decimals = len(target.split(".")[1]) if "." in target else 0
    half = 0.5 * 10 ** -decimals
    se = statistics.stdev(vals) if len(set(vals)) > 1 else 0.0
    tol = 4 * math.sqrt(2) * se + half
    ok = abs(float(target) - vals[0]) <= tol + 1e-9
    checks.append([name, target, f"{vals[0]:.{decimals + 2}f}", f"{tol:.{decimals + 2}f}",
                   "yes" if deciding else "no", "pass" if ok else "FAIL"])


def flag(name, key, want, deciding):
    got = runs[0][key]
    same = sum(r[key] == want for r in runs)
    checks.append([name, want, f"{got} ({same} of 20 seeds)", "exact", "yes" if deciding else "no",
                   "pass" if got == want else "FAIL"])


def sections(path):
    ed = None
    for line in open(path, encoding="utf-8"):
        m = re.match(r"### (ZL|IT2a)\b", line)
        if m:
            ed = m[1]
        elif line.startswith("### "):
            ed = None
        yield ed, line.rstrip("\n")


def triple(label, key, groups, deciding, names=("F", "lo", "hi")):
    for n, t in zip(names, groups):
        check(f"{label} {n}", f"{key}|{n}", t, deciding)


old = results / "t434"
for doc in ("t434b.md", "t434b_controls.md", "t434b_controls_v1.md"):
    v1 = "v1" in doc
    for ed, line in sections(old / doc):
        m = re.match(rf"\| (\w+) poured \| (\w+) \| (\d+) \| {CI} \| {NUM}% \| {CI} \|", line)
        if m:
            src, rule, n = m[1], m[2], m[3]
            key, label = f"{ed}|{src}|{rule}", f"{doc} {ed} {src} {rule}"
            dec = src in ("Naibbe", "Timm") and not v1
            check(f"{label} lines", f"{key}|n", n, dec)
            triple(label, key, m.groups()[3:6], dec)
            check(f"{label} shortening", f"{key}|short", m[7], False)
            triple(label, key, m.groups()[7:10], False, ("G", "Glo", "Ghi"))
        m = re.match(rf"\| Voynich (?:ZL|IT2a) \| ([\w ]+?) \| (\d+) \| {CI} \| {NUM}% \|", line)
        if m:
            key, label = f"{ed}|V|{m[1]}", f"{doc} {ed} Voynich {m[1]}"
            dec = m[1] == "all"
            check(f"{label} lines", f"{key}|n", m[2], dec)
            triple(label, key, m.groups()[2:5], dec)
            check(f"{label} shortening", f"{key}|short", m[6], False)
        m = re.match(r"Controls \((ZL|IT2a)", line)
        if m:
            e = m[1]
            nums = re.findall(r"[+-]\d\.\d+", line)
            label = f"{doc} {e} controls"
            if v1:
                for src, t in zip(("Latin", "Italian", "German", "Naibbe", "Timm"), nums[:5]):
                    check(f"{label} {src} fit lo", f"{e}|{src}|fit|lo", t, False)
                for r in runs:
                    r[f"{e}|maxthr"] = str(max(float(r[f"{e}|{s}|threshold|F"])
                                               for s in ("Latin", "Italian", "German", "Naibbe", "Timm")))
                check(f"{label} largest threshold F", f"{e}|maxthr", nums[5], False)
                for k, t in zip(("greedy", "threshold", "fit", "bar"), nums[6:10]):
                    check(f"{label} median {k}", f"{e}|median|{k}", t, False)
                flag(f"{label} gate", f"{e}|gate1", "1", False)
            else:
                for (src, rule, n), t in zip((("Naibbe", "fit", "lo"), ("Timm", "fit", "lo"),
                                              ("Naibbe", "threshold", "hi"), ("Timm", "threshold", "hi")), nums[:4]):
                    check(f"{label} {src} {rule} {n}", f"{e}|{src}|{rule}|{n}", t, True)
                for k, t in zip(("greedy", "threshold", "fit", "bar"), nums[4:8]):
                    check(f"{label} mean {k}", f"{e}|mean|{k}", t, True)
                flag(f"{label} gate", f"{e}|gate", "1", True)
        for start, name in (("| Timm, own", "Timm own"), ("| Human handwritten", "gibberish")):
            if line.startswith(start):
                m = re.search(rf"\| (\d+) \| {CI} \| {NUM}% \|", line)
                check(f"{doc} {name} lines", f"own|{name}|n", m[1], False)
                triple(f"{doc} {name}", f"own|{name}", m.groups()[1:4], False)
                check(f"{doc} {name} shortening", f"own|{name}|short", m[5], False)
        if "Verdict by the fixed rule" in line:
            flag(f"{doc} call", "call", re.search(r"\*\*(\w+)", line)[1], True)

for ed, line in sections(old / "t434b2.md"):
    m = re.match(rf"Voynich: F {CI}; penultimate {CI}\.", line)
    if m:
        triple(f"t434b2 {ed} Voynich", f"{ed}|V|all", m.groups()[:3], False)
        triple(f"t434b2 {ed} Voynich penultimate", f"{ed}|V|penult", m.groups()[3:], False)
    m = re.match(rf"\| (Naibbe|Timm|Latin) \| ([\w =]+?) \| (\d\.\d) \| {CI} \| {CI} \|", line)
    if m:
        key = f"{ed}|b2|{m[1]}|{m[2]}|{m[3]}"
        label = f"t434b2 {ed} {m[1]} {m[2]} noise {m[3]}"
        triple(label, key, m.groups()[3:6], False)
        triple(f"{label} penultimate", f"{key}|pen", m.groups()[6:], False)

HANDS = {"hand 1 (A)": "hand1", "hand 2 (B)": "hand2", "hand 3 (B)": "hand3",
         "hand 2, quire M": "hand2 M", "hand 2, other quires": "hand2 other"}
for ed, line in sections(old / "t434h.md"):
    m = re.match(rf"\| (hand [^|]+?) \| (\d+) \| {CI} \|", line)
    if m:
        key = f"{ed}|V|{HANDS[m[1]]}"
        check(f"t434h {ed} {m[1]} lines", f"{key}|n", m[2], False)
        triple(f"t434h {ed} {m[1]}", key, m.groups()[2:], False)

SETS = {"full lines (T434b)": "all", "full lines, last word not ending in m": "nom", "paragraph-final lines": "final"}
for line in open(old / "t434r.md", encoding="utf-8"):
    m = re.match(rf"\| (ZL|IT2a) \| ([^|]+?) \| (\d+) \| {CI} \|", line)
    if m and m[2] in SETS:
        key = f"{m[1]}|V|{SETS[m[2]]}"
        check(f"t434r {m[1]} {m[2]} lines", f"{key}|n", m[3], False)
        triple(f"t434r {m[1]} {m[2]}", key, m.groups()[3:], False)

# rounded values quoted in F495 and results/t434/summary.md
for key, t, dec in [
        ("ZL|V|all|F", ".218", True), ("ZL|V|all|lo", ".178", True), ("ZL|V|all|hi", ".262", True),
        ("IT2a|V|all|F", ".179", True), ("IT2a|V|all|lo", ".131", True), ("IT2a|V|all|hi", ".242", True),
        ("ZL|mean|fit", ".12", True), ("ZL|mean|bar", ".073", True),
        ("ZL|V|hand1|F", ".17", False), ("ZL|V|hand2|F", ".25", False), ("ZL|V|hand3|F", ".25", False)]:
    check(f"F495 {key}", key, t, dec)
for key, t, dec in [
        ("ZL|mean|threshold", ".028", True), ("ZL|mean|greedy", ".093", True), ("ZL|mean|fit", ".119", True),
        ("ZL|mean|bar", ".073", True), ("IT2a|mean|bar", ".071", True),
        ("IT2a|V|hand1|F", ".16", False), ("IT2a|V|hand2|F", ".23", False), ("IT2a|V|hand3|F", ".17", False),
        ("ZL|V|final|F", ".028", False), ("IT2a|V|final|F", ".024", False),
        ("ZL|V|nom|F", ".214", False), ("IT2a|V|nom|F", ".175", False)]:
    check(f"summary.md {key}", key, t, dec)

out = results / "t1737"
with open(out / "checks.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "target", "recount", "tolerance", "deciding", "pass"])
    w.writerows(checks)
for dec in ("yes", "no"):
    got = [c for c in checks if c[4] == dec]
    print(f"deciding={dec}: {sum(c[5] == 'pass' for c in got)} of {len(got)} pass")
for c in checks:
    if c[5] == "FAIL":
        print("FAIL", *c[:5], sep=" | ")
