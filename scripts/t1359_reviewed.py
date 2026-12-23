"""T1359 second pass: T292's manuscript rows under the reviewed code's conventions.

Own implementation; nothing from t282, t292 or their imports is loaded. With one option switched
back to the other reading, the same run gives that step's effect for unstated.csv.
"""
import csv
import io
import itertools
import os
import re
import statistics
import sys
from collections import Counter

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import t1359_recount as blind  # noqa: E402

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def load(filt="letters"):
    heads, lang, lines = {}, {}, []
    for raw in open(blind.SRC, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if h:
            v = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            lang[h[1]] = v.get("L")
            p = re.match(r"f(\d+)([rv])", h[1])
            heads.setdefault((int(p[1]), p[2]), v)
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if m:
            lines.append((m[1], m[2]))
    words, order = {}, []
    for page, text in lines:
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        if filt == "letters":
            found = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        else:
            found = [x.lower() for x in re.split(r"[.\s]+", t) if x and "?" not in x and "@" not in x]
        w = [tuple(GLYPH.findall(x)) for x in found]
        w = [x for x in w if x]
        if not w:
            continue
        p = re.match(r"f(\d+)([rv])", page)
        key = (int(p[1]), p[2])
        if key not in words:
            words[key] = []
            order.append(key)
        words[key] += w
    return heads, words, order


def features(allw):
    out = []
    for g, _ in Counter(x for w in allw for x in w).most_common(14):
        out.append(lambda w, g=g: w.count(g) / len(w))
    for g, _ in Counter(w[0] for w in allw).most_common(8):
        out.append(lambda w, g=g: float(w[0] == g))
    for g, _ in Counter(w[-1] for w in allw).most_common(6):
        out.append(lambda w, g=g: float(w[-1] == g))
    for g, _ in Counter(w[:2] for w in allw if len(w) >= 2).most_common(8):
        out.append(lambda w, g=g: float(w[:2] == g))
    for g, _ in Counter(w[-2:] for w in allw if len(w) >= 2).most_common(8):
        out.append(lambda w, g=g: float(w[-2:] == g))
    for g, _ in Counter(allw).most_common(10):
        out.append(lambda w, g=g: float(w == g))
    out.append(lambda w: float(len(w)))
    return out


def compute(**opt):
    heads, words, order = load(opt.get("filt", "letters"))
    usable = [k for k in order if len(words[k]) >= 30 and heads[k].get("L") in ("A", "B")]
    feats = {L: features([w for k in usable if heads[k]["L"] == L for w in words[k]]) for L in "AB"}
    if opt.get("features") == "blind":
        for L in "AB":
            toks = ["".join(w) for k in usable if heads[k]["L"] == L for w in words[k]]
            cands = [(kind, c) for kind in ("first", "last", "has")
                     for c in sorted({c for t in toks for c in t})]
            feats[L] = [lambda w, f=f: float(blind.has("".join(w), f)) for f in cands
                        if 0.05 <= sum(blind.has(t, f) for t in toks) / len(toks) <= 0.95]
    values = {k: [[f(w) for w in words[k]] for f in feats[heads[k]["L"]]] for k in usable}

    quire_names = list(dict.fromkeys(heads[k]["Q"] for k in order))
    if opt.get("position") == "extant":
        count, pos = Counter(), {}
        for k in blind.load()[2]:
            count[heads[k]["Q"]] += 1
            pos[k] = count[heads[k]["Q"]]
    else:
        pos = {k: ord(heads[k]["P"]) for k in order}

    cache = {}

    def dist(a, b):
        key = (min(a, b), max(a, b))
        if key not in cache:
            terms = []
            for x, y in zip(values[a], values[b]):
                if opt.get("variance") == "within":
                    n = len(x) + len(y)
                    v = (len(x) * statistics.pvariance(x) + len(y) * statistics.pvariance(y)) / n
                else:
                    v = statistics.pvariance(x + y)
                if v > 1e-12:
                    diff = sum(x) / len(x) - sum(y) / len(y)
                    terms.append(diff ** 2 / (v * (1 / len(x) + 1 / len(y))))
            cache[key] = sum(terms) / len(terms)
        return cache[key]

    groups = {}
    for k in heads:
        if k in words and "B" in heads[k] and "F" in heads[k]:
            half = 0 if heads[k]["F"] in "abcdef" else 1
            groups.setdefault((heads[k]["Q"], heads[k]["B"]), {})[(half, k[1])] = k
    deepest = Counter()
    for h in heads.values():
        if "B" in h:
            deepest[h["Q"]] = max(deepest[h["Q"]], int(h["B"]))
    sheets = []
    for (q, b), d in groups.items():
        if len(d) != 4:
            continue
        four = [d[0, "r"], d[0, "v"], d[1, "r"], d[1, "v"]]
        langs = {heads[k].get("L") for k in four}
        if len(langs) != 1 or not langs <= {"A", "B"} or any(k not in values for k in four):
            continue
        if opt.get("inner") == "bifolio":
            if int(b) == deepest[q]:
                continue
        elif ord(heads[four[2]]["P"]) - ord(heads[four[1]]["P"]) == 1:
            continue
        sheets.append((q, b, langs.pop(), four))

    same_sheet = [set(s[3]) for s in sheets]
    curves = {}
    for q in quire_names:
        for L in "AB":
            pages = [k for k in usable if heads[k]["Q"] == q and heads[k]["L"] == L]
            curve = {}
            for x, y in itertools.combinations(pages, 2):
                if any(x in s and y in s for s in same_sheet):
                    continue
                curve.setdefault(abs(pos[x] - pos[y]), []).append((x, y))
            curves[q, L] = curve

    out = []
    for q, b, L, four in sheets:
        focal = set(four)
        curve = curves[q, L]
        if opt.get("curve") == "nofocal":
            curve = {d: [p for p in v if not focal & set(p)] for d, v in curve.items()}
            curve = {d: v for d, v in curve.items() if v}
        if not curve:
            continue

        def predict(d):
            if opt.get("tie") == "both":
                near = min(abs(e - d) for e in curve)
                hit = [e for e in curve if abs(e - d) == near]
            else:
                hit = [min(curve, key=lambda e: (abs(e - d), e))]
            return statistics.fmean(statistics.fmean(dist(*p) for p in curve[e]) for e in hit)

        fr, fv, sr, sv = four
        cross = [(fr, sr), (fr, sv), (fv, sr), (fv, sv)]
        obs = [dist(*p) for p in cross]
        gaps = [abs(pos[x] - pos[y]) for x, y in cross]
        pred = [predict(g) for g in gaps]
        out.append({"quire": q, "sheet": int(b), "lang": L, "D": statistics.fmean(obs),
                    "pred": statistics.fmean(pred), "dist": statistics.fmean(gaps),
                    "excess": statistics.fmean(obs) - statistics.fmean(pred),
                    "same": (dist(fr, fv) + dist(sr, sv)) / 2 - predict(1),
                    "words": [len(words[k]) for k in four]})
    return out, len(sheets), sheets


STEPS = [
    ("page distance", "difference of $P page letters; lost leaves and foldout panels keep their letters", "place among extant leaf sides", {"position": "extant"}),
    ("D features", "T253 set: 14 glyph shares, 8 first, 6 last, 8 start pairs, 8 end pairs, 10 words, length", "blind set: first, last and contained letters at 5-95% of words", {"features": "blind"}),
    ("curve language", "pages of the tested sheet's quire and language only", "not run", None),
    ("D variance", "variance of the two pages' words taken together", "variance within pages", {"variance": "within"}),
    ("word filter", "words of a-z only; comma splits words; glyphs ch sh cth ckh cph cfh are one unit", "keep other marks except ? and @", {"filt": "loose"}),
    ("innermost sheet", "second recto directly follows first verso in $P", "highest $B of the quire", {"inner": "bifolio"}),
    ("curve pairs", "all pairs not both on one tested sheet; focal pages paired with others stay in", "no page of the focal sheet", {"curve": "nofocal"}),
    ("absent distance", "nearest distance, the shorter on a tie", "mean of both tied distances", {"tie": "both"}),
    ("empty curve", "sheet dropped without notice (34 eligible, 30 scored)", "drop the sheet (same as reviewed)", None),
    ("bootstrap", "random.Random(3), choices in sheet order, sorted[50] and sorted[1949]", "random.Random(1359)", {"seed": 1359}),
]


def brief(sheets, seed):
    ex = [s["excess"] for s in sheets]
    lo, hi = blind.bounds(ex, seed)
    return (f"{len(sheets)} sheets ({sum(s['lang'] == 'A' for s in sheets)} A), excess {statistics.fmean(ex):+.3f} "
            f"({lo:+.3f} to {hi:+.3f}), {sum(e < 0 for e in ex)} below")


def main(outdir):
    sheets, eligible, listed = compute()
    res = blind.summarize(sheets, 3)
    table = blind.rows(res)
    table[-1] = ["t292.md heading sheets", "34", str(eligible), "exact", "no", "yes" if eligible == 34 else "no"]
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["name", "T292", "recount", "tolerance", "deciding", "pass"])
    w.writerows(table)
    open(os.path.join(outdir, "checks.csv"), "w").write(buf.getvalue())
    with open(os.path.join(outdir, "sheets.csv"), "w") as f:
        s = csv.writer(f, lineterminator="\n")
        s.writerow(["quire", "sheet", "lang", "words", "scored", "D", "predicted", "distance", "excess", "same_leaf"])
        scored = {(x["quire"], x["sheet"]): x for x in sheets}
        _, words, _ = load()
        for q, b, lang, four in listed:
            x = scored.get((q, int(b)))
            tail = ["no", "", "", "", "", ""] if x is None else [
                "yes", f"{x['D']:.6f}", f"{x['pred']:.6f}", f"{x['dist']:.2f}", f"{x['excess']:.6f}", f"{x['same']:.6f}"]
            s.writerow([q, b, lang, " ".join(str(len(words[k])) for k in four)] + tail)
    with open(os.path.join(outdir, "unstated.csv"), "w") as f:
        u = csv.writer(f, lineterminator="\n")
        u.writerow(["step", "reviewed_convention", "other_reading", "result_reviewed", "result_other"])
        base = brief(sheets, 3)
        for name, used, other, opt in STEPS:
            if opt is None:
                result = "not run"
            elif "seed" in opt:
                result = brief(sheets, opt["seed"])
            else:
                result = brief(compute(**opt)[0], 3)
            u.writerow([name, used, other, base, result])
    print("eligible", eligible, "scored", len(sheets))
    for name, r in res.items():
        print(name, {k: round(v, 4) for k, v in r.items()})


if __name__ == "__main__":
    main(sys.argv[1])
