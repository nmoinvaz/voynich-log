"""Compare the two reports and F443 with the recount.

Usage: t1477_checks.py REPO   (writes REPO/results/t1477/checks.csv)
"""
import csv, json, math, re, sys
from pathlib import Path

REPO = Path(sys.argv[1])
OUT = REPO / "results/t1477"
code = json.load(open(OUT / "code.json"))
blind = json.load(open(OUT / "blind.json"))
rows = []


def add(name, target, recount, tol, deciding, ok, blind_value="", where=""):
    rows.append([name, target, recount, tol, "yes" if deciding else "no", "pass" if ok else "FAIL", blind_value, where])


def exact(name, target, recount, deciding=True, blind_value="", where=""):
    add(name, target, recount, "exact", deciding, str(target) == str(recount), blind_value, where)


def share_tol(printed, own, n=400):
    if printed in (0, 1) or own in (0, 1) or min(printed, own) <= 1 / 401:
        pbar = (round(n * printed) + round(n * own) + 1) / (2 * n + 2)
        se2 = 2 * pbar * (1 - pbar) / n
    else:
        se2 = 2 * own * (1 - own) / n
    return 4 * math.sqrt(se2) + 0.005


def share(name, printed, own, blind_value, where, deciding=True):
    tol = share_tol(printed, own)
    add(name, f"{printed:.2f}", f"{own:.4f}", f"{tol:.4f}", deciding, abs(printed - own) <= tol + 1e-12, blind_value, where)


def find(res, voynich, text, target, plant, task):
    for r in res["voynich" if voynich else "controls"]:
        if r["text"] == text and r["target"] == target and (voynich or (r["plant"] == plant and r["task"] in (task, "both"))):
            return r


def reading(wins):
    other = {k: v for k, v in wins.items() if k != "identity"}
    top = max(other, key=other.get, default=None)
    return f"stand-in for {top}" if top and other[top] >= 0.95 else "itself" if wins.get("identity", 0) >= 0.95 else "mixed"


