"""Recount of the manuscript rows of results/t292.md from the IVTFF file."""
import csv
import io
import itertools
import os
import random
import re
import statistics
import sys

HOME = os.path.expanduser("~")
SRC = os.path.join(HOME, "Source/voynich-log/dl/ivtff/ZL3b-n.txt")


def words_of(text):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".")
    text = re.sub(r"<.*?>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w.lower() for w in re.split(r"[.,\s]+", text) if w and "?" not in w and "@" not in w]


def load():
    heads, words, order = {}, {}, []
    for line in open(SRC, encoding="utf-8", errors="replace"):
        if line.startswith("#"):
            continue
        m = re.match(r"<(f[^.>]+)>\s*<!(.*)>", line)
        if m:
            v = dict(re.findall(r"\$(\w)=(\S)", m.group(2)))
            p = re.match(r"f(\d+)([rv])", m.group(1))
            if not p or "F" not in v:
                continue
            key = (int(p.group(1)), p.group(2))
            if key not in heads:
                heads[key] = v
                order.append(key)
                words[key] = []
            continue
        m = re.match(r"<(f[^.>]+)\.[^,>]*,.(\w)[^>]*>\s*(.*)", line)
        if m and m.group(2) == "P":
            p = re.match(r"f(\d+)([rv])", m.group(1))
            if p and (int(p.group(1)), p.group(2)) in words:
                words[(int(p.group(1)), p.group(2))] += words_of(m.group(3))
    return heads, words, order


def feature_table(words, heads):
    tables = {}
    for lang in "AB":
        toks = [w for k in words if heads[k].get("L") == lang for w in words[k]]
        letters = sorted({c for w in toks for c in w if c.isalpha()})
        cands = [(kind, c) for kind in ("first", "last", "has") for c in letters]
        tables[lang] = [f for f in cands
                        if 0.05 <= sum(has(w, f) for w in toks) / len(toks) <= 0.95]
    return tables


def has(word, f):
    kind, c = f
    return word[0] == c if kind == "first" else word[-1] == c if kind == "last" else c in word


def distance(a, b):
    (ca, na), (cb, nb) = a, b
    terms = []
    for x, y in zip(ca, cb):
        p = (x + y) / (na + nb)
        if 0 < p < 1:
            terms.append((x / na - y / nb) ** 2 / (p * (1 - p) * (1 / na + 1 / nb)))
    return statistics.fmean(terms)


def compute():
    heads, words, order = load()
    feats = feature_table(words, heads)
    quires = {}
    for k in order:
        quires.setdefault(heads[k]["Q"], []).append(k)
    sheets = []
    for q, pages in quires.items():
        inner = max(int(heads[k]["B"], 36) for k in pages)
        pos = {k: i for i, k in enumerate(pages)}
        by_sheet = {}
        for k in pages:
            by_sheet.setdefault(int(heads[k]["B"], 36), []).append(k)
        for b, four in sorted(by_sheet.items()):
            if b == inner or len(four) != 4:
                continue
            first = sorted(k for k in four if heads[k]["F"] in "abcdef")
            second = sorted(k for k in four if heads[k]["F"] in "uvwxyz")
            langs = {heads[k].get("L") for k in four}
            if len(first) != 2 or len(second) != 2 or len(langs) != 1 or not langs <= {"A", "B"}:
                continue
            if any(len(words[k]) < 30 for k in four):
                continue
            lang = langs.pop()
            vec = {k: ([sum(has(w, f) for w in words[k]) for f in feats[lang]], len(words[k]))
                   for k in pages if heads[k].get("L") == lang and len(words[k]) >= 30}
            curve = {}
            for x, y in itertools.combinations([k for k in vec if k not in four], 2):
                curve.setdefault(abs(pos[x] - pos[y]), []).append(distance(vec[x], vec[y]))
            means = {d: statistics.fmean(v) for d, v in curve.items()}
            if not means:
                continue

            def predict(d):
                if d in means:
                    return means[d]
                near = min(abs(e - d) for e in means)
                return statistics.fmean(means[e] for e in means if abs(e - d) == near)

            cross = [(x, y) for x in first for y in second]
            obs = [distance(vec[x], vec[y]) for x, y in cross]
            dist = [abs(pos[x] - pos[y]) for x, y in cross]
            pred = [predict(d) for d in dist]
            same = [distance(vec[x], vec[y]) - predict(abs(pos[x] - pos[y]))
                    for x, y in (first, second)]
            sheets.append({"quire": q, "sheet": b, "lang": lang, "D": statistics.fmean(obs),
                           "pred": statistics.fmean(pred), "dist": statistics.fmean(dist),
                           "excess": statistics.fmean(o - p for o, p in zip(obs, pred)),
                           "same": statistics.fmean(same),
                           "words": [len(words[k]) for k in first + second]})
    return sheets


def bounds(vals, seed):
    rng = random.Random(seed)
    n = len(vals)
    means = sorted(statistics.fmean(rng.choices(vals, k=n)) for _ in range(2000))
    return means[50], means[1949]


def summarize(sheets, seed):
    out = {}
    for name in ("A+B", "A", "B"):
        sub = [s for s in sheets if s["lang"] in name]
        ex = [s["excess"] for s in sub]
        lo, hi = bounds(ex, seed)
        reps = [bounds(ex, i) for i in range(1, 201)]
        out[name] = {"sheets": len(sub), "D": statistics.fmean(s["D"] for s in sub),
                     "pred": statistics.fmean(s["pred"] for s in sub),
                     "dist": statistics.fmean(s["dist"] for s in sub),
                     "excess": statistics.fmean(ex), "lo": lo, "hi": hi,
                     "below": sum(e < 0 for e in ex),
                     "same": statistics.fmean(s["same"] for s in sub),
                     "se_lo": statistics.stdev(r[0] for r in reps),
                     "se_hi": statistics.stdev(r[1] for r in reps)}
    return out


TARGET = {"A+B": dict(sheets=30, D="2.28", pred="3.30", dist="10.5", excess="-1.03",
                      lo="-1.48", hi="-0.63", below=26, same="-0.47"),
          "A": dict(sheets=18, D="1.90", pred="2.54", dist="9.7", excess="-0.64",
                    lo="-0.93", hi="-0.36", below=16, same="-0.14"),
          "B": dict(sheets=12, D="2.84", pred="4.45", dist="11.7", excess="-1.61",
                    lo="-2.55", hi="-0.75", below=10, same="-0.96")}
F294 = [("A+B", k) for k in ("excess", "lo", "hi", "below", "sheets", "D", "pred", "dist", "same")]
F294 += [("A", k) for k in ("excess", "below", "sheets", "D", "pred")]
F294 += [("B", k) for k in ("excess", "below", "sheets", "D", "pred")]


def rows(res):
    out = []
    items = [("t292.md", n, k) for n in TARGET for k in TARGET[n]]
    items += [("F294", n, k) for n, k in F294]
    for src, name, key in items:
        want, got, r = TARGET[name][key], res[name][key], res[name]
        if key in ("sheets", "below"):
            tol, text, ok = "exact", str(got), got == want
        elif key in ("lo", "hi"):
            t = 4 * 2 ** 0.5 * r["se_" + key] + 0.005
            tol, text, ok = f"{t:.4f}", f"{got:.4f}", abs(got - float(want)) <= t
        else:
            digits = len(want.split(".")[1])
            tol, text = "exact", f"{got:.4f}"
            ok = f"{got:.{digits}f}" == want
        out.append([f"{src} {name} {key}", want, text, tol, "yes", "yes" if ok else "no"])
    call = "supported" if res["A+B"]["hi"] < 0 else "reversed" if res["A+B"]["lo"] > 0 else "not supported"
    out.append(["call A+B", "supported", call, "exact", "yes", "yes" if call == "supported" else "no"])
    total = str(res["A+B"]["sheets"])
    out.append(["t292.md heading sheets", "34", total, "exact", "no", "yes" if total == "34" else "no"])
    return out


def main(outdir):
    sheets = compute()
    res = summarize(sheets, 1359)
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["name", "T292", "recount", "tolerance", "deciding", "pass"])
    w.writerows(rows(res))
    open(os.path.join(outdir, "checks.csv"), "w").write(buf.getvalue())
    with open(os.path.join(outdir, "sheets.csv"), "w") as f:
        s = csv.writer(f, lineterminator="\n")
        s.writerow(["quire", "sheet", "lang", "words", "D", "predicted", "distance", "excess", "same_leaf"])
        for x in sheets:
            s.writerow([x["quire"], x["sheet"], x["lang"], " ".join(map(str, x["words"])),
                        f"{x['D']:.6f}", f"{x['pred']:.6f}", f"{x['dist']:.2f}",
                        f"{x['excess']:.6f}", f"{x['same']:.6f}"])
    for name, r in res.items():
        print(name, {k: round(v, 4) for k, v in r.items()})


if __name__ == "__main__":
    main(sys.argv[1])
