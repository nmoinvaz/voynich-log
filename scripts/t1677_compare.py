"""Check T1669's logged values against the recount.

Usage: t1677_compare.py RECOUNT_JSON DL_IVTFF TABLE_JSON OUTDIR [--mutate]

Reads T1669's committed README and JSON files with git show. Writes checks.csv and unstated.csv.
--mutate shifts four recounted values first; the check must then fail.
"""
import csv
import json
import math
import os
import subprocess
import sys
from collections import Counter

import t1677_recount as r

HEAD, T1607 = "f9bf48c7", "14af6c4c"
README = "results/t1669/README.md"
ROWS = []
REL = 1e-12


def show(rev, path):
    return subprocess.run(["git", "show", f"{rev}:{path}"], check=True, capture_output=True).stdout.decode("utf-8")


def line_numbers(text):
    """Key path -> line number in a JSON file written with indent=1 and sorted keys."""
    data = json.loads(text)
    if json.dumps(data, indent=1, sort_keys=True) + "\n" != text.replace("\r\n", "\n"):
        raise SystemExit("unexpected JSON layout")
    out = {}

    def walk(node, path, line):
        out[path] = line
        if not isinstance(node, (dict, list)) or not node:
            return line
        items = sorted(node.items()) if isinstance(node, dict) else enumerate(node)
        for key, child in items:
            line = walk(child, (*path, key), line + 1)
        return line + 1

    walk(data, (), 1)
    return data, out


def add(where, trans, quantity, logged, mine, tol, kind, deciding, ok):
    status = "report" if kind == "report" else "match" if ok else "FAIL"
    ROWS.append([where, trans, quantity, logged, mine, tol, kind, "yes" if deciding else "no", status])


def exact(where, trans, quantity, logged, mine, deciding, half=None):
    """Printed values carry half their last digit; JSON floats carry the rounding of a sum."""
    if isinstance(logged, float) and half is None:
        tol = REL * max(1.0, abs(logged))
    else:
        tol = half or 0
    ok = abs(mine - logged) <= tol + 1e-12 if isinstance(logged, (int, float)) else logged == mine
    add(where, trans, quantity, logged, mine, tol, "exact", deciding, ok)


def draw(where, trans, quantity, logged, mine, se_t, se_o, half, deciding):
    tol = 4 * math.hypot(se_t, se_o) + half
    add(where, trans, quantity, logged, mine, tol, "draw", deciding, abs(mine - logged) <= tol + 1e-12)


def report(where, trans, quantity, logged, mine):
    add(where, trans, quantity, logged, mine, "", "report", False, True)


def share_se(hits_t, n_t, hits_o, n_o):
    """Binomial SEs; pooled where either share sits at 0 or 1, which for p is the floor or 1."""
    if hits_t in (0, n_t) or hits_o in (0, n_o):
        p = (hits_t + hits_o + 1) / (n_t + n_o + 2)
        return math.sqrt(p * (1 - p) / n_t), math.sqrt(p * (1 - p) / n_o)
    a, b = hits_t / n_t, hits_o / n_o
    return math.sqrt(a * (1 - a) / n_t), math.sqrt(b * (1 - b) / n_o)


def p_check(where, trans, quantity, logged_p, logged_hits, mine_p, mine_hits, half, deciding):
    se_t, se_o = share_se(logged_hits, r.PERMS, mine_hits, r.PERMS)
    draw(where, trans, quantity, logged_p, mine_p, se_t, se_o, half, deciding)


def mean_se(summary, n):
    return summary["sd"] / math.sqrt(n)


def pct_se(summary, q, n):
    h = {10000: 0.005, 1000: 0.02, 200: 0.04}[n]
    low, high = (summary["q"][str(round(x, 3))] for x in (q - h, q + h))
    return math.sqrt(q * (1 - q) / n) * (high - low) / (2 * h)


class Readme:
    def __init__(self):
        self.lines = show(HEAD, README).split("\n")

    def at(self, number, needle):
        if needle not in self.lines[number - 1]:
            raise SystemExit(f"README line {number} lacks {needle!r}")
        return f"{README}:{number}"


def half_of(text):
    return 0.5 * 10 ** -len(text.split(".")[1]) if "." in text else 0.5


