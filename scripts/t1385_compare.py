"""Judge the T1385 recount against the logged T189 values.

usage: t1385_compare.py DL OUT   (OUT holds recount.json and first_pass/recount.json)
"""
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import t1385_recount as r  # noqa: E402

REPORT = "results/t184_192.md"
TARGET_DRAWS = 200
LOGGED = {  # report line, pairs, JS consecutive, JS random, p
    "Latin": (47, 1200, "0.774", "0.866", "0.005"),
    "A": (48, 119, "0.822", "0.870", "0.005"),
    "B": (49, 350, "0.837", "0.889", "0.005"),
}
HEAD = ["check", "text", "file_line", "logged", "own", "tolerance", "result", "deciding"]
TOGGLES = [
    ("pairs", "adjacent", "AB"),
    ("gap", "split", "AB"),
    ("gap", "join", "AB"),
    ("para", "marks", "AB"),
    ("braces", "delete", "AB"),
    ("pages", "all", "AB"),
    ("latin_page", "4", ["Latin"]),
    ("per_draw", "300", ["A", "B", "Latin"]),
]


def judge(texts, draws="200"):
    """The rows for one recount; p and the random mean use the given draw count."""
    rows = []

    def add(check, name, where, logged, own, tol, ok):
        rows.append([check, name, where, logged, own, tol, "pass" if ok else "FAIL"])

    calls = {}
    for name, (line, pairs, cons, rand, p) in LOGGED.items():
        t, where = texts[name], f"{REPORT}:{line}"
        d, n = t["draws"][draws], int(draws)
        add("consecutive pairs", name, where, pairs, t["pairs"], "0", t["pairs"] == pairs)
        own = t["js_consecutive"]
        add("JS consecutive", name, where, cons, f"{own:.6f}", "3 decimals", f"{own:.3f}" == cons)
        se_t = d["se"] * math.sqrt(n / TARGET_DRAWS)
        tol = 4 * math.hypot(se_t, d["se"]) + 0.0005
        add("JS random", name, where, rand, f"{d['mean']:.6f}", f"{tol:.5f}",
            abs(d["mean"] - float(rand)) <= tol)
        hits_t = round(float(p) * (TARGET_DRAWS + 1) - 1)
        pbar = (hits_t + d["hits"] + 1) / (TARGET_DRAWS + n + 2)
        v = pbar * (1 - pbar)
        tol = 4 * math.sqrt(v / TARGET_DRAWS + v / n) + 0.0005
        add("p", name, where, p, f"{d['p']:.6f}", f"{tol:.5f}", abs(d["p"] - float(p)) <= tol)
        calls[name] = own < d["mean"] and d["p"] < 0.01
    for name, ok in calls.items():
        add("call: lower than random, p < .01", name, f"{REPORT}:{LOGGED[name][0]}", "yes",
            "yes" if ok else "no", "-", ok)
    return rows


def f191(texts):
    where, rows = "findings.csv:192", []
    d = {n: texts[n]["draws"]["200"] for n in LOGGED}
    for name, (_, _, cons, rand, p) in LOGGED.items():
        own = texts[name]["js_consecutive"]
        rows.append(["F191 JS consecutive", name, where, cons, f"{own:.6f}", "3 decimals",
                     "pass" if f"{own:.3f}" == cons else "FAIL"])
        tol = 4 * math.sqrt(2) * d[name]["se"] + 0.0005
        rows.append(["F191 JS random", name, where, rand, f"{d[name]['mean']:.6f}", f"{tol:.5f}",
                     "pass" if abs(d[name]["mean"] - float(rand)) <= tol else "FAIL"])
        hits_t = round(float(p) * (TARGET_DRAWS + 1) - 1)
        pbar = (hits_t + d[name]["hits"] + 1) / (TARGET_DRAWS * 2 + 2)
        tol = 4 * math.sqrt(2 * pbar * (1 - pbar) / TARGET_DRAWS) + 0.0005
        rows.append(["F191 p", name, where, p, f"{d[name]['p']:.6f}", f"{tol:.5f}",
                     "pass" if abs(d[name]["p"] - float(p)) <= tol else "FAIL"])
    return rows


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def variant(dl, key, value, names):
    opts = dict(r.OPTS, **{key: value})
    zl = os.path.join(dl, "ivtff", "ZL3b-n.txt")
    pars = r.voynich(zl, opts)
    texts = {}
    for name in names:
        sel = (r.latin(os.path.join(dl, "bible", "Latin.xml"), opts) if name == "Latin"
               else [p for p in pars if p[0] == name])
        texts[name] = r.measure(name, sel, opts, False)
    return texts


def main(dl, out):
    r.low_priority()
    main_texts = load(os.path.join(out, "recount.json"))["texts"]
    first = load(os.path.join(out, "first_pass", "recount.json"))["texts"]
    rows = [x + ["yes"] for x in judge(main_texts) + f191(main_texts)]
    rows += [["50 draws: " + x[0]] + x[1:] + ["no"] for x in judge(main_texts, "50")
             if x[0] in ("p", "call: lower than random, p < .01")]
    control = judge(first)
    failed = {(x[0], x[1]) for x in control if x[6] == "FAIL"}
    if ("consecutive pairs", "B") not in failed or ("JS consecutive", "B") not in failed:
        raise SystemExit("negative control: the first-pass B values were not rejected")
    rows += [["first pass: " + x[0]] + x[1:] + ["no"] for x in control if x[6] == "FAIL"]

    unstated = []
    for key, value, names in TOGGLES:
        texts = variant(dl, key, value, names)
        for name in names:
            t = texts[name]
            _, pairs, cons, rand, _ = LOGGED[name]
            d = t["draws"]["200"]
            se = d["se"]
            flips = []
            if t["pairs"] != pairs:
                flips.append("pairs")
            if f"{t['js_consecutive']:.3f}" != cons:
                flips.append("JS consecutive")
            if abs(d["mean"] - float(rand)) > 4 * math.sqrt(2) * se + 0.0005:
                flips.append("JS random")
            if not (t["js_consecutive"] < d["mean"] and d["p"] < 0.01):
                flips.append("call")
            unstated.append([f"{key}={value}", name, t["pairs"], f"{t['js_consecutive']:.6f}",
                             f"{d['mean']:.6f}", f"{d['p']:.6f}", "; ".join(flips) or "none"])
            for check, logged, own, bad in (
                    ("consecutive pairs", pairs, t["pairs"], "pairs" in flips),
                    ("JS consecutive", cons, f"{t['js_consecutive']:.6f}", "JS consecutive" in flips),
                    ("JS random", rand, f"{d['mean']:.6f}", "JS random" in flips)):
                if bad:
                    rows.append([f"{key}={value}: {check}", name, f"{REPORT}:{LOGGED[name][0]}",
                                 logged, own, "-", "FAIL", "no"])
    write_csv(os.path.join(out, "checks.csv"), HEAD, rows)
    write_csv(os.path.join(out, "unstated.csv"),
              ["option", "text", "pairs", "js_consecutive", "js_random", "p", "breaks"], unstated)
    deciding = [x for x in rows if x[7] == "yes"]
    bad = [x for x in deciding if x[6] == "FAIL"]
    print(f"deciding rows {len(deciding)}, failing {len(bad)}: "
          f"{'supported' if not bad else 'refuted'}")
    for x in rows:
        if x[6] == "FAIL" or x[7] == "no":
            print(" ", x)
    for x in unstated:
        print(x)


if __name__ == "__main__":
    main(*sys.argv[1:])
