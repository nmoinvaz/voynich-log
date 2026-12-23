import csv
import json
import re
import subprocess
import sys
from pathlib import Path

import t1262_recount as t

ROOT = Path(__file__).resolve().parents[1]
RES = json.loads((ROOT / "results/t1262/recount.json").read_text())
UNITS = {"Post-stem words (primary)": "post", "Same-page line openers (reference)": "openers",
         "Last word before split under first word after split (beside)": "last",
         "Post-stem": "post", "Openers": "openers", "Last before split": "last"}
ROWS = []
MD, NOTES = "results/t721/t721.md", "results/t721/notes.md"
AT = [""]


def find(path, needle):
    lines = (ROOT / path).read_text().splitlines()
    return next((f"{path}:{n}" for n, line in enumerate(lines, 1) if needle in line), path)


def add(name, theirs, mine, ok, kind):
    where = AT[0]
    if name.startswith("notes "):
        where = find(NOTES, theirs.lstrip("0") if theirs.startswith("0.") else theirs)
    elif name.startswith("F811 "):
        where = find("findings.csv", "F811,T721")
    ROWS.append([name, theirs, mine, "pass" if ok else "FAIL", kind, where])


def exact(name, theirs, mine):
    """theirs is the printed text; mine is a number."""
    d = len(theirs.split(".")[1]) if "." in theirs else 0
    add(name, theirs, f"{mine:.{d}f}", float(f"{mine:.{d}f}") == float(theirs), "exact")


def drawn(name, theirs, pair):
    d = len(theirs.split(".")[1]) if "." in theirs else 0
    mean, sd = pair
    tol = 3 * sd + .5 * 10 ** -d
    add(name, theirs, f"{mean:.{d + 2}f}", abs(float(theirs) - mean) <= tol + 1e-12, f"draws, within {tol:.{d + 3}f}")


def text(name, theirs, ok, mine):
    add(name, theirs, mine, ok, "text")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def report():
    name, head = None, None
    for number, line in enumerate((ROOT / MD).read_text().splitlines(), 1):
        AT[0] = f"{MD}:{number}"
        m = re.match(r"#+ (ZL3b|IT2a)", line)
        if m:
            name = m.group(1)
        if line.startswith("ZL3b verdict"):
            v = re.findall(r"\d+(?:\.\d+)?", line.split("Post-stem pairs:")[1])
            post, ref = RES["ZL3b"]["post"], RES["ZL3b"]["openers"]
            for label, th, val in zip(["O", "pairs", "E", "O/E"], v[:4], [post["O"], post["pairs"], post["E"], post["OE"]]):
                exact(f"t721.md lead post {label}", th, val)
            drawn("t721.md lead post lo", v[4], post["lo"])
            drawn("t721.md lead post hi", v[5], post["hi"])
            drawn("t721.md lead post p", v[6], post["p"])
            for label, th, val in zip(["O", "E", "O/E"], v[7:10], [ref["O"], ref["E"], ref["OE"]]):
                exact(f"t721.md lead openers {label}", th, val)
            drawn("t721.md lead openers lo", v[10], ref["lo"])
            drawn("t721.md lead openers hi", v[11], ref["hi"])
        if not line.startswith("|"):
            head = None
            continue
        if line.startswith("|---"):
            continue
        row = cells(line)
        if head is None:
            head = row
            continue
        if head[0] == "Reading":
            g = RES[row[0]]["gate"]
            key = f"gate {row[0]}"
            exact(f"{key} pairs", row[1], g["pairs"])
            exact(f"{key} pages", row[2], g["pages"])
            exact(f"{key} exact E", row[3], g["E"])
            drawn(f"{key} null sd", row[4], RES[row[0]]["post"]["sd"])
            drawn(f"{key} cut", row[5], RES[row[0]]["post"]["cut"])
            exact(f"{key} planted total", row[6], g["target"])
            exact(f"{key} completed", row[7], g["completed"][0])
            drawn(f"{key} detected", row[8], g["detected"])
            drawn(f"{key} false positives", row[9], g["false"])
            text(f"{key} verdict", row[10], (g["detected"][0] >= 16) == (row[10] == "testable"), f"{g['detected'][0]:.2f} of 20")
        elif head[0] == "Units" and head[1] == "Pairs":
            s = RES[name][UNITS[row[0]]]
            key = f"{name} {UNITS[row[0]]}"
            for i, k in enumerate(["pairs", "pages", "O", "E", "OE"], 1):
                exact(f"{key} {k}", row[i], s[k])
            lo, hi = row[6].split(" to ")
            drawn(f"{key} lo", lo, s["lo"])
            drawn(f"{key} hi", hi, s["hi"])
            drawn(f"{key} p", row[7], s["p"])
        elif head[0] == "Units":
            s = RES[name][UNITS[row[0]]]
            for pair, cell in zip(head[1:], row[1:]):
                o, e, oe = re.match(r"(\d+)/([\d.]+) = ([\d.]+)", cell).groups()
                mo, me = s["per"][pair.replace("ch", "C").replace("sh", "H")]
                key = f"{name} {UNITS[row[0]]} {pair}"
                exact(f"{key} O", o, mo)
                exact(f"{key} E", e, me)
                exact(f"{key} O/E", oe, mo / me)
        elif head[0] == "Class":
            for k, col in (("post", 1), ("openers", 4)):
                o, e = RES[name][k]["same"][row[0]]
                key = f"{name} {k} same-glyph {row[0]}"
                exact(f"{key} O", row[col], o)
                exact(f"{key} E", row[col + 1], e)
                if row[col + 2] == "-":
                    text(f"{key} O/E", "-", e < 1, f"E {e:.2f} below 1")
                else:
                    exact(f"{key} O/E", row[col + 2], o / e)