def printed(md, line, needle, text, trans, quantity, mine, deciding, se=None):
    """One README number: exact to its last digit, or within the draw tolerance when se is given."""
    where = md.at(line, needle)
    if se is None:
        exact(where, trans, quantity, float(text), mine, deciding, half_of(text))
    else:
        draw(where, trans, quantity, float(text), mine, se, se, half_of(text), deciding)


def check_readme(res):
    md = Readme()
    z, i = res["ZL3b"], res["IT2a"]
    g = z["both"]["groups"]["all"]
    null, null0 = z["both"]["null"]["all"], z["both"]["null0"]["all"]
    alone = z["both"]["alone"]
    cal = z["calibration"]
    n = r.PERMS

    for line, needle, key, need, deciding in ((18, "1000 of 1000", "forecast", 970, True),
                                              (19, "20 of 20", "control", 18, True)):
        copies, above = z[key]["copies"], z[key]["above"]
        se_t, se_o = share_se(copies, copies, above, copies)
        draw(md.at(line, needle), "ZL3b", f"{key} share above null q99", 1.0, above / copies, se_t, se_o, 0,
             deciding)
        exact(md.at(line, needle), "ZL3b", f"{key} gate passed", True, above >= need, deciding)

    printed(md, 20, "2.892", "2.892", "ZL3b", "x0", g["x0"], True)
    p_check(md.at(21, ".0001"), "ZL3b", "p", 0.0001, 0, null["p"], null["hits"], 0.00005, True)
    p_check(md.at(21, "0 of 10,000"), "ZL3b", "hits of 10,000 as a share", 0.0, 0, null["hits"] / n,
            null["hits"], 0, True)
    printed(md, 22, ".675", ".675", "ZL3b", "x / x0", g["ratio"], True)
    printed(md, 22, "1.951", "1.951", "ZL3b", "x", g["x"], True)

    exact(md.at(24, "187"), "ZL3b", "cells", 187, z["both"]["cells"], True)
    exact(md.at(24, "83 pages"), "ZL3b", "pages", 83, z["both"]["pages"], True)
    printed(md, 26, "2.951", "2.951", "ZL3b", "mean z2 with keys", g["x"] + 1, True)
    printed(md, 26, "3.892", "3.892", "ZL3b", "mean z2 without keys", g["x0"] + 1, True)
    for line, text, text0, name, q in ((27, "0.996", "0.996", "median", 0.5), (28, "1.263", "1.259", "q99", 0.99)):
        for label, value, t in (("with keys", null, text), ("without keys", null0, text0)):
            printed(md, line, t, t, "ZL3b", f"null {name} {label}", value["q"][str(q)], False, pct_se(value, q, n))
    report(md.at(29, "1.452"), "ZL3b", "null largest with keys", 1.452, null["max"])
    report(md.at(29, "1.517"), "ZL3b", "null largest without keys", 1.517, null0["max"])

    printed(md, 34, ".74", ".74", "ZL3b", "V with keys / without", g["V_ratio"], True)
    for column, name, data, deciding in ((0, "ZL3b", cal, True), (1, "IT2a", i["calibration"], False)):
        s = data["ratio"]
        t = (".77", ".81")[column]
        printed(md, 38, t, t, name, "calibration median x / x0", s["q"]["0.5"], deciding, pct_se(s, 0.5, r.CALIB))
        for t, q in zip(((".68", ".89"), (".69", ".90"))[column], (0.05, 0.95)):
            printed(md, 39, t, t, name, f"calibration q{int(q * 100):02d}", s["q"][str(q)], False,
                    pct_se(s, q, r.CALIB))
    printed(md, 40, ".67", ".67", "ZL3b", "manuscript x / x0", g["ratio"], True)
    printed(md, 40, ".73", ".73", "IT2a", "manuscript x / x0", i["both"]["groups"]["all"]["ratio"], True)
    exact(md.at(42, "under the calibration's 5th percentile"), "ZL3b", "x / x0 under calibration q05", True,
          g["ratio"] < cal["ratio"]["q"]["0.05"], False)
    se = mean_se(cal["x0"], r.CALIB) / g["x0"]
    draw(md.at(43, "about half"), "ZL3b", "calibration mean x0 / manuscript x0 (about half)", 0.5,
         cal["x0"]["mean"] / g["x0"], se, se, 0.05, False)

    every = alone["all"]
    printed(md, 47, ".41", ".41", "ZL3b", "neighbors alone, mean excess", every["mean"], True,
            mean_se(every, n))
    report(md.at(47, ".91"), "ZL3b", "neighbors alone, largest of 10,000", 0.91, every["max"])
    printed(md, 47, "2.89", "2.89", "ZL3b", "x0", g["x0"], True)
    se = 100 * mean_se(every, n) / g["x0"]
    draw(md.at(48, "14%"), "ZL3b", "neighbors alone as percent of x0", 14, 100 * every["mean"] / g["x0"], se, se,
         0.5, False)
    o = alone["o/qo"]
    printed(md, 49, ".91", ".91", "ZL3b", "neighbors alone o/qo", o["mean"], False, mean_se(o, n))
    printed(md, 49, "4.58", "4.58", "ZL3b", "x0 o/qo", z["both"]["groups"]["o/qo"]["x0"], False)
    exact(md.at(49, "largest for o/qo"), "ZL3b", "group where neighbors alone is largest", "o/qo",
          max((k for k in alone if k != "all"), key=lambda k: alone[k]["mean"]), False)

    for line, label, key, cells, x0, x, ratio, p in (
            (55, "| all |", "all", 187, "2.89", "1.95", ".67", ".0001"),
            (56, "| ch / sh |", "ch/sh", 68, "1.85", "1.23", ".67", ".0001"),
            (57, "| o / qo |", "o/qo", 58, "4.58", "2.73", ".60", ".0001"),
            (58, "| t / k |", "t/k", 61, "2.45", "2.02", ".82", ".0001"),
            (59, "| Currier A |", "Currier A", 14, "0.43", "0.33", ".77", ".17"),
            (60, "| Currier B |", "Currier B", 173, "3.09", "2.08", ".67", ".0001")):
        main = key == "Currier A"
        v, m = z["both"]["groups"][key], z["both"]["null"][key]
        exact(md.at(line, label), "ZL3b", f"{key} cells", cells, v["cells"], main)
        for name, t in (("x0", x0), ("x", x), ("ratio", ratio)):
            printed(md, line, t, t, "ZL3b", f"{key} {name}", v[name], main)
        p_check(md.at(line, p), "ZL3b", f"{key} p with keys", float(p),
                max(0, round(float(p) * (n + 1)) - 1), m["p"], m["hits"], half_of(p), main)
    for line, needle, t, label, m in ((63, "p .13", ".13", "Currier A p without keys", z["both"]["null0"]),
                                      (64, ".0003", ".0003", "Currier A p, previous key only", z["prev"]["null"]),
                                      (64, ".005", ".005", "Currier A p, next key only", z["next"]["null"])):
        m = m["Currier A"]
        p_check(md.at(line, needle), "ZL3b", label, float(t), max(0, round(float(t) * (n + 1)) - 1), m["p"],
                m["hits"], half_of(t), line == 63)

    for line, key, cells, x0, x, ratio in ((72, "both", 187, "2.89", "1.95", ".67"),
                                           (73, "prev", 265, "2.89", "2.33", ".81"),
                                           (74, "next", 268, "2.83", "2.24", ".79")):
        v, m = z[key]["groups"]["all"], z[key]["null"]["all"]
        exact(md.at(line, str(cells)), "ZL3b", f"{key} key cells", cells, z[key]["cells"], False)
        for name, t in (("x0", x0), ("x", x), ("ratio", ratio)):
            printed(md, line, t, t, "ZL3b", f"{key} key {name}", v[name], False)
        p_check(md.at(line, ".0001"), "ZL3b", f"{key} key p", 0.0001, 0, m["p"], m["hits"], 0.00005, False)

    for key, need, needle in (("forecast", 970, "1000 of 1000"), ("control", 18, "20 of 20")):
        copies, above = i[key]["copies"], i[key]["above"]
        se_t, se_o = share_se(copies, copies, above, copies)
        draw(md.at(78, needle), "IT2a", f"{key} share above null q99", 1.0, above / copies, se_t, se_o, 0, False)
        exact(md.at(78, needle), "IT2a", f"{key} gate passed", True, above >= need, False)
    ig, inull = i["both"]["groups"]["all"], i["both"]["null"]["all"]
    printed(md, 78, "1.935", "1.935", "IT2a", "x", ig["x"], False)
    printed(md, 78, "2.636", "2.636", "IT2a", "x0", ig["x0"], False)
    printed(md, 78, ".73", ".73", "IT2a", "x / x0", ig["ratio"], True)
    p_check(md.at(78, ".0001"), "IT2a", "p", 0.0001, 0, inull["p"], inull["hits"], 0.00005, False)
    exact(md.at(79, "cells"), "IT2a", "cells", 191, i["both"]["cells"], False)
    printed(md, 79, ".32", ".32", "IT2a", "neighbors alone, mean excess", i["both"]["alone"]["all"]["mean"],
            False, mean_se(i["both"]["alone"]["all"], n))
    exact(md.at(79, "supported"), "IT2a", "reading under the deciding rule", "supported", i["call"], False)

    exact(md.at(88, "y, r, n, l, s | o, ch, q, sh, d"), "ZL3b", "classes", "y r n l s | o ch q sh d",
          " | ".join(" ".join(z["classes"][s]) for s in ("prev", "next")), True)
    exact(md.at(89, "y, r, n, l, s | o, ch, q, y, d"), "IT2a", "classes", "y r n l s | o ch q y d",
          " | ".join(" ".join(i["classes"][s]) for s in ("prev", "next")), False)
    for side in ("prev", "next"):
        exact(md.at(91, "ranking by neighbor tokens"), "ZL3b", f"{side} classes by neighbor tokens, as a set",
              sorted(z["classes"][side]), sorted(z["classes_by_neighbor_tokens"][side]), False)
    swapped = sorted("sh" if c == "y" else c for c in i["classes"]["next"])
    exact(md.at(92, "swap `y` for `sh`"), "IT2a", "next classes by neighbor tokens, as a set", swapped,
          sorted(i["classes_by_neighbor_tokens"]["next"]), False)
    exact(md.at(92, "swap `y` for `sh`"), "IT2a", "prev classes by neighbor tokens, as a set",
          sorted(i["classes"]["prev"]), sorted(i["classes_by_neighbor_tokens"]["prev"]), False)

    exact(md.at(105, "4,444"), "ZL3b", "words in two pairs", 4444, z["info"]["two_pair_words"], True)
    exact(md.at(105, "9,759"), "ZL3b", "mid-line twin words", 9759, z["info"]["words"], True)
    exact(md.at(115, "314 cells"), "ZL3b", "T1663 design cells", 314, z["t1663"]["cells"], False)
    printed(md, 115, "2.566", "2.566", "ZL3b", "T1663 design x", z["t1663"]["groups"]["all"]["x"], False)
    printed(md, 115, ".76", ".76", "ZL3b", "x / T1663 design x0", z["ratio_on_t1663_x0"], False)
    printed(md, 115, ".76", ".76", "IT2a", "x / T1663 design x0", i["ratio_on_t1663_x0"], False)
    exact(md.at(117, "30 previous"), "ZL3b", "dropped previous neighbors", 30, z["info"]["dropped_prev"], True)
    exact(md.at(117, "24 next"), "ZL3b", "dropped next neighbors", 24, z["info"]["dropped_next"], True)
    exact(md.at(118, "14,203"), "ZL3b", "token entries", 14203, z["info"]["entries"], True)
    exact(md.at(3, "supported"), "ZL3b", "verdict", "supported", z["call"], True)
    md.at(128, "T1663's observed values exactly")
    path = "results/t1663/score_IT2a.json"
    data, lines = line_numbers(show(HEAD, path))
    for key, mine in (("all", "all"), ("language A", "Currier A"), ("language B", "Currier B"),
                      ("pair ch", "ch/sh"), ("pair o", "o/qo"), ("pair t", "t/k")):
        at = ("groups", key, "observed")
        exact(f"{path}:{lines[at]}", "IT2a", f"T1663 design mean z2, {key}", data["groups"][key]["observed"],
              i["t1663"]["groups"][mine]["x"] + 1, False)


