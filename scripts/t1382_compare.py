#!/usr/bin/env python3
"""Judge the T196 recount: deciding rows, unstated steps, control and exploratory nulls.

usage: t1382_compare.py DL OUT
"""
import math
import os
import random
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1382_recount as rc  # noqa: E402

TEXTS = ("Latin", "A", "B")
TARGETS = {  # results/t193_200.md, T196 section
    "Latin": {"turns": 298, "js": "0.779", "null_mean": 0.866, "p": 0.005},
    "A": {"turns": 101, "js": "0.822", "null_mean": 0.870, "p": 0.005},
    "B": {"turns": 68, "js": "0.805", "null_mean": 0.889, "p": 0.005},
}
ROWS = ("turns", "js", "null_mean", "p")
JUDGED = dict(rc.DEFAULTS, **rc.REVIEWED)
BIG = 10000


def check(row, result):
    """(target, own, tolerance, passed) for one deciding row."""
    target = TARGETS[result["text"]][row]
    if row == "turns":
        return str(target), str(result[row]), "0", result[row] == target
    if row == "js":
        return target, "%.6f" % result[row], "0.0005", "%.3f" % result[row] == target
    if row == "null_mean":
        tol = 4 * math.sqrt(2) * result["null_sd"] / math.sqrt(rc.DRAWS) + 0.0005
    else:
        pbar = (result["hits"] + 1) / (2 * rc.DRAWS + 2)
        tol = 4 * math.sqrt(2) * math.sqrt(pbar * (1 - pbar) / rc.DRAWS) + 0.0005
    return ("%.3f" % target, "%.6f" % result[row], "%.6f" % tol,
            abs(result[row] - target) <= tol)


def called(result):
    """p below .01, compared as fractions."""
    return Fraction(1 + result["hits"], 1 + rc.DRAWS) < Fraction(1, 100)


def case(pair):
    return "ZL3b-n.txt:%d+ZL3b-n.txt:%d" % (pair[2], pair[6])


def differing(pairs, judged, label):
    """Turns of the judged reading a reading lacks (missing) or adds (extra), as file:line."""
    if label == "Latin":
        return ""
    own = {tuple(p[:9]) for p in pairs if p[0] == label}
    ref = {tuple(p[:9]) for p in judged if p[0] == label}
    order = lambda p: (p[2], p[6])
    return ";".join(["missing " + case(p) for p in sorted(ref - own, key=order)]
                    + ["extra " + case(p) for p in sorted(own - ref, key=order)])


def check_rows(reading, results, pairs, judged_pairs):
    out = []
    for result in results:
        for row in ROWS:
            target, own, tol, passed = check(row, result)
            cases = ""
            if not passed:
                cases = differing(pairs, judged_pairs, result["text"])
            out.append([reading, result["text"], row, target, own, tol,
                        "pass" if passed else "FAIL", cases])
    return out


def failing(results):
    return ["%s %s" % (r["text"], row) for r in results for row in ROWS if not check(row, r)[3]]


def brief(results):
    out = []
    for r in results:
        out += [r["turns"], "%.6f" % r["js"], "%.6f" % r["null_mean"], r["hits"]]
    return out


def lagged(dl, lag):
    """Pair each last paragraph with the first paragraph lag pages on."""
    results, rows = [], []
    for label, source, lang in rc.texts(dl, JUDGED):
        turns = rc.turns_of(source, lang, JUDGED, lag)
        observed = rc.mean([rc.js(a["words"], b["words"]) for _, a, _, b in turns])
        row = {"text": label, "turns": len(turns), "js": observed}
        row.update(rc.summarize(observed, rc.null_means(source, lang, JUDGED, "1382:" + label,
                                                        rc.PAIRS)))
        results.append(row)
        if label != "Latin":
            rows += [[label, a["page"], x["first"], x["last"], len(x["words"]), b["page"],
                      y["first"], y["last"], len(y["words"])] for a, x, b, y in turns]
    return results, rows


