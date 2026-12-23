"""T1476: recount of T419a under the reviewed code's conventions, checked against its report.

Usage: t1476_judge.py DL OUTDIR
"""
import collections
import csv
import json
import random
import re
import sys

DL, OUT = sys.argv[1], sys.argv[2]
REPORT = "results/t419a/t419a.md"
FILES = {"ZL": "ivtff/ZL3b-n.txt", "IT": "ivtff/IT2a-n.txt"}
RARE = ["g", "x", "b", "j", "u", "z", "v", "c", "h"]
UNIT = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
DRAWS, BOOT = 200, 2000
REVIEWED = {"ab_pages_only": True, "comma_breaks": True, "plant_leaves_counts": False,
            "pct": "round", "top20": True, "tie": "first_hit", "plant_one_position": True,
            "align": "page", "base": "units"}


def load(path, o):
    lines, lang = [], {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\w+)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\w+)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        page = m[1]
        if o["ab_pages_only"] and not (re.fullmatch(r"f\d+[rv]\d?", page) and page in lang):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        first = "<%>" in t or m[3] == "@"
        t = re.sub(r"<[^>]*>", "", t)
        # letters inside braces become upper case so their origin can be counted
        t = re.sub(r"\{([^}]*)\}", lambda g: g[1].upper(), t)
        t = t.replace(",", "." if o["comma_breaks"] else "")
        words, brace = [], []
        for x in t.split("."):
            if not re.fullmatch(r"[a-zA-Z]+", x):
                continue
            found = list(UNIT.finditer(x.lower()))
            words.append(tuple(f[0] for f in found))
            brace.append(tuple(x[f.start():f.end()] != f[0] for f in found))
        if words:
            lines.append({"page": page, "lang": lang.get(page), "first": first, "words": words, "brace": brace})
    return lines


def pct(v, q, o):
    v = sorted(v)
    return v[int(round(q * (len(v) - 1))) if o["pct"] == "round" else int(q * len(v) + 1e-9)]


def summarize(v, q, seed, o):
    n = len(v)
    mean = sum(v) / n
    sd = (sum((x - mean) ** 2 for x in v) / (n - 1)) ** .5
    rng = random.Random(seed)
    boot = [pct(rng.choices(v, k=n), q, o) for _ in range(BOOT)]
    bm = sum(boot) / BOOT
    return {"mean": mean, "mean_se": sd / n ** .5, "pct": pct(v, q, o),
            "pct_se": (sum((x - bm) ** 2 for x in boot) / (BOOT - 1)) ** .5}


class Corpus:
    def __init__(self, name, o):
        self.o = o
        self.lines = load(DL + "/" + FILES[name], o)
        self.words = [w for l in self.lines for w in l["words"]]
        self.count = collections.Counter(self.words)
        units = collections.Counter(u for w in self.words for u in w)
        common = [u for u, c in units.most_common() if c >= 200 and u not in RARE]
        self.common = common[:20] if o["top20"] else common
        self.occ = collections.defaultdict(list)
        for w in self.words:
            for i, u in enumerate(w):
                self.occ[u].append((w, i))

    def score(self, toks, removed=None, partners=None):
        partners = partners or self.common
        removed = removed or {}

        def attested(w):
            return self.count.get(w, 0) - removed.get(w, 0) >= 2

        hits, dele, anyn = {}, 0, 0
        for w, i in toks:
            got = False
            for c in partners:
                if attested(w[:i] + (c,) + w[i + 1:]):
                    hits[c] = hits.get(c, 0) + 1
                    got = True
            anyn += got
            d = w[:i] + w[i + 1:]
            dele += bool(d) and attested(d)
        order = list(hits) if self.o["tie"] == "first_hit" else [c for c in self.common if c in hits]
        ranked = sorted(order, key=lambda c: -hits[c])
        n = len(toks)
        best = ranked[0] if ranked else "-"
        return {"S": hits.get(best, 0) / n, "partner": best, "D": dele / n, "any": anyn / n,
                "top": [[c, hits[c]] for c in ranked[:3]]}

    def controls(self, n, rng, key):
        o = self.o
        slip, mark, lets, letd = [], [], [], []
        named = 0
        for _ in range(DRAWS):
            unit = rng.choice(self.common)
            pick = rng.sample(self.occ[unit], n)
            removed = collections.Counter() if o["plant_leaves_counts"] else collections.Counter(w for w, _ in pick)
            if o["plant_one_position"]:
                toks = [(w[:i] + ("*",) + w[i + 1:], i) for w, i in pick]
            else:
                marked = collections.defaultdict(set)
                for w, i in pick:
                    marked[w].add(i)
                toks = [(tuple("*" if j in marked[w] else u for j, u in enumerate(w)), i) for w, i in pick]
            s = self.score(toks, removed)
            named += s["partner"] == unit
            slip.append(s["S"])
            ws = rng.sample(self.words, n)
            toks = []
            for w in ws:
                i = rng.randrange(len(w) + 1)
                toks.append((w[:i] + ("*",) + w[i:], i))
            removed = collections.Counter() if o["plant_leaves_counts"] else collections.Counter(ws)
            mark.append(self.score(toks, removed)["D"])
            unit = rng.choice(self.common)
            s = self.score(rng.sample(self.occ[unit], n), partners=[p for p in self.common if p != unit])
            lets.append(s["S"])
            letd.append(s["D"])
        return {"named": named / DRAWS,
                "slip": summarize(slip, .05, key + "s", o), "mark": summarize(mark, .05, key + "m", o),
                "letS": summarize(lets, .95, key + "l", o), "letD": summarize(letd, .95, key + "d", o)}