GROUP = {"all": "all", "language A": "Currier A", "language B": "Currier B", "pair ch": "ch/sh",
         "pair o": "o/qo", "pair t": "t/k"}
VARIANT = {"both": "both", "previous only": "prev", "next only": "next"}
PAIR = {"ch": "ch/sh", "o": "o/qo", "t": "t/k"}


def jfile(kind, trans):
    path = f"results/t1669/{kind}_{trans}.json"
    data, lines = line_numbers(show(HEAD, path))
    return data, lambda *at: f"{path}:{lines[at]}"


def check_json(res, trans):
    mine = res[trans]
    main = trans == "ZL3b"
    n = r.PERMS
    cells = {(c["page"], c["pair"]): c for c in mine["cells"]}

    data, at = jfile("cells", trans)
    exact(at("cells"), trans, "cells", len(data["cells"]), len(cells), main)
    for k, c in enumerate(data["cells"]):
        m = cells[c["page"], PAIR[c["pair"]]]
        label = f"cell {c['page']} {c['pair']}"
        exact(at("cells", k, "V"), trans, f"{label} V", c["V"], float(r.Fraction(m["V"])), main)
        exact(at("cells", k, "tokens"), trans, f"{label} tokens", c["tokens"], m["tokens"], main)
        exact(at("cells", k, "language"), trans, f"{label} language", c["language"], m["lang"], main)
        exact(at("V_without_keys", k), trans, f"{label} V without keys", data["V_without_keys"][k],
              float(r.Fraction(m["V0"])), main)
    exact(at("V_sum"), trans, "V sum", data["V_sum"], mine["both"]["groups"]["all"]["V"], main)
    exact(at("V_sum_without_keys"), trans, "V sum without keys", data["V_sum_without_keys"],
          mine["both"]["groups"]["all"]["V0"], main)
    for key, count in data["cells_per_group"].items():
        exact(at("cells_per_group", key), trans, f"cells in {key}", count,
              mine["both"]["groups"][GROUP[key]]["cells"], main)
    for key, value in (("mid_line_twin_tokens", mine["info"]["entries"]), ("pages", mine["both"]["pages"]),
                       ("tokens_in_cells", sum(c["tokens"] for c in mine["cells"])),
                       ("tokens_in_strata", mine["both"]["tokens"])):
        exact(at(key), trans, key, data[key], value, main)
    exact(at("overlap", "tokens"), trans, "mid-line twin words", data["overlap"]["tokens"], mine["info"]["words"],
          main)
    exact(at("overlap", "tokens_in_two_pairs"), trans, "words in two pairs",
          data["overlap"]["tokens_in_two_pairs"], mine["info"]["two_pair_words"], main)
    for side, short in (("previous", "prev"), ("next", "next")):
        c = data["neighbor_classes"][side]
        exact(at("neighbor_classes", side, "classes"), trans, f"{side} classes", c["classes"],
              [*mine["classes"][short], "other"], main)
        for key, name in (("word_types", "word types"), ("tokens_by_glyph", "neighbor tokens")):
            exact(at("neighbor_classes", side, key), trans, f"{side} {name} by glyph", c[key], mine[key][short],
                  False)

    data, at = jfile("score", trans)
    for k, c in enumerate(data["cells"]):
        m = cells[c["page"], PAIR[c["pair"]]]
        label = f"cell {c['page']} {c['pair']}"
        exact(at("cells", k, "z"), trans, f"{label} z", c["z"], m["z"], main)
        exact(at("cells", k, "z_without_keys"), trans, f"{label} z without keys", c["z_without_keys"], m["z0"],
              main)
    exact(at("verdict"), trans, "verdict", data["verdict"], mine["call"], main)
    for variant, groups in data["variants"].items():
        short = VARIANT[variant]
        for key, v in groups.items():
            g, label = GROUP[key], f"{variant}, {key}"
            here = ("variants", variant, key)
            m = mine[short]["groups"][g]
            top = main and short == "both" and g in ("all", "Currier A")
            exact(at(*here, "cells"), trans, f"{label} cells", v["cells"], m["cells"], top)
            for field, name in (("excess", "x"), ("excess_without", "x0"), ("ratio", "ratio")):
                exact(at(*here, field), trans, f"{label} {name}", v[field], m[name], top)
            for field, store in (("with_keys", "null"), ("without_keys", "null0")):
                if store not in mine[short]:
                    continue
                t, o = v[field], mine[short][store][g]
                spot = here + (field,)
                p_check(at(*spot, "p"), trans, f"{label} p {field}", t["p"], t["hits"], o["p"], o["hits"], 0, top)
                draw(at(*spot, "null_mean"), trans, f"{label} null mean {field}", t["null_mean"], o["mean"],
                     mean_se(o, n), mean_se(o, n), 0, False)
                for name, q in (("null_median", 0.5), ("null_q99", 0.99)):
                    draw(at(*spot, name), trans, f"{label} {name} {field}", t[name], o["q"][str(q)],
                         pct_se(o, q, n), pct_se(o, q, n), 0, False)
                report(at(*spot, "null_max"), trans, f"{label} null max {field}", t["null_max"], o["max"])
    for key, v in data["neighbors_alone"].items():
        o = mine["both"]["alone"][GROUP[key]]
        here = ("neighbors_alone", key)
        draw(at(*here, "mean"), trans, f"neighbors alone mean excess, {key}", v["mean"] - 1, o["mean"],
             mean_se(o, n), mean_se(o, n), 0, main and key == "all")
        draw(at(*here, "q99"), trans, f"neighbors alone q99 excess, {key}", v["q99"] - 1, o["q"]["0.99"],
             pct_se(o, 0.99, n), pct_se(o, 0.99, n), 0, False)
        report(at(*here, "max"), trans, f"neighbors alone max excess, {key}", v["max"] - 1, o["max"])
    for key, v in data["t1663_design_not_deciding"].items():
        g, here = GROUP[key], ("t1663_design_not_deciding", key)
        o = mine["t1663"]["null"][g]
        exact(at(*here, "cells"), trans, f"T1663 design cells, {key}", v["cells"],
              mine["t1663"]["groups"][g]["cells"], False)
        exact(at(*here, "observed"), trans, f"T1663 design mean z2, {key}", v["observed"],
              mine["t1663"]["groups"][g]["x"] + 1, False)
        p_check(at(*here, "p"), trans, f"T1663 design p, {key}", v["p"], v["hits"], o["p"], o["hits"], 0, False)
        draw(at(*here, "null_q99"), trans, f"T1663 design null q99, {key}", v["null_q99"], o["q"]["0.99"],
             pct_se(o, 0.99, n), pct_se(o, 0.99, n), 0, False)

    forecast = mine["forecast"]
    data, at = jfile("forecast", trans)
    se_t, se_o = share_se(data["above_q99"], data["copies"], forecast["above"], forecast["copies"])
    exact(at("copies"), trans, "forecast copies", data["copies"], forecast["copies"], main)
    draw(at("above_q99"), trans, "forecast share above q99", data["above_q99"] / data["copies"],
         forecast["above"] / forecast["copies"], se_t, se_o, 0, main)
    exact(at("pass"), trans, "forecast gate", data["pass"], forecast["above"] >= 970, main)
    s = mine["both"]["null"]["all"]
    for name, q in (("null_median", 0.5), ("null_q99", 0.99)):
        draw(at(name), trans, f"forecast {name}", data[name], s["q"][str(q)], pct_se(s, q, n), pct_se(s, q, n), 0,
             False)
    se = pct_se(forecast, 0.5, forecast["copies"])
    draw(at("planted_median"), trans, "forecast planted median", data["planted_median"], forecast["q"]["0.5"],
         se, se, 0, False)
    report(at("planted_min"), trans, "forecast planted min", data["planted_min"], forecast["min"])
    report(at("planted_max"), trans, "forecast planted max", data["planted_max"], forecast["max"])

    control = mine["control"]
    data, at = jfile("control", trans)
    hits, copies = data["above_q99"], len(data["draws"])
    se_t, se_o = share_se(hits, copies, control["above"], control["copies"])
    exact(at("draws"), trans, "control copies", copies, control["copies"], main)
    draw(at("above_q99"), trans, "control share above q99", hits / copies, control["above"] / control["copies"],
         se_t, se_o, 0, main)
    exact(at("pass"), trans, "control gate", data["pass"], control["above"] >= 18, main)

    cal = mine["calibration"]
    data, at = jfile("calibration", trans)
    exact(at("copies"), trans, "calibration copies", data["copies"], cal["copies"], main)
    m = r.CALIB
    for key, o, name in (("mean_excess_with_keys", cal["x"]["mean"], "x"),
                         ("mean_excess_without_keys", cal["x0"]["mean"], "x0"),
                         ("ratio_of_means", cal["ratio_of_means"], "ratio")):
        se = mean_se(cal[name], m)
        draw(at(key), trans, f"calibration {key}", data[key], o, se, se, 0, False)
    for key, q in (("ratio_q05", 0.05), ("ratio_median", 0.5), ("ratio_q95", 0.95)):
        se = pct_se(cal["ratio"], q, m)
        draw(at(key), trans, f"calibration {key}", data[key], cal["ratio"]["q"][str(q)], se, se, 0,
             main and q == 0.5)
    for key, o in (("share_of_copies_at_half_or_more", cal["half_or_more"]),
                   ("share_of_copies_under_a_quarter", cal["under_quarter"])):
        t = data[key]
        se_t, se_o = share_se(round(t * m), m, round(o * m), m)
        draw(at(key), trans, f"calibration {key}", t, o, se_t, se_o, 0, False)


