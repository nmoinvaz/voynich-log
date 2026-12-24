"""T1704 blind recount of T1653. Usage: t1704_recount.py <repo> <outdir>"""
import bisect
import csv
import json
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

repo, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
GC = json.loads((repo / "results/t442/t442b_tables.json").read_text())["GC"]
UNIT = re.compile(r"@\d+;|.")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
DRAWS, PLANT, COPIES, CALIB = 10000, 0.035, 20, 200


def load(name, v101):
    lines, lang = [], None
    for raw in (repo / "dl/ivtff" / name).read_text(encoding="latin-1").splitlines():
        head = re.match(r"<([^<>.,]+)>\s*(<!.*>)?\s*$", raw)
        if head:
            m = re.search(r"\$L=(\w)", raw)
            lang = m.group(1) if m else "-"
            continue
        loc = re.match(r"<[^<>,]+\.\d+[a-z]?,(.)([^;>]*)[^>]*>\s*(.*)$", raw)
        if not loc or loc.group(1) not in "@+" or not loc.group(2).startswith("P"):
            continue
        text = loc.group(3).replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}']", "", text)
        words = []
        for word in re.split(r"[.,\s]+", text):
            if not word or "?" in word or "!" in word:
                continue
            if v101:
                word = "".join(GC.get(u, "?") for u in UNIT.findall(word))
                if "?" in word:
                    continue
            words.append(word)
        if len(words) >= 4:
            lines.append((lang, words))
    return lines


def twins_of(count):
    have = {w for w, n in count.items() if n >= 30}
    found = {"e": set(), "i": set()}
    for long in have:
        for k, glyph in enumerate(long):
            if glyph in found and glyph in (long[k - 1:k] + long[k + 1:k + 2]):
                short = long[:k] + long[k + 1:]
                if short in have:
                    found[glyph].add((long, short))
    return {g: sorted(v) for g, v in found.items()}


class Corpus:
    def __init__(self, name, v101):
        self.lines = load(name, v101)
        self.mid = [(lang, w[1:-1], len(w) - 1) for lang, w in self.lines]
        self.count = Counter(w for _, words, _ in self.mid for w in words)
        self.tokens = sum(self.count.values())
        self.twins = twins_of(self.count)
        self.pairs = self.twins["e"] + self.twins["i"]

    def sides(self, pairs, group=None):
        total, n = Counter(), Counter()
        for lang, words, span in self.mid:
            if group is None or lang == group:
                for k, w in enumerate(words, 1):
                    total[w] += k / span
                    n[w] += 1
        return total, n, [(a, b) for a, b in pairs if n[a] and n[b]]

    def stat(self, pairs, group=None):
        total, n, used = self.sides(pairs, group)
        weight = sum(n[a] + n[b] for a, b in used)
        d = sum((n[a] + n[b]) * (total[a] / n[a] - total[b] / n[b]) for a, b in used) / weight
        coef = Counter()
        for a, b in used:
            coef[a] += (n[a] + n[b]) / weight / n[a]
            coef[b] -= (n[a] + n[b]) / weight / n[b]
        longer = sum((n[a] + n[b]) * total[a] / n[a] for a, b in used) / weight
        shorter = sum((n[a] + n[b]) * total[b] / n[b] for a, b in used) / weight
        return {"D": d, "longer": longer, "shorter": shorter, "twins": len(used),
                "ahead": sum(total[a] / n[a] > total[b] / n[b] for a, b in used)}, dict(coef)

    def stratified(self, pairs, group=None):
        longs, shorts = {a for a, _ in pairs}, {b for _, b in pairs}
        cells = {}
        for lang, words, span in self.mid:
            if group is None or lang == group:
                for k, w in enumerate(words, 1):
                    for side, members in enumerate((longs, shorts)):
                        if w in members:
                            cells.setdefault(len(GLYPH.findall(w)), ([], []))[side].append(k / span)
        both = [(a, b) for a, b in cells.values() if a and b]
        return (sum((len(a) + len(b)) * (sum(a) / len(a) - sum(b) / len(b)) for a, b in both)
                / sum(len(a) + len(b) for a, b in both))

    def nulls(self, stats, seed):
        """stats: name -> (group, coefficient by type)"""
        names = list(stats)
        tracked = {w for _, c in stats.values() for w in c}
        plan = []
        for lang, words, span in self.mid:
            here = [w for w in words if w in tracked]
            if here:
                tables = []
                for i, name in enumerate(names):
                    group, coef = stats[name]
                    if group is None or group == lang:
                        rows = [(t, coef[w] / span) for t, w in enumerate(here) if w in coef]
                        if rows:
                            tables.append((i, rows))
                plan.append((range(1, len(words) + 1), len(here), tables))
        rng = random.Random(seed)
        sample = rng.sample
        values = [[0.0] * DRAWS for _ in names]
        for d in range(DRAWS):
            acc = [0.0] * len(names)
            for places, k, tables in plan:
                at = sample(places, k)
                for i, rows in tables:
                    for t, c in rows:
                        acc[i] += at[t] * c
            for i, v in enumerate(acc):
                values[i][d] = v
        return {name: values[i] for i, name in enumerate(names)}