def same_glyph(name, k):
    o = sum(v[0] for v in RES[name][k]["same"].values())
    e = sum(v[1] for v in RES[name][k]["same"].values())
    return o, e


def prose():
    """Numbers in notes.md and F811."""
    z, i = RES["ZL3b"], RES["IT2a"]
    for src in ("notes", "F811"):
        for label, th, val in [("post O", "49", z["post"]["O"]), ("post E", "31.4", z["post"]["E"]),
                               ("post O/E", "1.56", z["post"]["OE"]), ("pairs", "452", z["post"]["pairs"]),
                               ("pages", "87", z["post"]["pages"]), ("openers O/E", "1.79", z["openers"]["OE"]),
                               ("last O/E", "0.99", z["last"]["OE"]), ("IT2a post O/E", "1.47", i["post"]["OE"]),
                               ("IT2a post O", "50", i["post"]["O"]), ("IT2a post E", "33.9", i["post"]["E"])]:
            exact(f"{src} {label}", th, val)
        for label, th, val in [("post lo", "1.30", z["post"]["lo"]), ("post hi", "1.88", z["post"]["hi"]),
                               ("post p", "0.0001", z["post"]["p"]), ("openers lo", "1.63", z["openers"]["lo"]),
                               ("openers hi", "1.95", z["openers"]["hi"]), ("IT2a post p", "0.0002", i["post"]["p"])]:
            drawn(f"{src} {label}", th, val)
    for label, th, val in [("openers O", "225", z["openers"]["O"]), ("openers E", "125.8", z["openers"]["E"]),
                           ("last O", "51", z["last"]["O"]), ("last E", "51.3", z["last"]["E"]),
                           ("IT2a last O", "52", i["last"]["O"]), ("IT2a last E", "50.4", i["last"]["E"]),
                           ("IT2a last O/E", "1.03", i["last"]["OE"]), ("IT2a pairs", "465", i["post"]["pairs"]),
                           ("gate planted ZL3b", "43", z["gate"]["target"]), ("gate planted IT2a", "46", i["gate"]["target"])]:
        exact(f"notes {label}", th, val)
    for label, th, val in [("IT2a post lo", "1.23", i["post"]["lo"]), ("IT2a post hi", "1.75", i["post"]["hi"]),
                           ("last lo", "0.81", z["last"]["lo"]), ("last hi", "1.16", z["last"]["hi"]),
                           ("last p", "0.567", z["last"]["p"])]:
        drawn(f"notes {label}", th, val)
    for src in ("notes", "F811"):
        for name in ("ZL3b", "IT2a"):
            drawn(f"{src} gate detected {name}", "20", RES[name]["gate"]["detected"])
        drawn(f"{src} gate false ZL3b", "1", z["gate"]["false"])
        drawn(f"{src} gate false IT2a", "0", i["gate"]["false"])
        ratios = [o / e for o, e in z["post"]["per"].values()]
        counts = [o for o, _ in z["post"]["per"].values()]
        text(f"{src} all seven post-stem O/E above 1", "7 of 7", min(ratios) > 1, f"{sum(r > 1 for r in ratios)} of 7")
        exact(f"{src} per-pair O/E min", "1.13", min(ratios))
        exact(f"{src} per-pair O/E max", "2.55", max(ratios))
        exact(f"{src} per-pair count min", "2", min(counts))
        exact(f"{src} per-pair count max", "21", max(counts))
        o, e = same_glyph("ZL3b", "post")
        exact(f"{src} same-glyph post O/E", "0.60", o / e)
        oo, oe = same_glyph("ZL3b", "openers")
        exact(f"{src} same-glyph openers O/E", "0.29", oo / oe)
        exact(f"{src} post q O", "0", z["post"]["same"]["q"][0])
        exact(f"{src} post q E", "3.7", z["post"]["same"]["q"][1])
    for label, th, val in [("same-glyph post O", "73", same_glyph("ZL3b", "post")[0]),
                           ("same-glyph post E", "121.5", same_glyph("ZL3b", "post")[1]),
                           ("same-glyph openers O", "59", same_glyph("ZL3b", "openers")[0]),
                           ("same-glyph openers E", "202.2", same_glyph("ZL3b", "openers")[1]),
                           ("IT2a same-glyph post O", "77", same_glyph("IT2a", "post")[0]),
                           ("IT2a same-glyph post E", "126.7", same_glyph("IT2a", "post")[1])]:
        exact(f"notes {label}", th, val)
    for label, th, k in [("IT2a same-glyph post O/E", "0.61", "post"), ("IT2a same-glyph openers O/E", "0.29", "openers")]:
        o, e = same_glyph("IT2a", k)
        exact(f"notes {label}", th, o / e)


