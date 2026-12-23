#!/usr/bin/env python3
"""T1672: compare T1663's report with the recount. Usage: t1672_checks.py <dl> <countsdir> <outdir>"""
import csv
import json
import math
import random
import re
import subprocess
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1672 as own  # noqa: E402

REF = "origin/runs/i1266-t1663"
REPORT = "results/t1663/README.md"
LABELS = {"all": "all", "ch": "ch/sh", "o": "o/qo", "t": "t/k", "A": "Currier A", "B": "Currier B"}
JSON_KEYS = {"all": "all", "ch": "pair ch", "o": "pair o", "t": "pair t", "A": "language A",
             "B": "language B"}
rows = []


def theirs(name):
    out = subprocess.run(["git", "-C", str(own.ROOT), "show", f"{REF}:results/t1663/{name}"],
                         capture_output=True, check=True)
    return json.loads(out.stdout)


def add(name, target, recount, tol, ok, line, deciding):
    rows.append([name, target, recount, tol, "yes" if ok else "no", "yes" if deciding else "no",
                 f"{REPORT}:{line}"])


def exact(name, target, value, line, deciding=False, digits=None):
    shown = str(value) if digits is None else f"{value:.{digits}f}"
    if digits is not None:
        target = f"{float(target):.{digits}f}"
    add(name, target, shown, "exact", str(target) == shown, line, deciding)


def near(name, target, value, se, line, deciding=False, digits=3):
    tol = 4 * math.sqrt(2) * se + .5 * 10**-digits
    add(name, f"{target:.{digits}f}", f"{value:.{digits + 1}f}", f"{tol:.5f}",
        abs(target - value) <= tol, line, deciding)


def share_tol(th, tn, oh, on):
    if th in (0, tn) or oh in (0, on):
        p = (th + oh + 1) / (tn + on + 2)
        pt = po = p
    else:
        pt, po = th / tn, oh / on
    return 4 * math.sqrt(pt * (1 - pt) / tn + po * (1 - po) / on)


def count(name, th, tn, oh, on, line, deciding=False):
    tol = share_tol(th, tn, oh, on) * tn + .5
    add(name, f"{th} of {tn}", f"{oh} of {on}", f"{tol:.3f} copies", abs(th - oh) <= tol, line,
        deciding)


def pvalue(name, printed, th, oh, line, deciding=False, n=10000):
    digits = len(printed.split(".")[1])
    op = (1 + oh) / (n + 1)
    tol = share_tol(th, n, oh, n) + .5 * 10**-digits
    add(name, printed, f"{op:.5f}", f"{tol:.5f}", abs(float(printed) - op) <= tol, line, deciding)