def align(a, b, o):
    if o["align"] == "page":
        ga, gb = collections.defaultdict(list), collections.defaultdict(list)
        for group, lines in ((ga, a), (gb, b)):
            for li, l in enumerate(lines):
                group[l["page"]].append((li, l))
        out = {}
        for page, la in ga.items():
            lb = gb.get(page, [])
            if len(la) == len(lb):
                for (li, x), (_, y) in zip(la, lb):
                    if len(x["words"]) == len(y["words"]):
                        out[li] = y["words"]
        return out
    seen = collections.defaultdict(list)
    for l in b:
        seen[l["page"]].append(l["words"])
    out, k = {}, collections.Counter()
    for li, x in enumerate(a):
        lb = seen.get(x["page"], [])
        j = k[x["page"]]
        k[x["page"]] += 1
        if j < len(lb) and len(lb[j]) == len(x["words"]):
            out[li] = lb[j]
    return out


def recount(o, draws=True, seed="t1476-judge"):
    corpora = {k: Corpus(k, o) for k in FILES}
    res = {}
    for name, c in corpora.items():
        other = corpora["IT" if name == "ZL" else "ZL"]
        aligned = align(c.lines, other.lines, o)
        total = sum(len(w) for w in c.words)
        base = {"wfirst": len(c.words) / total}
        for key, f in (("lfirst", lambda l, k: k == 0), ("llast", lambda l, k: k == len(l["words"]) - 1),
                       ("para", lambda l, k: l["first"])):
            weight = sum((len(w) if o["base"] == "units" else 1) for l in c.lines
                         for k, w in enumerate(l["words"]) if f(l, k))
            base[key] = weight / (total if o["base"] == "units" else len(c.words))
        out = res[name] = {"n_words": len(c.words), "common": c.common, "base": base, "glyphs": {}}
        for g in RARE:
            toks = [(li, wi, i) for li, l in enumerate(c.lines) for wi, w in enumerate(l["words"])
                    for i, u in enumerate(w) if u == g]
            n = len(toks)
            if not n:
                continue
            pairs = [(c.lines[li]["words"][wi], i) for li, wi, i in toks]
            e = out["glyphs"][g] = {"n": n, "words": sorted({"".join(w) for w, _ in pairs})[:8]}
            if n < 10:
                continue
            got = c.score(pairs)
            e.update(got)
            for L in "AB":
                sel = [p for p, t in zip(pairs, toks) if c.lines[t[0]]["lang"] == L]
                e[L] = {"n": len(sel)}
                if len(sel) >= 10:
                    s = c.score(sel)
                    e[L].update(S=s["S"], partner=s["partner"], D=s["D"])
            same = swap = rest = 0
            reps = {}
            for (w, i), (li, wi, _) in zip(pairs, toks):
                if li not in aligned:
                    continue
                v = aligned[li][wi]
                if len(v) == len(w) and v[i] == g:
                    same += 1
                elif len(v) == len(w) and v[:i] == w[:i] and v[i + 1:] == w[i + 1:]:
                    swap += 1
                    reps[v[i]] = reps.get(v[i], 0) + 1
                elif v == w[:i] + w[i + 1:]:
                    swap += 1
                    reps["(none)"] = reps.get("(none)", 0) + 1
                else:
                    rest += 1
            e["align"] = {"aligned": same + swap + rest, "same": same, "swap": swap, "rest": rest,
                          "reps": sorted(reps.items(), key=lambda kv: -kv[1])[:3], "all": reps}
            e["place"] = {
                "wfirst": sum(i == 0 for _, _, i in toks) / n,
                "wlast": sum(i == len(w) - 1 for w, i in pairs) / n,
                "lfirst": sum(wi == 0 for _, wi, _ in toks) / n,
                "llast": sum(wi == len(c.lines[li]["words"]) - 1 for li, wi, _ in toks) / n,
                "para": sum(c.lines[li]["first"] for li, _, _ in toks) / n}
            e["after_e"] = sum(i > 0 and w[i - 1] == "e" for w, i in pairs)
            e["from_braces"] = sum(c.lines[li]["brace"][wi][i] for li, wi, i in toks)
            if draws:
                k = e["control"] = c.controls(n, random.Random("%s %s %s" % (seed, name, g)), name + g)
                k["gate_named"] = k["named"] >= .8
                k["gate_slip"] = k["slip"]["pct"] > k["letS"]["pct"]
                k["gate_mark"] = k["mark"]["pct"] > k["letD"]["pct"]
                k["pass"] = k["gate_named"] and k["gate_slip"] and k["gate_mark"]
                sp, mp, ls, ld = k["slip"]["pct"], k["mark"]["pct"], k["letS"]["pct"], k["letD"]["pct"]
                e["call"] = ("slip of " + got["partner"] if got["S"] >= sp and got["S"] > ls else
                             "extra mark" if got["D"] >= mp and got["D"] > ld else
                             "own sign" if got["S"] <= ls and got["D"] <= ld else "between")
    return res


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