def outside():
    found = {r["id"]: ",".join(str(v) for v in r.values()) for r in csv.DictReader((ROOT / "findings.csv").open())}
    text("notes T343 pairs", "452", "452 pairs" in found["F343"], "F343")
    text("F811 T343 IT2a link z", "-2.74", "z -2.74" in found["F343"], "F343")
    tables = (ROOT / "results/t658/tables.md").read_text().split("## ZL3b")[1].split("## GC2a")[0]
    observed, exp = 0, 0.0
    for a, b in (("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")):
        row = re.search(rf"^\| {a} \| {b} \| (\d+) \| ([\d.]+) \|", tables, re.M)
        observed, exp = observed + int(row.group(1)), exp + float(row.group(2))
    AT[0] = "results/t658/tables.md:168"
    exact("notes T658 ratio", "1.37", observed / exp)
    files = subprocess.run(["git", "-C", str(ROOT), "show", "--name-only", "--format=", "ee963fc3"],
                           capture_output=True, text=True, check=True).stdout.split()
    ok = "results/t721/gate_ZL3b.json" in files and not any("score_" in f for f in files)
    text("F811 gate committed before scoring", "ee963fc3", ok, "holds gate files, no score files")


def null_means():
    for name in ("ZL3b", "IT2a"):
        theirs = json.loads((ROOT / f"results/t721/gate_{name}.json").read_text())["null_mean"]
        AT[0] = f"results/t721/gate_{name}.json"
        drawn(f"gate {name} null mean", f"{theirs:.4f}", RES[name]["post"]["nullmean"])


def verdicts():
    out = {}
    for name in ("ZL3b", "IT2a"):
        post, ref = RES[name]["post"], RES[name]["openers"]
        p, hi = post["p"][0], post["hi"][0]
        own = ("untestable" if RES[name]["gate"]["detected"][0] < 16 else "run-start habit" if p < .05
               else "margin habit" if hi < ref["OE"] else "mixed")
        out[name] = own
        AT[0] = "results/t721/plan.md:28"
        text(f"{name} verdict", "run-start habit", own == "run-start habit", own)


report()
prose()
outside()
null_means()
verdicts()
with (ROOT / "results/t1262/checks.csv").open("w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["name", "T721", "recount", "pass", "tolerance", "where"])
    w.writerows(ROWS)
bad = [r for r in ROWS if r[3] != "pass"]
print(len(ROWS), "checks,", len(bad), "failed")
for r in bad:
    print(r)
