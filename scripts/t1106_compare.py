"""T1106. Compare the replay of T806 with its committed results. Usage: t1106_compare.py

Writes compare.csv (every JSON value side by side) and quoted.md (every number quoted in
T806's README and plan or in the F901 row, against the replayed value) into results/t1106.
"""
import csv
import filecmp
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t

root = Path(__file__).resolve().parents[1]
old, new, out = root / "results/t806", root / "results/t1106/replay", root / "results/t1106"
IVTFF = Path.home() / "Source/voynich-log/dl/ivtff"
NAMES = ("fixture.json", "gate.json", "placebo.json", "score.json", "t806.svg")


def leaves(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, value


def number(v, digits=3, sign=True):
    text = f"{v:+.{digits}f}" if sign else f"{v:.{digits}f}"
    return text.replace("0.", ".", 1)


def p(v):
    return number(v, 2 if round(v, 3) >= .01 else 3, False)


def doubtful_spaces():
    """Commas among the word separators of ZL's B paragraph loci."""
    commas = dots = 0
    keep = False
    for line in (IVTFF / t.FILES["ZL"]).read_bytes().decode("latin-1").splitlines():
        if m := t.HEADER.match(line):
            keep = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L") == "B"
        elif keep and (m := t.LOCUS.match(line)):
            text = re.sub(r"<!.*?>", "", m[2]).replace("<~>", "<->")
            text = re.sub(r"<(?!->)[^>]*>", "", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", lambda a: a[1], text)
            commas += text.count(",")
            dots += text.count(".")
    return commas, dots


print("| File | cmp | sha256 of the replay |\n|---|---|---|")
for name in NAMES:
    digest = hashlib.sha256((new / name).read_bytes()).hexdigest()
    same = filecmp.cmp(old / name, new / name, shallow=False)
    print(f"| {name} | {'identical' if same else 'DIFFERS'} | `{digest[:16]}` |")

total = differ = 0
with open(out / "compare.csv", "w", newline="") as handle:
    rows = csv.writer(handle, lineterminator="\n")
    rows.writerow(["file", "value", "t806", "replay", "equal"])
    for name in NAMES[:-1]:
        a, b = (dict(leaves(json.loads((d / name).read_text()))) for d in (old, new))
        for key in dict.fromkeys([*a, *b]):
            equal = key in a and key in b and a[key] == b[key]
            total, differ = total + 1, differ + (not equal)
            rows.writerow([name, key, a.get(key), b.get(key), "yes" if equal else "NO"])
print(f"\nJSON values: {total} compared, {differ} differ")

fixture, gate, placebo, score = (json.loads((new / n).read_text()) for n in NAMES[:-1])
quoted = []


def add(what, where, said, got):
    quoted.append((what, where, said, got))


table = {("B", "ZL"): ("12,815", "+.095", ".001", "+.009", ".18", "-.012", "+.097", ".001", "-.017", ".85"),
         ("B", "IT"): ("12,540", "+.096", ".001", "+.008", ".19", "-.004", "+.093", ".001", "+.019", ".13"),
         ("A", "ZL"): ("4,261", "+.078", ".001", "+.001", ".49", "+.023", "+.066", ".001", "+.038", ".08"),
         ("A", "IT"): ("3,997", "+.058", ".001", "-.025", ".93", "-.009", "+.075", ".004", "+.008", ".38")}
for (language, name), said in table.items():
    g = score[language][name]
    got = (f"{g['input']['pairs'][0]:,}", number(g["E1"]), p(g["pE1"]), number(g["E2"]), p(g["pE2"]),
           number(g["E3"]), number(g["D"]), p(g["pD"]), number(g["L"]), p(g["pL"]))
    for what, a, b in zip(("pairs 1 apart", "E1", "p E1", "E2", "p E2", "E3", "D", "p D", "L", "p L"), said, got):
        cited = ("pairs 1 apart", "E1", "E2", "D", "p D", "p L") if language == "B" else ("D",)
        add(f"{language} {name} {what}", "README score table" + (", F901" if what in cited else ""), a, b)

arms = [("match-half", "D", "183", "183"), ("match", "L", "188", "177"), ("nothing", "D", "5", "10"),
        ("drift", "D", "1", "0"), ("line", "D", "0", "0"), ("shorten", "D", "9", "10"), ("split", "L", "9", "5")]
for label, statistic, *said in arms:
    for name, a in zip(("ZL", "IT"), said):
        add(f"gate {name} {label}, {statistic} calls of 200", "README gate table, F901", a,
            str(gate[name]["arms"][label]["calls"][statistic]))
add("gate result", "README", "pass", "pass" if gate["pass"] else "fail")

for name, d, e1, mean_e1, ell, split_e1, short_l in (("ZL", ".52", ".12", "+.011", "-.024", "+.064", "-.036"),
                                                     ("IT", ".55", ".09", "+.012", "-.050", "+.075", "-.024")):
    g = placebo[name]
    add(f"placebo {name} p D", "README, F901", d, p(g["pD"]))
    add(f"placebo {name} p E1", "README", e1, p(g["pE1"]))
    add(f"placebo {name} E1", "README", mean_e1, number(g["E1"]))
    add(f"placebo {name} L", "README, F901", ell, number(g["L"]))
    add(f"split arm {name} mean E1", "README, F901", split_e1, number(gate[name]["arms"]["split"]["mean"]["E1"]))
    add(f"split arm {name} D calls", "README, F901", "200", str(gate[name]["arms"]["split"]["calls"]["D"]))
    add(f"shortening arm {name} mean L", "README", short_l, number(gate[name]["arms"]["shorten"]["mean"]["L"]))
add("placebo IT p E2", "README", ".02", p(placebo["IT"]["pE2"]))
low = [f"{n} {k}" for n in ("ZL", "IT") for k in ("pE1", "pE2", "pD") if placebo[n][k] <= .05]
add("placebo values at p <= .05 among E1, E2, D", "README (one of six)", "IT pE2", ", ".join(low))
add("placebo testable", "README, plan", "yes", "yes" if placebo["testable"] else "no")
add("verdict", "README", "supported", score["verdict"])
add("long pairs found", "README, F901", "no", "yes" if score["long_pairs"] else "no")
add("fixture tied E1", "plan", ".50", number(fixture["tied"]["E1"], 2, False))
for name, key in (("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT")):
    said = re.search(rf"\| {name} \| `(\w+)`", (old / "plan.md").read_text())[1]
    add(f"sha256 {name}", "plan", said[:16], score["B"][key]["input"]["sha256"][:16])
commas, dots = doubtful_spaces()
add("ZL B doubtful spaces (recount)", "README, F901", "1,634", f"{commas:,}")
add("ZL B doubtful spaces, share of separators (recount)", "README, F901", "8.0%",
    f"{100 * commas / (commas + dots):.1f}%")

lines = ["| Quantity | Quoted in | T806 | Replay | Same |", "|---|---|---:|---:|---|"]
lines += [f"| {w} | {s} | {a} | {b} | {'yes' if a == b else 'NO'} |" for w, s, a, b in quoted]
(out / "quoted.md").write_text("\n".join(lines) + "\n")
print(f"quoted numbers: {len(quoted)} compared, {sum(a != b for _, _, a, b in quoted)} differ")
for w, _, a, b in quoted:
    if a != b:
        print("DIFF", w, a, b)