rows = []


def add(name, target, got, tol, deciding, ok, where):
    rows.append([name, target, got, tol, "yes" if deciding else "no", "pass" if ok else "FAIL",
                 "%s:%d" % (REPORT, where)])


def exact(name, target, got, deciding, where):
    add(name, target, got, "exact", deciding, str(target) == str(got), where)


def drawn(name, target, got, se, deciding, where, share=False):
    t, se_t = float(target), se
    if share:
        se = (got * (1 - got) / DRAWS) ** .5
        se_t = se
        if got in (0, 1) or t in (0, 1):
            p = (t * DRAWS + got * DRAWS + 1) / (2 * DRAWS + 2)
            se = se_t = (p * (1 - p) / DRAWS) ** .5
    tol = 4 * (se ** 2 + se_t ** 2) ** .5 + .005
    add(name, target, "%.4f" % got, "%.4f" % tol, deciding, abs(t - got) <= tol + 1e-12, where)


def f2(x):
    return "%.2f" % x


def check(res):
    report = open(REPORT, encoding="utf-8").read().split("\n")
    section = None
    for no, line in enumerate(report, 1):
        if line.startswith("### "):
            section = line[4:].split()[0]
        if line.startswith("Glyphs under"):
            section = "small"
        if line == "Controls: FAIL.":
            exact("control outcome", "FAIL",
                  "pass" if all(e["control"]["pass"] for r in res.values() for e in r["glyphs"].values()
                                if "control" in e) else "FAIL", True, no)
        if line == "Verdict: control-failed.":
            ok = all(e["control"]["pass"] for r in res.values() for e in r["glyphs"].values() if "control" in e)
            exact("verdict", "control-failed", "control-passed" if ok else "control-failed", True, no)
        if not re.match(r"\| (ZL|IT) \|", line):
            continue
        c = cells(line)
        name, g = c[0], c[1].strip("`")
        e = res[name]["glyphs"].get(g, {"n": 0})
        tag = "%s %s " % (name, g)
        if section == "Controls":
            k = e["control"]
            exact(tag + "n", c[2], e["n"], True, no)
            drawn(tag + "slip named", c[3], k["named"], 0, True, no, share=True)
            for col, key, label in ((4, "slip", "slip S*"), (5, "mark", "mark D"),
                                    (6, "letS", "letter S*"), (7, "letD", "letter D")):
                mean, p = re.match(r"([\d.]+) \(([\d.]+)\)", c[col]).groups()
                drawn(tag + label + " mean", mean, k[key]["mean"], k[key]["mean_se"], True, no)
                drawn(tag + label + " pct", p, k[key]["pct"], k[key]["pct_se"], True, no)
            exact(tag + "pass", c[8], "pass" if k["pass"] else "FAIL", True, no)
        elif section == "Voynich":
            exact(tag + "tokens", c[2], e["n"], False, no)
            s, partner = re.match(r"([\d.]+) \(`(\w+)`\)", c[3]).groups()
            exact(tag + "S*", s, f2(e["S"]), False, no)
            exact(tag + "partner", partner, e["partner"], False, no)
            exact(tag + "D", c[4], f2(e["D"]), False, no)
            exact(tag + "any substitute", c[5], f2(e["any"]), False, no)
            exact(tag + "top partners", c[6], ", ".join("%s %d" % tuple(t) for t in e["top"]), False, no)
            ab = []
            for L in "AB":
                x = e[L]
                ab.append("%s %d" % (L, x["n"]) + (": S* %.2f (%s), D %.2f" % (x["S"], x["partner"], x["D"])
                                                   if "S" in x else ""))
            exact(tag + "A/B", c[7], "; ".join(ab), False, no)
            exact(tag + "reading", c[8], e["call"], False, no)
        elif section == "small":
            exact(tag + "tokens", c[2], e["n"], False, no)
            exact(tag + "words", c[3], ", ".join(e.get("words", [])), False, no)
        elif section == "Descriptive:":
            a, p, b = e["align"], e["place"], res[name]["base"]
            n = max(a["aligned"], 1)
            exact(tag + "aligned", c[2], a["aligned"], False, no)
            exact(tag + "same glyph", c[3], f2(a["same"] / n), False, no)
            exact(tag + "swap", c[4], "%s (%s)" % (f2(a["swap"] / n), ", ".join("%s %d" % t for t in a["reps"])),
                  False, no)
            exact(tag + "other", c[5], f2(a["rest"] / n), False, no)
            exact(tag + "word first/last", c[6],
                  "%.2f / %.2f (all glyphs %.2f)" % (p["wfirst"], p["wlast"], b["wfirst"]), False, no)
            exact(tag + "line first/last", c[7],
                  "%.2f / %.2f (%.2f / %.2f)" % (p["lfirst"], p["llast"], b["lfirst"], b["llast"]), False, no)
            exact(tag + "paragraph first line", c[8], "%.2f (%.2f)" % (p["para"], b["para"]), False, no)

    prose(res, report)