def size_matched(dl, null):
    """Null draws with as many pairs as the text has turns."""
    opt = dict(JUDGED, null=null)
    out = []
    for label, source, lang in rc.texts(dl, opt):
        turns = rc.turns_of(source, lang, opt)
        observed = rc.mean([rc.js(a["words"], b["words"]) for _, a, _, b in turns])
        means = rc.null_means(source, lang, opt, "1382:size:" + null + label, len(turns), BIG)
        s = rc.summarize(observed, means)
        out.append([null, label, len(turns), BIG, "%.6f" % observed, "%.6f" % s["null_mean"],
                    "%.6f" % (s["null_mean"] - observed), "%.6f" % s["null_sd"], s["hits"],
                    "%.6f" % s["p"]])
    return out


def replay(dl):
    """The reviewed code's own draw stream, random.Random(2) for each text."""
    out = []
    for label, source, lang in rc.texts(dl, JUDGED):
        means = rc.null_means(source, lang, JUDGED, 2, rc.PAIRS)
        out.append([label, "%.6f" % rc.mean(means), "%.3f" % rc.mean(means),
                    "%.3f" % TARGETS[label]["null_mean"]])
    return out


def main():
    dl, out = sys.argv[1], sys.argv[2]
    rc.below_normal()
    os.makedirs(os.path.join(out, "judged"), exist_ok=True)
    path = lambda name: os.path.join(out, name)

    judged, judged_pairs = rc.measure(dl, JUDGED)
    blind, blind_pairs = rc.measure(dl, rc.DEFAULTS)
    control, control_pairs = lagged(dl, 10)
    control_rows = check_rows("control_lag10", control, control_pairs, judged_pairs)
    rows = (check_rows("judged", judged, judged_pairs, judged_pairs)
            + check_rows("blind", blind, blind_pairs, judged_pairs) + control_rows)
    rc.write_csv(path("checks.csv"),
                 ["reading", "text", "row", "target", "own", "tolerance", "verdict", "cases"], rows)
    rc.write_csv(path("judged/pairs.csv"),
                 ["text", "page", "line_from", "line_to", "words", "next_page", "next_line_from",
                  "next_line_to", "next_words", "js"], judged_pairs)

    head = ["step", "adopted", "other", "failing_rows"]
    for label in TEXTS:
        head += [label + "_turns", label + "_js", label + "_null_mean", label + "_hits"]
    toggles = [["(none)", "", ""] + [""] + brief(judged)]
    others = [(k, rc.DEFAULTS[k]) for k in rc.REVIEWED]
    others += [("braces", "delete"), ("latin_pages", "300")]
    for key, value in others:
        results, _ = rc.measure(dl, dict(JUDGED, **{key: value}))
        toggles.append([key, JUDGED[key], value, ";".join(failing(results))] + brief(results))
    rc.write_csv(path("toggles.csv"), head, toggles)

    seeds = []
    for n in range(20):
        results, _ = rc.measure(dl, JUDGED, "1382:spread%d:" % n)
        seeds.append([n, ";".join(failing(results)), all(map(called, results))] + brief(results))
    rc.write_csv(path("seeds.csv"), ["seed", "failing_rows", "calls_hold"] + head[4:], seeds)

    rc.write_csv(path("replay.csv"), ["text", "null_mean", "rounded", "target"], replay(dl))
    rc.write_csv(path("size_matched.csv"),
                 ["null", "text", "pairs", "draws", "js", "null_mean", "gap", "null_sd", "hits", "p"],
                 size_matched(dl, "pool") + size_matched(dl, "edge"))

    bad = failing(judged)
    calls = all(map(called, judged))
    controlled = any(r[2] == "js" and r[6] == "FAIL" for r in control_rows)
    print("judged rows passing: %d of 12" % (12 - len(bad)))
    print("calls hold: %s" % calls)
    print("blind rows failing: %s" % "; ".join(failing(blind)))
    print("negative control flags a JS row: %s" % controlled)
    print("least null draw above the observed JS: "
          + ", ".join("%s %.6f" % (r["text"], r["null_min"] - r["js"]) for r in judged))
    print("seeds with all rows and calls: %d of 20" % sum(not s[1] and s[2] for s in seeds))
    print("verdict: %s" % ("supported" if not bad and calls else "refuted"))


if __name__ == "__main__":
    main()