def vowel_reading(dl, keep_marks, skip_odd_pages):
    """The vowel deviations with either of the reviewed code's two reading choices."""
    table = json.loads((own.ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
    pages, loci = {}, []
    for raw in own.read_checked(dl / "ivtff/GC2a-n.txt", "GC2a").splitlines():
        if m := own.LOCUS.match(raw):
            page, _, kind, body = m.groups()
            if not kind.startswith("P"):
                continue
            if skip_odd_pages and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            body = re.sub(r"<!.*?>", "", body).replace("<->", ".").replace("<~>", ".")
            body = re.sub(r"<[^>]*>|[{}\s]", "", body)
            body = re.sub(r"\[([^\]:]*)(?::[^\]]*)*\]", r"\1", body)
            words = []
            for word in filter(None, re.split(r"[.,]", body)):
                out = "".join(table.get(u, "?") for u in re.findall(r"@\d+;|.", word))
                if keep_marks or not ({"?", "!"} & set(word) or "?" in out):
                    words.append(out)
            loci.append((page, None, words))
        elif m := own.PAGE.match(raw):
            pages[m.group(1)] = dict(re.findall(r"\$(\w)=([^\s>]+)", m.group(2)))
    return own.vowels(pages, loci)


def rho(cells, vow):
    ch = [(c["z"], vow[c["page"]]) for c in cells if c["pair"] == "ch" and c["page"] in vow]
    return (len(ch), own.spearman([z for z, _ in ch], [v[0] for _, v in ch]),
            own.spearman([abs(z) for z, _ in ch], [v[1] for _, v in ch]))


def main():
    dl, counts, out_dir = (Path(a).expanduser() for a in sys.argv[1:4])
    mine = {f: json.loads((counts / f"counts_{f}.json").read_text()) for f in ("IT2a", "GC2a")}
    score = {f: theirs(f"score_{f}.json") for f in mine}
    it, gc = mine["IT2a"], mine["GC2a"]
    g = it["groups"]

    # the reviewed code takes the lower of the two middle draws as a median
    table = json.loads((own.ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
    gc_loci = own.parse(own.read_checked(dl / "ivtff/GC2a-n.txt", "GC2a"), table)[1]
    twins = own.twin_lists(own.body_lines(gc_loci))
    pages, loci = own.parse(own.read_checked(dl / "ivtff/IT2a-n.txt", "IT2a"))
    tokens = own.mid_tokens(own.body_lines(loci), twins)
    design = own.Design(pages, tokens)
    null = sorted(own.null_run(design, 10000, 1663)["all"])
    rng = random.Random(16631)
    copies = sorted(design.stats(design.planted(rng))["all"] for _ in range(1000))
    assert null[-1] == g["all"]["max"] and copies[0] == it["forecast"]["low"]
    null_median, fore_median = null[4999], copies[499]

    sn, sf, sc = it["se_null"], it["se_forecast"], it["se_control"]
    exact("headline mean z2", "3.54", g["all"]["mean_z2"], 5, True, 2)
    count("forecast above q99", 1000, 1000, it["forecast"]["above"], 1000, 16, True)
    count("control above q99", 20, 20, it["control"]["above"], 20, 17, True)
    pvalue("p of mean z2", ".0001", 0, g["all"]["hits"], 18, True)
    exact("permutations at or above observed", "0", g["all"]["hits"], 18, False)
    exact("cells", "311", g["all"]["cells"], 22, True)
    exact("pages", "148", it["pages"], 22, True)
    exact("mean z2", "3.544", g["all"]["mean_z2"], 22, True, 3)
    near("null median", .998, null_median, sn["all"]["median"], 23, True)
    near("null q99", 1.192, g["all"]["q99"], sn["all"]["q99"], 23, True)
    near("null largest", 1.312, g["all"]["max"], sn["all"]["max"], 23, True)
    near("forecast lowest", 1.805, it["forecast"]["low"], sf["low"], 24, True)
    near("forecast median", 2.257, fore_median, sf["median"], 24, True)
    near("forecast highest", 2.827, it["forecast"]["high"], sf["high"], 24, True)
    near("control lowest", 2.001, it["control"]["low"], sc["low"], 25, True)
    near("control highest", 2.464, it["control"]["high"], sc["high"], 25, True)
    top = max(it["forecast"]["high"], it["control"]["high"])
    add("manuscript above every planted copy", "true", str(g["all"]["mean_z2"] > top).lower(),
        "exact", g["all"]["mean_z2"] > top, 27, False)

    groups = [("all", 36, "311", "3.54", 1.19, "3.57"), ("ch", 37, "132", "2.42", 1.31, "2.56"),
              ("o", 38, "89", "5.48", 1.38, "5.25"), ("t", 39, "90", "3.28", 1.39, "3.34"),
              ("A", 40, "88", "1.84", 1.37, "1.77"), ("B", 41, "223", "4.22", 1.23, "4.33")]
    for key, line, cells, mean, q99, gc_mean in groups:
        label = LABELS[key]
        exact(f"{label} IT2a cells", cells, g[key]["cells"], line)
        exact(f"{label} IT2a mean z2", mean, g[key]["mean_z2"], line, False, 2)
        near(f"{label} IT2a null q99", q99, g[key]["q99"], sn[key]["q99"], line, False, 2)
        exact(f"{label} GC2a mean z2", gc_mean, gc["groups"][key]["mean_z2"], line, False, 2)
        for f in mine:
            pvalue(f"{label} {f} p", ".0001", score[f]["groups"][JSON_KEYS[key]]["hits"],
                   mine[f]["groups"][key]["hits"], 32)
    exact("GC2a cells", "321", gc["groups"]["all"]["cells"], 43)
    count("GC2a forecast above q99", 1000, 1000, gc["forecast"]["above"], 1000, 43)
    count("GC2a control above q99", 20, 20, gc["control"]["above"], 20, 43)

    held = [("all", 51, "233", "2.85", ".0001", "2.94", ".0001"),
            ("ch", 52, "116", "2.02", ".0001", "2.17", ".0001"),
            ("o", 53, "59", "4.33", ".0001", "4.47", ".0001"),
            ("t", 54, "58", "3.00", ".0001", "2.78", ".0001"),
            ("A", 55, "73", "1.56", ".001", "1.67", ".0004"),
            ("B", 56, "160", "3.44", ".0001", "3.48", ".0001")]
    for key, line, cells, mean, p, gc_mean, gc_p in held:
        label = f"section and hand, {LABELS[key]}"
        exact(f"{label} IT2a cells", cells, it["held"][key]["cells"], line)
        exact(f"{label} IT2a mean z2", mean, it["held"][key]["mean_z2"], line, key == "all", 2)
        exact(f"{label} GC2a mean z2", gc_mean, gc["held"][key]["mean_z2"], line, False, 2)
        for f, printed in (("IT2a", p), ("GC2a", gc_p)):
            their_hits = score[f]["section_hand_not_deciding"][JSON_KEYS[key]]["hits"]
            pvalue(f"{label} {f} p", printed, their_hits, mine[f]["held"][key]["hits"], line)

    theirs_vow = vowel_reading(dl, True, True)
    exact("T1632 vowel pages (plan and script)", "182", len(theirs_vow), 65)
    for f, line, n, dev, tv in (("IT2a", 69, "126", "0.12", "-0.22"),
                                ("GC2a", 70, "129", "0.08", "-0.24")):
        pages_n, z_dev, z_tv = rho(mine[f]["cells"], theirs_vow)
        exact(f"Spearman pages, {f}", n, pages_n, line)
        exact(f"Spearman z against e share, {f}", dev, z_dev, line, False, 2)
        exact(f"Spearman abs z against distance, {f}", tv, z_tv, line, False, 2)

    places = {}
    for t in tokens:
        places.setdefault(t[1], set()).add(t[5])
    every = set().union(*places.values())
    shared = {f"{a}&{b}": len(places[a] & places[b]) for a, b in combinations(own.PAIRS, 2)}
    exact("IT2a mid-line twin tokens", "9642", len(every), 83)
    exact("IT2a tokens in two pairs", "4450", sum(shared.values()), 83)
    add("tokens shared between per-pair values", "0", str(sum(shared.values())), "exact",
        sum(shared.values()) == 0, 84, False)
    above = all(g[k]["mean_z2"] > g[k]["max"] for k in own.PAIRS)
    add("each pair above its largest permutation", "true", str(above).lower(), "exact", above, 85,
        False)

    for f in mine:
        a = {(c["page"], c["pair"]): c["z"] for c in score[f]["cells"]}
        b = {(c["page"], c["pair"]): c["z"] for c in mine[f]["cells"]}
        add(f"{f} cell keys (score JSON)", str(len(a)), str(len(b)), "exact", a.keys() == b.keys(),
            22, f == "IT2a")
        worst = max(abs(a[k] - b[k]) for k in a)
        add(f"{f} largest cell z difference (score JSON)", "0", f"{worst:.1e}", "1e-12",
            worst <= 1e-12, 22, f == "IT2a")
        cj = theirs(f"cells_{f}.json")
        c = {(x["page"], x["pair"]): (x["tokens"], x["V"]) for x in cj["cells"]}
        d = {(x["page"], x["pair"]): (x["n"], x["V"]) for x in mine[f]["cells"]}
        add(f"{f} cell token counts and V (cells JSON)", str(len(c)), str(len(d)), "exact", c == d,
            22, f == "IT2a")

    gates = it["forecast"]["above"] >= 970 and it["control"]["above"] >= 18
    add("both IT2a gates pass", "true", str(gates).lower(), "exact", gates, 16, True)
    p = g["all"]["p"]
    call = "control-failed" if not gates else "supported" if p < .01 else (
        "refuted" if p > .05 else "mixed")
    add("call", "supported", call, "exact", call == "supported", 18, True)

    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "checks.csv", "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["name", "T1663", "recount", "tolerance", "pass", "deciding", "where"])
        w.writerows(rows)

    variants = {(k, s): vowel_reading(dl, k, s) for k in (False, True) for s in (False, True)}
    effect = {key: (len(v), rho(it["cells"], v), rho(gc["cells"], v)) for key, v in variants.items()}

    def shown(key):
        n, a, b = effect[key]
        return f"{n} pages; IT2a {a[1]:+.3f} {a[2]:+.3f}; GC2a {b[1]:+.3f} {b[2]:+.3f}"

    unstated = [
        ["step", "recount blind choice", "T1663 code", "effect", "decides"],
        ["median of an even number of draws", "mean of the two middle draws",
         "lower middle draw",
         f"null {g['all']['median']:.5f} to {null_median:.5f}; forecast "
         f"{it['forecast']['median']:.5f} to {fore_median:.5f}", "no change in any check"],
        ["vowel count: words with ? or !", "dropped", "kept",
         f"blind {shown((False, False))}; words kept {shown((True, False))}", "not deciding"],
        ["vowel count: page fRos", "read", "skipped by the t442 page pattern",
         f"fRos skipped {shown((False, True))}; with words kept {shown((True, True))}",
         "not deciding"],
        ["how the plant draws", "exact Fisher probabilities", "Bernoulli per token, redrawn",
         "same distribution; draws differ within tolerance", "no"],
        ["order in which draws are used", "file order of strata; k sampled",
         "same strata order; complement sampled above half; a sign for every page",
         "draws differ within tolerance", "no"],
        ["locus with no locator", "rejected", "accepted by the loader",
         "cells and z identical, so none", "no"],
    ]
    with open(out_dir / "unstated.csv", "w", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerows(unstated)

    failed = [r for r in rows if r[4] == "no"]
    print("checks", len(rows), "failed", len(failed), "deciding", sum(r[5] == "yes" for r in rows),
          "deciding failed", sum(r[5] == "yes" for r in failed))
    print("shared", shared)
    for r in failed:
        print(r)


if __name__ == "__main__":
    main()