def two_sided(absnull, d):
    return (1 + len(absnull) - bisect.bisect_left(absnull, abs(d) - 1e-12)) / (len(absnull) + 1)


class Plant:
    def __init__(self, corpus):
        self.c = corpus
        self.family = {a for a, _ in corpus.pairs}
        assert len(self.family) == len(corpus.pairs)

    def shuffled(self, seed):
        rng = random.Random(seed)
        copy = []
        for _, words, span in self.c.mid:
            words = words[:]
            rng.shuffle(words)
            copy.append((words, span))
        draws = [(rng.random(), rng.random())
                 for words, _ in copy for w in words if w in self.family]
        return copy, draws

    def move(self, copy, draws, p):
        family, it = self.family, iter(draws)
        moved = []
        for words, span in copy:
            if not family.isdisjoint(words):
                words = words[:]
                for i in range(len(words) - 1, -1, -1):
                    w = words[i]
                    if w in family:
                        u, v = next(it)
                        if u < p[w]:
                            open_ = [j for j in range(i + 1, len(words)) if words[j] not in family]
                            if open_:
                                j = open_[int(v * len(open_))]
                                words[i], words[j] = words[j], w
            moved.append((words, span))
        assert next(it, None) is None
        return moved

    def means(self, copy):
        wanted = {w for pair in self.c.pairs for w in pair}
        total = dict.fromkeys(wanted, 0.0)
        for words, span in copy:
            for k, w in enumerate(words, 1):
                if w in wanted:
                    total[w] += k / span
        return {w: total[w] / self.c.count[w] for w in wanted}

    def twin_d(self, copies, p):
        acc = {a: 0.0 for a, _ in self.c.pairs}
        for copy, draws in copies:
            m = self.means(self.move(copy, draws, p) if p else copy)
            for a, b in self.c.pairs:
                acc[a] += (m[a] - m[b]) / len(copies)
        return acc

    def calibrate(self):
        copies = [self.shuffled(f"1704:calibrate:{k}") for k in range(CALIB)]
        base = self.twin_d(copies, None)

        def bisection(forms, fixed):
            lo, hi = dict.fromkeys(forms, 0.0), dict.fromkeys(forms, 1.0)
            for _ in range(20):
                p = dict(fixed)
                p.update({w: (lo[w] + hi[w]) / 2 for w in forms})
                got = self.twin_d(copies, p)
                for w in forms:
                    (lo if got[w] - base[w] < PLANT else hi)[w] = p[w]
            p = dict(fixed)
            p.update({w: (lo[w] + hi[w]) / 2 for w in forms})
            return p

        first = bisection(sorted(self.family), {})
        final = bisection(["aiiin"], {w: v for w, v in first.items() if w != "aiiin"})
        rises = {name: {w: d - base[w] for w, d in self.twin_d(copies, p).items()}
                 for name, p in (("all_at_once", first), ("aiiin_last", final))}
        return {"all_at_once": first, "aiiin_last": final}, rises


def pooled_of(corpus, means):
    n = corpus.count
    weight = sum(n[a] + n[b] for a, b in corpus.pairs)
    return sum((n[a] + n[b]) * (means[a] - means[b]) for a, b in corpus.pairs) / weight


