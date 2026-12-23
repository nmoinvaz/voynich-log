"""T1376: compare the T158 recount with the logged values; toggles and seed spread.
Usage: t1376_compare.py DL OUT"""
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1376_recount as rc  # noqa: E402

TARGET = {
    "Latin, first line padded (control)": (10493, "6.45", 41972, "5.43", "1.02", 1.0182264366720677, 31),
    "Voynich A": (1656, "4.29", 7981, "4.02", "0.27", 0.2722907878433505, 32),
    "Voynich B": (4267, "4.87", 16250, "4.48", "0.38", 0.3828238611166199, 33),
}
TARGET_HITS = 0
TARGET_DRAWS = 1000
TARGET_P = 0.001
REPORT = "results/t156_161.md"


def p_tolerance(hits_own, n_own):
    pbar = (TARGET_HITS + hits_own + 1) / (TARGET_DRAWS + n_own + 2)
    se = math.sqrt(pbar * (1 - pbar) / TARGET_DRAWS)
    se_own = math.sqrt(pbar * (1 - pbar) / n_own)
    return 4 * math.sqrt(se * se + se_own * se_own) + 0.0005


def calls(r):
    return r["diff"] >= 0.3 and r["p"] < 0.01


def checks(rows, label):
    out = []
    for r in rows:
        n1, m1, n2, m2, d2, dfull, line = TARGET[r["row"]]
        loc = "%s:%d" % (REPORT, line)

        def add(item, target, own, ok):
            out.append({"set": label, "row": r["row"], "item": item, "target": target, "own": own,
                        "pass": "yes" if ok else "no", "case": "" if ok else loc})
        add("first-line words", n1, r["first_n"], r["first_n"] == n1)
        add("first-line mean", m1, r["first_mean_2dp"], r["first_mean_2dp"] == m1)
        add("lines 2+ words", n2, r["rest_n"], r["rest_n"] == n2)
        add("lines 2+ mean", m2, r["rest_mean_2dp"], r["rest_mean_2dp"] == m2)
        add("difference", d2, r["diff_2dp"], r["diff_2dp"] == d2)
        add("difference, full float", "%.16g" % dfull, "%.16g" % r["diff"], abs(r["diff"] - dfull) < 1e-12)
        tol = p_tolerance(r["hits"], rc.CONV["draws"])
        add("p (tolerance %.4f)" % tol, "%.6f" % (1 / 1001), "%.6f" % r["p"], abs(r["p"] - 1 / 1001) <= tol)
    want = {"Latin, first line padded (control)": True, "Voynich A": False, "Voynich B": True}
    for r in rows:
        line = TARGET[r["row"]][6]
        got = calls(r)
        ok = got == want[r["row"]]
        out.append({"set": label, "row": r["row"], "item": "display-like call (diff >= 0.3 and p < .01)",
                    "target": want[r["row"]], "own": got, "pass": "yes" if ok else "no",
                    "case": "" if ok else "%s:%d" % (REPORT, line)})
    return out


def conv_with(**kw):
    c = dict(rc.CONV)
    c.update(kw)
    return c