def check_twins(res, text, gc):
    path = "results/t1607/pairs.json"
    raw = show(T1607, path)
    stored = json.loads(raw)["GC2a"]
    lines = r.load(text["GC2a"], gc, res["options"])
    count = Counter()
    for _, _, _, words in lines:
        count.update([w for w in words if w is not None][1:-1])
    exact(path, "GC2a", "loaded lines", stored["lines"], len(lines), True)
    exact(path, "GC2a", "mid-line tokens", stored["mid_tokens"], sum(count.values()), False)
    for short, pair in PAIR.items():
        mine = sorted([a, b, count[a], count[b]] for p, a, b in res["twins"] if p == pair)
        exact(path, "GC2a", f"{pair} twins with token counts", sorted(stored["pairs"][short]), mine, True)


def variants(res, text, gc, out):
    """Counts and exact values under the other reading of each unstated step."""
    rows = []
    twins = [tuple(t) for t in res["twins"]]

    def measure(lines, top):
        toks, info = r.entries(lines, twins, top)
        d = r.Design(r.same_tokens(toks, (0, 1)), (0, 1))
        k, u = r.observed(d), r.observed(r.Unkeyed(d))
        return (f"lines {len(lines)}, words {info['words']}, entries {info['entries']}, cells {len(d.names)}, "
                f"x {k['all']['x']:.4f}, x0 {u['all']['x']:.4f}, x/x0 {k['all']['x'] / u['all']['x']:.4f}")

    for trans in ("ZL3b", "IT2a"):
        base = dict(res["options"])
        lines = r.load(text[trans], None, base)
        top = r.classes(lines, base)
        rows.append(["as judged", trans, measure(lines, top)])
        old = r.load(text[trans], None, dict(base, braces="delete"))
        rows.append(["letters inside {...} deleted", trans, measure(old, r.classes(old, base))])
        marked = sum("'" in row for row in text[trans].split("\n")
                     if (m := r.LOCUS.match(row)) and m.group(3) in "@+" and m.group(4) == "P")
        rows.append(["apostrophes dropped from words (both scripts do)", trans, f"{marked} paragraph loci hold one"])
        rows.append(["classes ranked by all kept word tokens", trans, measure(lines, r.classes(lines, dict(
            base, classes="tokens")))])
    with open(os.path.join(out, "unstated.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "transcription", "result"])
        w.writerows(rows)


def main():
    recount, dl, table, out = sys.argv[1:5]
    r.below_normal()
    with open(recount, encoding="utf-8") as fh:
        res = json.load(fh)
    with open(table, encoding="utf-8") as fh:
        gc = json.load(fh)["GC"]
    text = {k: r.read_checked(os.path.join(dl, k + "-n.txt"), d) for k, d in r.DIGESTS.items()}
    mutate = "--mutate" in sys.argv
    if mutate:
        z = res["ZL3b"]
        z["both"]["groups"]["all"]["x0"] += 0.001
        z["cells"][0]["z"] += 1e-6
        z["info"]["entries"] += 1
        z["both"]["null"]["all"].update(hits=600, p=601 / (r.PERMS + 1))
    check_readme(res)
    for trans in ("ZL3b", "IT2a"):
        check_json(res, trans)
    check_twins(res, text, gc)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "checks.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["target", "transcription", "quantity", "logged", "recount", "tolerance", "kind", "deciding",
                    "status"])
        w.writerows(ROWS)
    if not mutate:
        variants(res, text, gc, out)
    tally = Counter((row[7], row[8]) for row in ROWS)
    print("rows", len(ROWS), {f"deciding={a} {b}": n for (a, b), n in sorted(tally.items())})
    fails = [row for row in ROWS if row[8] == "FAIL"]
    for row in fails[:40]:
        print("FAIL", row)
    worst = max(abs(row[4] - row[3]) / max(1, abs(row[3])) for row in ROWS
                if row[6] == "exact" and isinstance(row[3], float) and ".json" in row[0])
    print("largest relative difference of a JSON float:", worst)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
