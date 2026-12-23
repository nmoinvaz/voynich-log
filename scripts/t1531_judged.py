"""T1531: recount of T730 under the reviewed code's conventions, and the comparison table.

Usage: t1531_judged.py IVTFF_DIR REPO OUTDIR
"""
import csv
import json
import math
import random
import re
import sys
from pathlib import Path

import importlib.util

spec = importlib.util.spec_from_file_location("blind", Path(__file__).with_name("t1531_recount.py"))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)

SEED = 730
PAIRS = set(B.SEVEN)


def parse(path):
    lang, out = set(), []
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang.add(h[1])
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".|.")
        start, end = "<%>" in t or m[2] == "@", "<$>" in t
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        words, split, gap = [], None, False
        for x in t.split("."):
            if x == "|":
                gap = True
            elif re.fullmatch(r"[a-z]+", x):
                if gap and words and split is None:
                    split = len(words)
                words.append(x)
                gap = False
        if words and m[1] in lang:
            out.append({"page": m[1], "start": start, "end": end, "words": words,
                        "split": split, "number": len(out)})
    return out


def offsets(words):
    out, at = [], 0
    for w in words:
        out.append(at)
        at += B.glyphs(w) + 1
    return out, at - 1


def cover(off, at):
    return max(i for i, o in enumerate(off) if i == 0 or o <= at)


def units(lines):
    out = []
    for a, b in B.adjacent(lines):
        if a["split"] is not None or b["split"] is None:
            continue
        low = b["split"]
        i = cover(offsets(a["words"])[0], offsets(b["words"])[0][low])
        out.append({"page": b["page"], "stratum": b["page"], "low": B.cls(b["words"][low]),
                    "above": B.cls(a["words"][i]), "open": B.cls(a["words"][0]),
                    "first": i == 0, "second": low == 1})
    return out