def main(dl, out):
    rc.lower_priority()
    os.makedirs(out, exist_ok=True)
    base_conv = dict(rc.CONV)
    rows = rc.run(dl, base_conv)
    with open(os.path.join(out, "recount.json"), "w", newline="\n") as fh:
        json.dump({"conv": base_conv, "rows": rows}, fh, indent=1, sort_keys=True)
        fh.write("\n")
    allc = checks(rows, "adopted")

    blind = json.load(open(os.path.join(out, "blind", "recount.json")))["rows"]
    blind_c = checks(blind, "blind pass (plan conventions)")
    allc += blind_c

    ctrl = rc.run(dl, conv_with(gap="join"))
    cc = checks(ctrl, "negative control (gap=join)")
    nfail = sum(c["pass"] == "no" for c in cc)
    allc += cc
    allc.append({"set": "negative control", "row": "all", "item": "gap=join must fail some check",
                 "target": ">=1 failing", "own": "%d failing" % nfail, "pass": "yes" if nfail else "no", "case": ""})

    cols = ["set", "row", "item", "target", "own", "pass", "case"]
    with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(allc)

    toggles = [
        ("minlines", "2", "1", "one-line paragraphs are dropped"),
        ("at_start", "1", "0", "a locus marker @ starts a paragraph"),
        ("at_words", "drop", "keep", "words holding @NNN; are dropped"),
        ("gap", "gap", "join", "<-> splits words (other tags join)"),
        ("braces", "keep", "delete", "letters inside {...} kept (committed loader) or deleted"),
        ("glyph", "token", "char", "glyph = EVA token, not character"),
        ("pages", "strict", "all", "only f<n>[rv]<n>? pages"),
        ("words", "az", "loose", "only a-z words kept"),
        ("latin_rule", "exclusive", "floor", "Latin paragraph count: range(0, n-40, 40)"),
        ("latin", "letters", "ws", "Latin words split at non-letters"),
        ("null", "any", "later", "null picks the pseudo-first line among lines 2+"),
    ]
    trows = []
    for key, adopted, alt, text in toggles:
        res = rc.run(dl, conv_with(**{key: alt}))
        cs = checks(res, "t")
        nf = [c for c in cs if c["pass"] == "no"]
        d = {r["row"]: r for r in res}
        trows.append({
            "step": text, "key": key, "adopted": adopted, "alternative": alt,
            "A first/rest words": "%d / %d" % (d["Voynich A"]["first_n"], d["Voynich A"]["rest_n"]),
            "A means": "%s / %s" % (d["Voynich A"]["first_mean_2dp"], d["Voynich A"]["rest_mean_2dp"]),
            "A diff": "%.4f" % d["Voynich A"]["diff"],
            "B first/rest words": "%d / %d" % (d["Voynich B"]["first_n"], d["Voynich B"]["rest_n"]),
            "B means": "%s / %s" % (d["Voynich B"]["first_mean_2dp"], d["Voynich B"]["rest_mean_2dp"]),
            "B diff": "%.4f" % d["Voynich B"]["diff"],
            "Latin first/rest words": "%d / %d" % (d["Latin, first line padded (control)"]["first_n"],
                                                   d["Latin, first line padded (control)"]["rest_n"]),
            "Latin diff": "%.4f" % d["Latin, first line padded (control)"]["diff"],
            "hits A/B/Latin": "%d/%d/%d" % (d["Voynich A"]["hits"], d["Voynich B"]["hits"],
                                            d["Latin, first line padded (control)"]["hits"]),
            "failing checks": len(nf),
        })
    with open(os.path.join(out, "unstated.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, list(trows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(trows)

    seeds = []
    for k in range(20):
        res = rc.run(dl, conv_with(seed=":s%d" % k))
        seeds.append({"seed": k, **{r["row"] + " hits": r["hits"] for r in res},
                      **{r["row"] + " null mean": "%.5f" % r["null_mean"] for r in res},
                      **{r["row"] + " null sd": "%.5f" % r["null_sd"] for r in res}})
    res = rc.run(dl, conv_with(rng="randrange9"))
    seeds.append({"seed": "random.Random(9).randrange", **{r["row"] + " hits": r["hits"] for r in res},
                  **{r["row"] + " null mean": "%.5f" % r["null_mean"] for r in res},
                  **{r["row"] + " null sd": "%.5f" % r["null_sd"] for r in res}})
    with open(os.path.join(out, "seeds.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, list(seeds[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(seeds)

    ad = [c for c in allc if c["set"] == "adopted"]
    print("adopted: %d/%d pass" % (sum(c["pass"] == "yes" for c in ad), len(ad)))
    print("blind pass: %d/%d pass" % (sum(c["pass"] == "yes" for c in blind_c), len(blind_c)))
    print("negative control failing: %d" % nfail)
    for r in rows:
        print(r["row"], r["first_n"], r["first_mean_2dp"], r["rest_n"], r["rest_mean_2dp"], r["diff_2dp"],
              "hits=%d p=%.6f null=%.5f sd=%.5f" % (r["hits"], r["p"], r["null_mean"], r["null_sd"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
