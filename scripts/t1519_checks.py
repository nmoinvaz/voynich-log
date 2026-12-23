"""T174 recounted under the reviewed code's conventions, with the check table."""
import argparse
import csv
import math
import os
import random
import re
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1519_recount import chunk, latin, test  # noqa: E402

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def glyphs(w):
    return tuple(GLYPH.findall(w))


def voynich(path, braces):
    lang, pages = {}, {"A": {}, "B": {}}
    for raw in open(path, encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", t)
        words = [glyphs(w) for w in t.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            pages[lang[m[1]]].setdefault(m[1], []).append(words)
    return {k: list(v.values()) for k, v in pages.items()}


def timm(path):
    words = [glyphs(w) for l in open(path, encoding="utf-8") if not l.startswith("#")
             for w in l.split()][:30000]
    return chunk(chunk(words, 9), 20)


def plant(pages, rng, rate=0.2):
    def variant(w):
        i = rng.randrange(len(w))
        return w[:i] + (rng.choice("aeiourstnlm"),) + w[i + 1:]

    out = []
    for page in pages:
        new = [page[0]]
        for line in page[1:]:
            above = new[-1]
            new.append([variant(above[j]) if j < len(above) and rng.random() < rate else w
                        for j, w in enumerate(line)])
        out.append(new)
    return out


def texts(args, braces):
    v = voynich(os.path.join(args.dl, "ivtff", "ZL3b-n.txt"), braces)
    lat = latin(os.path.join(args.dl, "bible", "Latin.xml"), 30000, 8, 25)
    lat = [[[tuple(w) for w in l] for l in p] for p in lat]
    return {"A": v["A"], "B": v["B"], "Timm": timm(args.timm), "Latin": lat}


# T174 as printed: words, match %, shuffled %, ratio, p
TARGET = {"A": (10257, 12.48, 11.33, 1.10, 0.020), "B": (22228, 11.49, 10.15, 1.13, 0.020),
          "Timm": (10283, 16.66, 15.92, 1.05, 0.020), "Latin": (28800, 5.27, 5.14, 1.02, 0.176),
          "Latin planted": (28800, 24.31, 11.33, 2.14, 0.020)}
NAIBBE = (33064, 5.41, 5.31, 1.02, 0.275)
F176 = {"A": 1.10, "B": 1.13, "Timm": 1.05, "Latin": 1.02, "Latin planted": 2.14}


def p_tol(target, r, draws):
    own = (1 + r["ge"]) / (draws + 1)
    floor = 1 / (draws + 1)
    if any(abs(x - floor) < 5e-4 or x in (0, 1) for x in (target, own)):
        hits_t = max(round(target * (draws + 1)) - 1, 0)
        pbar = (hits_t + r["ge"] + 1) / (2 * draws + 2)
        se = [math.sqrt(pbar * (1 - pbar) / draws)] * 2
    else:
        se = [math.sqrt(x * (1 - x) / draws) for x in (target, own)]
    return own, 4 * math.hypot(*se) + 0.0005


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timm")
    ap.add_argument("out")
    ap.add_argument("--dl", default=os.path.expanduser("~/Source/voynich-log/dl"))
    ap.add_argument("--draws", type=int, default=50)
    ap.add_argument("--seed", type=int, default=1519)
    args = ap.parse_args()
    n = args.draws

    res, loaders = {}, []
    for braces in ("delete", "keep"):
        t = texts(args, braces)
        t["Latin planted"] = plant(t["Latin"], random.Random(args.seed))
        res[braces] = {k: test(v, n, args.seed) for k, v in t.items()}
        for k, r in res[braces].items():
            loaders.append([braces, k, r["words"], r["hits"], f"{100 * r['obs']:.4f}",
                            f"{100 * r['shuf']:.4f}", f"{100 * r['sd']:.4f}", f"{r['ratio']:.4f}",
                            f"{(1 + r['ge']) / (n + 1):.4f}"])
    base = texts(args, "delete")["Latin"]
    plants = [test(plant(base, random.Random(s)), n, s) for s in range(args.seed, args.seed + 20)]
    plant_sd = {k: statistics.stdev([p[k] for p in plants]) for k in ("obs", "shuf", "ratio")}

    # loader whose word counts give the printed ones
    judged = max(res, key=lambda b: sum(res[b][k]["words"] == TARGET[k][0] for k in "AB"))
    rows = []

    def add(name, target, own, tol, deciding, ok=None):
        if ok is None:
            ok = abs(own - target) <= tol
        rows.append([name, target, own, tol, "yes" if deciding else "no", "pass" if ok else "FAIL"])

    for k, (words, obs, shuf, ratio, p) in TARGET.items():
        r = res[judged][k]
        add(f"{k} words", words, r["words"], 0, True)
        if k == "Latin planted":
            tol = 100 * 4 * math.sqrt(2) * plant_sd["obs"] + 0.005
            add(f"{k} match %", obs, round(100 * r["obs"], 4), round(tol, 4), True)
            stol = 100 * 4 * math.sqrt(2) * plant_sd["shuf"] + 0.005
            rtol = 4 * math.sqrt(2) * plant_sd["ratio"] + 0.005
        else:
            own = f"{100 * r['obs']:.2f}"
            add(f"{k} match %", obs, float(own), 0, True, own == f"{obs:.2f}")
            se = r["sd"] / math.sqrt(n)
            stol = 100 * 4 * math.sqrt(2) * se + 0.005
            rtol = 4 * math.sqrt(2) * r["ratio"] * se / r["shuf"] + 0.005
        add(f"{k} shuffled %", shuf, round(100 * r["shuf"], 4), round(stol, 4), True)
        add(f"{k} ratio", ratio, round(r["ratio"], 4), round(rtol, 4), True)
        own, ptol = p_tol(p, r, n)
        add(f"{k} p", p, round(own, 4), round(ptol, 4), True)
        add(f"F176 ratio {k}", F176[k], round(r["ratio"], 4), round(rtol, 4), True)
        passes = r["ratio"] >= 1.2 and own < 0.01
        expect = k == "Latin planted"
        add(f"call {k}: ratio >= 1.2 and p < 0.01", expect, passes, 0, True, passes == expect)
        if expect:
            add(f"call {k}: ratio >= 1.2 only", expect, r["ratio"] >= 1.2, 0, False)
    for name, value in zip(("words", "match %", "shuffled %", "ratio", "p"), NAIBBE):
        rows.append([f"Naibbe {name}", value, "taken as printed", "", "no", "not run"])

    os.makedirs(args.out, exist_ok=True)
    for name, head, body in (
            ("checks.csv", ["name", "T174", "recount", "tolerance", "deciding", "pass"], rows),
            ("loaders.csv", ["braces", "text", "words", "hits", "match_pct", "shuffled_pct",
                             "shuffled_sd_pct", "ratio", "p"], loaders)):
        with open(os.path.join(args.out, name), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head)
            w.writerows(body)
    print("judged loader: braces", judged)
    print("plant sd", {k: round(v, 5) for k, v in plant_sd.items()})
    dec = [r for r in rows if r[4] == "yes"]
    print(sum(r[5] == "pass" for r in dec), "of", len(dec), "deciding rows pass")


if __name__ == "__main__":
    main()