def reference(lines, pages):
    out = []
    for a, b in B.adjacent(lines):
        if b["page"] not in pages or a["split"] is not None or b["split"] is not None:
            continue
        up = offsets(a["words"])[0]
        low, length = offsets(b["words"])
        for j, w in enumerate(b["words"]):
            if j:
                out.append({"page": b["page"],
                            "stratum": (b["page"], min(4, 5 * low[j] // max(length, 1)), b["number"] % 2),
                            "low": B.cls(w), "ref": B.cls(a["words"][cover(up, low[j])])})
    return out


def over_strata(rows):
    return [dict(r, page=str(r["stratum"])) for r in rows]


def run(folder):
    result = {}
    for name in ("ZL3b", "IT2a"):
        lines = parse(f"{folder}/{name}-n.txt")
        rows = units(lines)
        pages = {r["page"] for r in rows}
        ref = reference(lines, pages)
        res = {"units": len(rows), "pages": len(pages), "first": sum(r["first"] for r in rows),
               "second": sum(r["second"] for r in rows), "ref_pages": len({r["page"] for r in ref}),
               "gate": {k: B.gate(rows, k, SEED) for k in ("above", "open")},
               "score": {k: B.score(rows, k, SEED) for k in ("above", "open")}}
        for g in res["gate"].values():
            # the reviewed code counts a detection only when the plant completes
            if g["completed"] == 0:
                g["detected"] = 0
            g["testable"] = g["detected"] >= 16
        res["score"]["ref"] = B.score(over_strata(ref), "ref", SEED)
        res["ref_by_page"] = B.score(ref, "ref", SEED)
        result[name] = res
    return result


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def compare(res, repo):
    src = "results/t730/t730.md"
    text = (repo / src).read_text().splitlines()
    checks = []

    def add(name, logged, mine, tol, deciding, ok, where):
        checks.append([name, logged, mine, tol, "yes" if deciding else "no", "pass" if ok else "FAIL", where])

    def exact(name, logged, mine, where, deciding=True):
        add(name, logged, mine, "exact", deciding, str(logged) == str(mine), where)

    def near(name, logged, mine, tol, fmt, where, deciding=True):
        add(name, logged, format(mine, fmt), f"{tol:.5f}", deciding, abs(float(logged) - mine) <= tol + 1e-12, where)

    def trials(name, logged, mine, where):
        a, b = int(logged), mine
        ta, tb = a / 20, b / 20
        if a in (0, 20) or b in (0, 20):
            ta = tb = (a + b + 1) / 42
        tol = 4 * 20 * math.sqrt(ta * (1 - ta) / 20 + tb * (1 - tb) / 20) + .5
        add(name, a, b, f"{tol:.3f}", True, abs(a - b) <= tol, where)

    def pval(name, logged, mine, where, deciding=True):
        p, q, n = float(logged), mine, 10000
        floor = 1 / (n + 1)
        a, b = p, q
        if any(x >= 1 or x <= floor + 5e-5 for x in (p, q)):
            a = b = (round(p * (n + 1)) - 1 + round(q * (n + 1)) - 1 + 1) / (2 * n + 2)
        tol = 4 * math.sqrt(a * (1 - a) / n + b * (1 - b) / n) + 5e-5
        near(name, logged, mine, tol, ".4f", where, deciding)

    def interval(name, lo, hi, s, where, deciding=True):
        near(name + " low", lo, s["lo"], 4 * math.sqrt(2) * s["lo_se"] + .005, ".3f", where, deciding)
        near(name + " high", hi, s["hi"], 4 * math.sqrt(2) * s["hi_se"] + .005, ".3f", where, deciding)

    def partner(label):
        return "above" if label.startswith("(i) ") else "open" if label.startswith("(ii) ") else "ref"

    reading, section, header = "ZL3b", "", []
    for no, line in enumerate(text, 1):
        where = f"{src}:{no}"
        if line.startswith("ZL3b verdict"):
            exact("head verdict", re.search(r"\*\*(.+?)\*\*", line)[1], call(res["ZL3b"]), where)
            found = re.findall(r"(\d+) against ([\d.]+) \(O/E ([\d.]+), interval ([\d.]+) to ([\d.]+), p ([\d.]+)\)", line)
            for key, (o, e, oe, lo, hi, p) in zip(("above", "open"), found):
                s = res["ZL3b"]["score"][key]
                exact(f"head {key} O", o, s["O"], where)
                exact(f"head {key} E", e, f"{s['E']:.1f}", where)
                exact(f"head {key} O/E", oe, f"{s['OE']:.2f}", where)
                interval(f"head {key} interval", lo, hi, s, where)
                pval(f"head {key} p", p, s["p"], where)
        elif line.startswith("## ") or line.startswith("### "):
            section = line
            m = re.match(r"## (\w+): observed \(verdict \*\*(.+?)\*\*", line)
            if m:
                reading = m[1]
                exact(f"{reading} verdict", m[2], call(res[reading]), where)
        elif re.match(r"\d+ units on", line):
            n = re.findall(r"(\d+) units on (\d+) pages.*in (\d+) of them.*in (\d+)\.", line)[0]
            r = res[reading]
            for label, logged, key in zip(("units", "pages", "above is opener", "restart is second word"), n,
                                          ("units", "pages", "first", "second")):
                exact(f"{reading} {label}", logged, r[key], where)
        elif line.startswith("|") and not line.startswith("|---"):
            c = cells(line)
            if c[0] in ("Reading", "Partner", "Class"):
                header = c
                continue
            if header[0] == "Reading":
                name, key = c[0], partner(c[1])
                g, r, tag = res[name]["gate"][key], res[name], f"gate {name} {key}"
                exact(f"{tag} units", c[2], r["units"], where)
                exact(f"{tag} pages", c[3], r["pages"], where)
                exact(f"{tag} E", c[4], f"{g['E']:.2f}", where)
                near(f"{tag} null sd", c[5], g["sd"], 4 * math.sqrt(2) * g["sd"] / math.sqrt(20000) + .005, ".3f", where)
                near(f"{tag} cut", c[6], g["cut"], 4 * math.sqrt(2) * g["cut_se"] + .5, "d", where)
                exact(f"{tag} planted total", c[7], g["target"], where)
                trials(f"{tag} completed", c[8], g["completed"], where)
                trials(f"{tag} detected", c[9], g["detected"], where)
                trials(f"{tag} false", c[10], g["false"], where)
                exact(f"{tag} outcome", c[11], "testable" if g["testable"] else "untestable", where)
            elif "per pair" in section:
                key = partner(c[0])
                for pair, logged in zip(header[1:], c[1:]):
                    o, e = res[reading]["score"][key]["each"][pair]
                    mine = f"{o}/{e:.1f} = {o / e:.2f}" if e else f"{o}/0"
                    exact(f"{reading} {key} {pair}", logged, mine, where, False)
            elif header[0] == "Class":
                names = dict(zip("qCHodystkpfX", B.CLASSES))
                for head, logged in zip(header[1:], c[1:]):
                    key = partner(head)
                    x = names[c[0]]
                    o, e = res[reading]["score"][key]["each"][f"{x}>{x}"]
                    exact(f"{reading} {key} same {c[0]}", logged, f"{o} / {e:.1f}", where, False)
            elif "Same-glyph O" in header:
                key = partner(c[0])
                each = res[reading]["score"][key]["each"]
                o = sum(each[f"{x}>{x}"][0] for x in B.CLASSES)
                e = sum(each[f"{x}>{x}"][1] for x in B.CLASSES)
                for label, logged, mine in zip(("O", "E", "O/E"), c[1:], (o, f"{e:.1f}", f"{o / e:.2f}")):
                    exact(f"{reading} {key} same total {label}", logged, mine, where, False)
            else:
                key = partner(c[0])
                s, tag = res[reading]["score"][key], f"{reading} {key}"
                exact(f"{tag} units", c[1], s["units"], where)
                exact(f"{tag} Pages column", c[2], s["pages"], where)
                exact(f"{tag} O", c[3], s["O"], where)
                exact(f"{tag} E", c[4], f"{s['E']:.1f}", where)
                exact(f"{tag} O/E", c[5], f"{s['OE']:.2f}", where)
                interval(f"{tag} interval", *c[6].split(" to "), s, where)
                pval(f"{tag} p", c[7], s["p"], where)

    z, it = res["ZL3b"], res["IT2a"]
    where = next(f"findings.csv:{n}" for n, l in enumerate(open(repo / "findings.csv"), 1) if l.startswith("F840,"))
    exact("F840 ZL units", 47, z["units"], where)
    exact("F840 ZL pages", 46, z["pages"], where)
    exact("F840 IT units", 44, it["units"], where)
    exact("F840 IT pages", 42, it["pages"], where)
    for name, r in (("ZL", z), ("IT", it)):
        for key in ("above", "open"):
            trials(f"F840 {name} {key} completed", 0, r["gate"][key]["completed"], where)
    for key, o, e in (("above", 3, "3.0"), ("open", 9, "9.0")):
        exact(f"F840 {key} O", o, z["score"][key]["O"], where)
        exact(f"F840 {key} E", e, f"{z['score'][key]['E']:.1f}", where)
        pval(f"F840 {key} p", "1.0", z["score"][key]["p"], where)
    ref = z["score"]["ref"]
    exact("F840 reference O", 224, ref["O"], where)
    exact("F840 reference E", "213.2", f"{ref['E']:.1f}", where)
    exact("F840 reference O/E", "1.05", f"{ref['OE']:.2f}", where)
    interval("F840 reference interval", ".96", "1.14", ref, where)
    near("F840 reference p", ".16", ref["p"],
         4 * math.sqrt(2 * ref["p"] * (1 - ref["p"]) / 10000) + .005, ".4f", where)
    exact("F840 call", "untestable", call(z), where)
    return checks


def call(r):
    if r["score"]["above"]["p"] < .05:
        return "word-above glance"
    if r["score"]["open"]["p"] < .05:
        return "opener recall"
    return "run-start glance" if r["gate"]["above"]["testable"] else "untestable"


def main(folder, repo, out):
    res = run(folder)
    out = Path(out)
    with open(out / "judged.json", "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    checks = compare(res, Path(repo))
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T730", "recount", "tolerance", "deciding", "pass", "source"])
        w.writerows(checks)
    fails = [c for c in checks if c[5] == "FAIL"]
    print(len(checks), "rows,", sum(c[4] == "yes" for c in checks), "deciding,", len(fails), "failing")
    for c in fails:
        print(c)
    for n, r in res.items():
        b = r["ref_by_page"]
        print(n, "reference pages", r["ref_pages"], "page bootstrap", round(b["lo"], 3), round(b["hi"], 3))


if __name__ == "__main__":
    main(*sys.argv[1:])