summary = {}
for task in ("T412a", "T412a2"):
    path = f"results/{task.lower()}/{task.lower()}.md"
    unplanted, alarms, plants_ok, readings = 0, 0, True, {}
    listed = set()
    for no, line in enumerate(open(REPO / path), 1):
        if not re.match(r"\| (Latin|German|ZL|IT) [AB]", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        where = f"{path}:{no}"
        label, target, words, wins, gap, last = cells
        voynich = label.startswith(("ZL", "IT"))
        text = " ".join(label.split(",")[0].split()[:2])
        m = re.search(r"planted (\w) -> \w \(rate ([\d.]+)\)", label)
        plant, rate = (m[1], m[2]) if m else (None, None)
        t = target.split()[0]
        r = find(code, voynich, text, t, plant, task)
        b = find(blind, voynich, text, t, plant, task)
        name = f"{task} {label} {t}"
        if r is None:
            add(name, words, "missing", "exact", True, False, "", where)
            continue
        listed.add((text, t, plant))
        bw = b["words"] if b else ""
        if plant:
            p = float(rate)
            tol = 4 * math.sqrt(2 * r["src_words"] * p * (1 - p)) + 0.5
            add(f"{name} target words", words, r["words"], f"{tol:.1f}", True, abs(int(words) - r["words"]) <= tol, bw, where)
            exact(f"{name} rate", rate, f"{r['rate']:.2f}", True, f"{min(1, b['rate']):.2f}", where)
        else:
            exact(f"{name} target words", words, r["words"], True, bw, where)
        for item in wins.split(", "):
            k, v = item.rsplit(" ", 1)
            share(f"{name} share {k}", float(v), r["wins"].get(k, 0), b["wins"].get(k, 0) if b else "", where)
        g = re.match(r"([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\)", gap)
        for key, se, printed in (("gap", "gap_se", g[1]), ("lo", "lo_se", g[2]), ("hi", "hi_se", g[3])):
            tol = 4 * math.sqrt(2) * r[se] + 0.0005
            add(f"{name} {key}", printed, f"{r[key]:+.3f}", f"{tol:.3f}", False, abs(float(printed) - r[key]) <= tol,
                f"{b[key]:+.3f}" if b else "", where)
        br = ""
        if voynich:
            v = reading(r["wins"])
            exact(f"{name} reading", last, v, True, reading(b["wins"]) if b else "", where)
            if t == "y":
                readings[text] = v
        elif plant:
            ok = r["wins"].get(plant, 0) >= 0.95 and (task == "T412a" or r["rate"] < 1)
            plants_ok &= ok
            exact(f"{name} control", last, "pass" if ok else "FAIL", True,
                  "pass" if b["wins"].get(plant, 0) >= 0.95 else "FAIL", where)
        else:
            fa = reading(r["wins"]).startswith("stand-in")
            unplanted += 1
            alarms += fa
            exact(f"{name} control", last, "FALSE ALARM" if fa else "pass", True, "", where)
    want = {(x["text"], x["target"], x["plant"]) for x in code["controls"] if x["task"] in (task, "both")}
    got = {x for x in listed if not x[0].startswith(("ZL", "IT"))}
    exact(f"{task} control rows with no report line", 0, len(want - got), True, "", path)
    pooled = 1 / 52
    atol = 4 * math.sqrt(2 * 25 * pooled * (1 - pooled)) + 0.5
    add(f"{task} false alarms", 0, alarms, f"{atol:.2f}", True, alarms <= atol, "", path)
    exact(f"{task} positive control", "FAIL" if task == "T412a" else "pass", "pass" if plants_ok else "FAIL", True, "", path)
    exact(f"{task} negative control", "pass", "pass" if not alarms else "FAIL", True, "", path)
    per = []
    for layout in "AB":
        a, b_ = readings[f"ZL {layout}"], readings[f"IT {layout}"]
        per.append(f"{layout}: {a if a == b_ else 'undecided'}")
    if task == "T412a":
        exact(f"{task} verdict", "control-failed", "control-failed" if not (plants_ok and not alarms) else "; ".join(per), True, "", path)
    else:
        exact(f"{task} verdict", "A: mixed; B: mixed", "; ".join(per), True, "", path)
    summary[task] = unplanted

ys = [r for r in code["voynich"] if r["target"] == "y"]
bs = [r for r in blind["voynich"] if r["target"] == "y"]
la = find(code, False, "Latin A", "s", "d", "T412a")
share("F443 T412a plant found", 0.57, la["wins"]["d"], find(blind, False, "Latin A", "s", "d", "T412a")["wins"]["d"], "findings.csv F443")
for label, key, printed in (("o min", "o", 0.0), ("o max", "o", 0.0), ("qo min", "qo", 0.0), ("qo max", "qo", 0.02)):
    pick = min if "min" in label else max
    share(f"F443 {label} over four y cells", printed, pick(r["wins"].get(key, 0) for r in ys),
          pick(r["wins"].get(key, 0) for r in bs), "findings.csv F443")
for x in code["controls"]:
    if x["task"] == "T412a2" or (x["plant"] and x["text"].startswith("German")):
        if x["plant"]:
            share(f"F443 plant found {x['text']} {x['plant']}->{x['target']}", 1.0, x["wins"].get(x["plant"], 0),
                  find(blind, False, x["text"], x["target"], x["plant"], "T412a2")["wins"].get(x["plant"], 0), "findings.csv F443")
exact("F443 unplanted letters tried (false-alarm count base)", 24, summary["T412a2"], True, 25, "findings.csv F443")
exact("F443 bar", "95%", "95%", True, "", "findings.csv F443")
with open(OUT / "checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "target", "recount", "tolerance", "deciding", "pass", "blind_value", "where"])
    w.writerows(rows)
print(len(rows), "rows;", sum(r[4] == "yes" for r in rows), "deciding;", summary)
for r in rows:
    if r[5] == "FAIL":
        print("FAIL", r)