result = {}
for label, name, v101, seed in (("GC2a", "GC2a-n.txt", True, "1704:null:GC"),
                                ("IT2a", "IT2a-n.txt", False, "1704:null:IT")):
    c = Corpus(name, v101)
    stats, observed = {}, {}
    for key, pairs in (("pooled", c.pairs), ("e", c.twins["e"]), ("i", c.twins["i"])):
        observed[key], coef = c.stat(pairs)
        observed[key]["stratified"] = c.stratified(pairs)
        stats[key] = (None, coef)
    for group in "AB-":
        key = "lang" + group
        observed[key], coef = c.stat(c.pairs, group)
        observed[key]["stratified"] = c.stratified(c.sides(c.pairs, group)[2], group)
        stats[key] = (group, coef)
    null = c.nulls(stats, seed)
    for key, values in null.items():
        absnull = sorted(map(abs, values))
        observed[key]["p"] = two_sided(absnull, observed[key]["D"])
        observed[key]["null_sd"] = statistics.pstdev(values)
    pooled = sorted(map(abs, null["pooled"]))
    entry = {"lines": len(c.lines), "mid_tokens": c.tokens,
             "twins": {g: [[a, b, c.count[a], c.count[b]] for a, b in v]
                       for g, v in c.twins.items()},
             "observed": observed}
    if label == "GC2a":
        fails = [v for v in pooled if two_sided(pooled, v) >= 0.01]
        entry["null_mean"] = statistics.fmean(null["pooled"])
        entry["largest_failing"] = max(fails)
        entry["forecast"] = sum(v + PLANT > 0 and two_sided(pooled, v + PLANT) < 0.01
                                for v in null["pooled"]) / DRAWS
        plant = Plant(c)
        probs, rises = plant.calibrate()
        entry["probabilities"], entry["calibration_rise"] = probs, rises
        entry["control"] = {}
        for reading, p in probs.items():
            rows = []
            for k in range(COPIES):
                copy, draws = plant.shuffled(f"1704:planted:{k}")
                d = pooled_of(c, plant.means(plant.move(copy, draws, p)))
                rows.append({"D": d, "p": two_sided(pooled, d)})
            ds = [r["D"] for r in rows]
            entry["control"][reading] = {
                "passes": sum(r["p"] < 0.01 and r["D"] > 0 for r in rows),
                "mean_D": statistics.fmean(ds), "sd_D": statistics.stdev(ds),
                "min_D": min(ds), "max_D": max(ds),
                "max_p": max(r["p"] for r in rows), "copies": rows}
    result[label] = entry

(out / "blind.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")

g, it = result["GC2a"], result["IT2a"]
ob, ctl = g["observed"], g["control"]["aiiin_last"]
rows = []


def add(n, name, target, mine, tol, digits):
    rows.append([n, name, target, f"{mine:.{digits}f}" if digits else mine, f"{tol:.5f}",
                 "pass" if abs(float(mine) - float(target)) <= tol + 1e-9 else "fail"])


def exact(n, name, target, mine, digits):
    shown = f"{mine:.{digits}f}"
    rows.append([n, name, target, shown, "exact",
                 "pass" if float(shown) == float(target) else "fail"])


exact(1, "GC2a lines", "3840", g["lines"], 0)
exact(2, "GC2a mid-line tokens", "27284", g["mid_tokens"], 0)
T1639 = {
    "e": "cheedy chedy 57 479,cheey chey 177 329,keedy kedy 60 50,okeedy okedy 88 105,"
         "okeey okey 133 47,oteedy otedy 85 126,oteey otey 98 41,qokeedy qokedy 263 231,"
         "qokeey qokey 255 86,qoteedy qotedy 61 84,sheedy shedy 83 407,sheey shey 139 268",
    "i": "aiiin aiin 52 612,aiin ain 612 157,aiir air 30 83,daiin dain 506 135,kaiin kain 83 64,"
         "okaiin okain 164 115,otaiin otain 124 85,qokaiin qokain 197 228,qotaiin qotain 67 56"}
for n, cls in ((3, "e"), (4, "i")):
    mine = sorted(" ".join(map(str, t)) for t in g["twins"][cls])
    target = sorted(T1639[cls].split(","))
    rows.append([n, f"{cls} twins (pairs and tokens)", len(target), len(mine), "exact",
                 "pass" if mine == target else "fail"])
exact(5, "GC2a pooled D", "+.0065", ob["pooled"]["D"], 4)
exact(6, "GC2a e D", "-.0011", ob["e"]["D"], 4)
exact(7, "GC2a i D", "+.0150", ob["i"]["D"], 4)
exact(8, "IT2a pooled D", "-.0002", it["observed"]["pooled"]["D"], 4)


def se(p, n):
    return (p * (1 - p) / n) ** 0.5


p, q = 0.3745, ob["pooled"]["p"]
add(9, "GC2a pooled p", ".3745", q, 4 * (se(p, DRAWS) ** 2 + se(q, DRAWS) ** 2) ** .5 + .00005, 4)
p, q = 0.9847, g["forecast"]
add(10, "forecast share", ".9847", q, 4 * (se(p, DRAWS) ** 2 + se(q, DRAWS) ** 2) ** .5 + .00005, 4)
pbar = (20 + ctl["passes"] + 1) / (2 * COPIES + 2)
add(11, "planted copies passing", "20", ctl["passes"],
    COPIES * 4 * 2 ** .5 * se(pbar, COPIES) + .5, 0)
add(12, "planted mean D", "+.0349", ctl["mean_D"],
    4 * (.0071 ** 2 / COPIES + ctl["sd_D"] ** 2 / COPIES) ** .5 + .00005, 4)

with (out / "blind.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["row", "value", "target", "mine", "tolerance", "result"])
    w.writerows(rows)
for row in rows:
    print(*row, sep=" | ")