def prose(res, report):
    def line(s):
        return next(i for i, x in enumerate(report, 1) if s in x)

    Z, I = res["ZL"]["glyphs"], res["IT"]["glyphs"]
    ctl = [e["control"] for r in res.values() for e in r["glyphs"].values() if "control" in e]
    at = line("The swap test cannot tell")

    def span(label, values, ses, lo, hi, deciding, share=False):
        for end, t, f in (("low", lo, min), ("high", hi, max)):
            i = values.index(f(values))
            drawn("%s %s" % (label, end), t, values[i], ses[i], deciding, at, share=share)

    for label, key, stat, lo, hi in (("F457 real glyph substitute", "letS", "mean", ".56", ".60"),
                                     ("letter S* 95th pct", "letS", "pct", ".81", "1.00"),
                                     ("slip S* 5th pct", "slip", "pct", ".40", ".54")):
        span(label, [k[key][stat] for k in ctl], [k[key][stat + "_se"] for k in ctl], lo, hi, True)
    span("F457 planted slip named", [k["named"] for k in ctl], [0] * len(ctl), ".57", ".71", True, share=True)
    exact("F457 cells", 10, len(ctl), True, at)
    exact("F457 cells failing", 10, sum(not k["pass"] for k in ctl), True, at)
    exact("cells failing the named bar", 10, sum(not k["gate_named"] for k in ctl), True, at)
    exact("cells with mark 5th pct inside letter D range", 10, sum(not k["gate_mark"] for k in ctl), True, at)

    at = line("is a line-end glyph")
    lo, hi = sorted([Z["g"]["place"]["wlast"], I["g"]["place"]["wlast"]])
    exact("g word-final range", "91-95", "%.0f-%.0f" % (100 * lo, 100 * hi), False, at)
    exact("g in line-last word ZL, IT", "80, 80",
          "%.0f, %.0f" % (100 * Z["g"]["place"]["llast"], 100 * I["g"]["place"]["llast"]), False, at)
    words = sorted(res[n]["n_lines"] / res[n]["n_words"] for n in res)
    exact("all words that are line-last", "11-12", "%.0f-%.0f" % (100 * words[0], 100 * words[1]), False, at)
    exact("g read as m, of aligned", "25 of 69",
          "%d of %d" % (Z["g"]["align"]["all"].get("m", 0), Z["g"]["align"]["aligned"]), False, at)
    exact("g agrees", 33, Z["g"]["align"]["same"], False, at)
    at = line("ends its word every time")
    exact("b word-final of tokens", "%d" % Z["b"]["n"],
          "%d" % round(Z["b"]["place"]["wlast"] * Z["b"]["n"]), False, at)
    exact("b after e of tokens", Z["b"]["n"], Z["b"]["after_e"], False, at)
    exact("b in IT2a", 0, I.get("b", {"n": 0})["n"], False, at)
    exact("b read as n, of aligned", "5 of 9",
          "%d of %d" % (Z["b"]["align"]["all"].get("n", 0), Z["b"]["align"]["aligned"]), False, at)
    at = line("is Currier B only")
    exact("x tokens in A (ZL, IT)", "0, 0", "%d, %d" % (Z["x"]["A"]["n"], I["x"]["A"]["n"]), False, at)
    exact("x tokens ZL, IT", "19, 25", "%d, %d" % (Z["x"]["n"], I["x"]["n"]), False, at)
    share = sorted(e["x"]["align"]["same"] / e["x"]["align"]["aligned"] for e in (Z, I))
    exact("x same spot range", "69-82", "%.0f-%.0f" % (100 * share[0], 100 * share[1]), False, at)
    at = line("Lone `c` is word-first")
    share = sorted(e["c"]["place"]["wfirst"] for e in (Z, I))
    exact("lone c word-first range", "46-54", "%.0f-%.0f" % (100 * share[0], 100 * share[1]), False, at)
    for g in "ch":
        add("ZL lone %s from brace ligatures, more than half" % g, "> %d" % (Z[g]["n"] // 2), Z[g]["from_braces"],
            "exact", False, Z[g]["from_braces"] > Z[g]["n"] / 2, at)


def full(o, **kw):
    res = recount(o, **kw)
    for name in res:
        res[name]["n_lines"] = len(load(DL + "/" + FILES[name], o))
    return res


def flat(r):
    out = {}
    for name, x in r.items():
        for g, e in x["glyphs"].items():
            tag = "%s %s " % (name, g)
            out[tag + "n"] = e["n"]
            if "S" in e:
                out[tag + "S*"] = "%.2f %s" % (e["S"], e["partner"])
                out[tag + "D"] = f2(e["D"])
                out[tag + "aligned"] = e["align"]["aligned"]
                out[tag + "same"] = e["align"]["same"]
            if "control" in e:
                k = e["control"]
                out[tag + "named"] = f2(k["named"])
                for key in ("slip", "mark", "letS", "letD"):
                    out[tag + key] = "%.2f %.2f" % (k[key]["mean"], k[key]["pct"])
                out[tag + "pass"] = k["pass"]
        for key, v in x["base"].items():
            out[name + " baseline " + key] = f2(v)
    return out


def main():
    res = full(REVIEWED)
    json.dump(res, open(OUT + "/judge.json", "w"), indent=1, sort_keys=True)
    check(res)
    with open(OUT + "/checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T419", "recount", "tolerance", "deciding", "pass", "where"])
        w.writerows(rows)


    VARIANTS = [("all pages kept", "ab_pages_only", False), ("comma joins words", "comma_breaks", False),
                ("planting leaves counts", "plant_leaves_counts", True), ("percentile at floor(qN)", "pct", "floor"),
                ("all common units", "top20", False), ("ties by unit frequency", "tie", "frequency"),
                ("co-planted positions share the new sign", "plant_one_position", False),
                ("pages aligned line by line without the line-count test", "align", "line"),
                ("baselines per word", "base", "words")]
    base = flat(res)
    with open(OUT + "/variants.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "values_changed", "n_changed", "control_cells_passing", "examples"])
        for label, key, value in VARIANTS:
            alt = flat(full(dict(REVIEWED, **{key: value})))
            diff = [k for k in base if base[k] != alt.get(k)]
            w.writerow([label, len(diff), sum(k.endswith(" n") for k in diff),
                        sum(v is True for k, v in alt.items() if k.endswith(" pass")),
                        "; ".join("%s %s -> %s" % (k, base[k], alt.get(k)) for k in diff[:4])])
    fails = [r for r in rows if r[5] == "FAIL"]
    print(len(rows), "checks,", sum(r[4] == "yes" for r in rows), "deciding,", len(fails), "failing")
    for r in fails:
        print(r)


if __name__ == "__main__":
    main()
