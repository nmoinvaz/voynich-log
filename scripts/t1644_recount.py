"""T1644: recount of T1633 from its documents. usage: t1644_recount.py DL OUT"""
import collections
import ctypes
import json
import math
import os
import random
import re
import sys
from fractions import Fraction

FILES = ("GC2a", "IT2a")
SHUFFLES = 10000
LEFT_OUT = {("ch", "sh"), ("k", "t"), ("ckh", "cth")}
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
LOCUS = re.compile(r"^<([^<>.]+)\.[^<>,]+,([^<>]{3})>\s*(.*)$")
BAR_STROKES = {"ch": 3, "sh": 4, "k": 3, "ckh": 6, "cth": 7, "a": 2, "o": 2, "d": 2, "l": 2, "r": 2,
               "y": 2, "e": 1}
BENCHED = {"ch", "sh", "k", "ckh", "cth"}


def below_normal():
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise OSError("priority not set")


def units(word):
    return tuple(UNIT.findall(word))


def render(word, table):
    """EVA rendering of a v101 word, or None when a unit has no reading."""
    if "?" in word or "!" in word:
        return None
    out = "".join(table.get(u, "?") for u in re.findall(r"@\d+;|.", word))
    return None if "?" in out else out


def load(path, table):
    lines = []
    with open(path, encoding="utf-8", errors="strict") as handle:
        for raw in handle:
            found = LOCUS.match(raw.rstrip("\r\n"))
            if not found:
                continue
            kind, text = found.group(2), found.group(3)
            if kind[0] not in "@+" or kind[1] != "P":
                continue
            text = text.replace("<->", ".").replace("<~>", ".")
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            text = re.sub(r"[{}'\s]", "", text)
            words = [w for w in re.split(r"[.,]", text) if w]
            if table is None:
                words = [w for w in words if "?" not in w and "!" not in w]
            else:
                words = [r for r in (render(w, table) for w in words) if r]
            if len(words) >= 4:
                lines.append(words)
    return lines


def twin_classes(counts):
    types = sorted(w for w, n in counts.items() if n >= 30)
    split = {w: units(w) for w in types}
    by_hole = collections.defaultdict(list)
    for w in types:
        u = split[w]
        for i in range(len(u)):
            by_hole[(len(u), i, u[:i] + u[i + 1:])].append((u[i], w))
    classes = collections.defaultdict(list)
    for key in sorted(by_hole):
        group = sorted(by_hole[key])
        for i, (x, wx) in enumerate(group):
            for y, wy in group[i + 1:]:
                if x != y and (x, y) not in LEFT_OUT:
                    classes[(x, y)].append((wx, wy, counts[wx], counts[wy]))
    return {"%s/%s" % k: sorted(v) for k, v in sorted(classes.items())}


class Text:
    def __init__(self, lines):
        self.lines = lines
        self.counts = collections.Counter(w for line in lines for w in line[1:-1])
        self.all_classes = twin_classes(self.counts)
        self.names = [c for c, p in self.all_classes.items() if len(p) >= 5]
        self.pairs = [self.all_classes[c] for c in self.names]
        self.weights = []
        vocab = {}
        for pairs in self.pairs:
            total = sum(nx + ny for _, _, nx, ny in pairs)
            weight = collections.defaultdict(Fraction)
            for wx, wy, nx, ny in pairs:
                weight[wx] += Fraction(nx + ny, total * nx)
                weight[wy] -= Fraction(nx + ny, total * ny)
            self.weights.append(weight)
            for w in weight:
                vocab.setdefault(w, len(vocab))
        self.vocab = vocab
        self.words = sorted(vocab, key=vocab.get)
        self.coef = [[(vocab[w], float(a)) for w, a in sorted(weight.items())] for weight in self.weights]
        self.mids = [[vocab.get(w, -1) for w in line[1:-1]] for line in lines]
        self.pos = [[j / (len(line) - 1) for j in range(1, len(line) - 1)] for line in lines]

    def sums(self, mids):
        total = [0.0] * len(self.vocab)
        for words, pos in zip(mids, self.pos):
            for w, r in zip(words, pos):
                if w >= 0:
                    total[w] += r
        return total

    def d_from(self, total):
        return [sum(a * total[w] for w, a in coef) for coef in self.coef]

    def exact_d(self):
        total = collections.defaultdict(Fraction)
        for line in self.lines:
            for j in range(1, len(line) - 1):
                if line[j] in self.vocab:
                    total[line[j]] += Fraction(j, len(line) - 1)
        return [sum(a * total[w] for w, a in weight.items()) for weight in self.weights]

    def exact_cov(self):
        k = len(self.names)
        table = [[0.0] * k for _ in range(len(self.vocab))]
        for c, coef in enumerate(self.coef):
            for w, a in coef:
                table[w][c] = a
        cov = [[0.0] * k for _ in range(k)]
        zero = [0.0] * k
        for words, pos in zip(self.mids, self.pos):
            m = len(words)
            if m < 2:
                continue
            rows = [table[w] if w >= 0 else zero for w in words]
            mean = [sum(col) / m for col in zip(*rows)]
            dev = [[v - mu for v, mu in zip(row, mean)] for row in rows]
            rbar = sum(pos) / m
            factor = sum((r - rbar) ** 2 for r in pos) / (m - 1)
            cols = list(zip(*dev))
            for c in range(k):
                for d in range(c, k):
                    cov[c][d] += factor * sum(x * y for x, y in zip(cols[c], cols[d]))
        for c in range(k):
            for d in range(c):
                cov[c][d] = cov[d][c]
        return cov

    def stratified(self, pairs):
        a = {p[0] for p in pairs}
        b = {p[1] for p in pairs}
        cells = collections.defaultdict(lambda: [0.0, 0, 0.0, 0])
        for line in self.lines:
            for j in range(1, len(line) - 1):
                w = line[j]
                for side, group in ((0, a), (2, b)):
                    if w in group:
                        cell = cells[len(units(w))]
                        cell[side] += j / (len(line) - 1)
                        cell[side + 1] += 1
        num = den = 0.0
        for length in sorted(cells):
            sa, na, sb, nb = cells[length]
            if na and nb:
                num += (sa / na - sb / nb) * (na + nb)
                den += na + nb
        return num / den


def null(text, seed):
    rng = random.Random(seed)
    draws = []
    for _ in range(SHUFFLES):
        total = [0.0] * len(text.vocab)
        for words, pos in zip(text.mids, text.pos):
            moved = words[:]
            rng.shuffle(moved)
            for w, r in zip(moved, pos):
                if w >= 0:
                    total[w] += r
        draws.append(text.d_from(total))
    return draws


def quantile(values, q):
    return values[math.ceil(q * len(values)) - 1]


def q_of(d, sd, subset):
    return sum((d[c] / sd[c]) ** 2 for c in subset)


def judge(draws, d, sd, subset):
    obs = q_of(d, sd, subset)
    qs = sorted(q_of(row, sd, subset) for row in draws)
    hits = sum(1 for q in qs if q >= obs)
    return {"q": obs, "hits": hits, "p": (1 + hits) / (1 + len(qs)), "mean": sum(qs) / len(qs),
            "q95": quantile(qs, 0.95), "q99": quantile(qs, 0.99), "max": qs[-1]}


def score(text, seed):
    draws = null(text, seed)
    k = len(text.names)
    n = len(draws)
    cols = list(zip(*draws))
    mean = [sum(c) / n for c in cols]
    dev = [[v - mu for v in col] for col, mu in zip(cols, mean)]
    sd = [math.sqrt(sum(v * v for v in col) / n) for col in dev]
    rho = [[sum(x * y for x, y in zip(dev[c], dev[d])) / (n * sd[c] * sd[d]) for d in range(k)]
           for c in range(k)]
    exact = text.exact_d()
    d = [float(v) for v in exact]
    cov = text.exact_cov()
    z = [d[c] / sd[c] for c in range(k)]

    def q_se(subset):
        return math.sqrt(2 * sum((z[a] * z[b] * rho[a][b]) ** 2 for a in subset for b in subset) / n)

    every = list(range(k))
    split = {"benched": [c for c in every if set(text.names[c].split("/")) & BENCHED]}
    split["free"] = [c for c in every if c not in split["benched"]]
    out = {"lines": len(text.lines), "mid_tokens": sum(text.counts.values()),
           "classes_with_twins": len(text.all_classes), "names": text.names,
           "pairs": dict(zip(text.names, text.pairs)), "all": judge(draws, d, sd, every)}
    out["all"]["se"] = q_se(every)
    out["split"] = {}
    for name in sorted(split):
        out["split"][name] = judge(draws, d, sd, split[name])
        out["split"][name].update(se=q_se(split[name]), classes=[text.names[c] for c in split[name]])
    rows = []
    fewer_right = differ = 0
    for c, name in enumerate(text.names):
        x, y = name.split("/")
        right, left = (x, y) if exact[c] > 0 else (y, x)
        if BAR_STROKES[x] != BAR_STROKES[y]:
            differ += 1
            fewer_right += BAR_STROKES[right] < BAR_STROKES[left]
        sd_exact = math.sqrt(cov[c][c])
        rows.append({"class": name, "twins": len(text.pairs[c]), "d": d[c], "sd": sd[c], "z": z[c],
                     "sd_exact": sd_exact, "z_exact": d[c] / sd_exact,
                     "share": z[c] ** 2 / out["all"]["q"], "right": right,
                     "p_without": judge(draws, d, sd, [i for i in every if i != c])["p"],
                     "stratified": text.stratified(text.pairs[c])})
    out["rows"] = rows
    out["fewer_strokes_right"] = [fewer_right, differ]
    out["q_exact_sd"] = sum(r["z_exact"] ** 2 for r in rows)
    return out, draws, sd


def shuffled_copy(text, seed):
    rng = random.Random(seed)
    mids = []
    for words in text.mids:
        moved = words[:]
        rng.shuffle(moved)
        mids.append(moved)
    return mids, rng


class Copies:
    """Shuffled copies with one (u, v) draw per family token, so every p sees the same draws."""

    def __init__(self, text, label, count):
        self.text = text
        self.families = []
        for pairs in text.pairs:
            family = {p[0] for p in pairs} - {p[1] for p in pairs}
            self.families.append({text.vocab[w] for w in family})
        self.coef = [dict(c) for c in text.coef]
        self.items = []
        for i in range(count):
            mids, rng = shuffled_copy(text, "1633:%s:%d" % (label, i))
            signs = [1 if rng.random() < 0.5 else -1 for _ in text.names]
            draws = [[(rng.random(), rng.random()) for _ in range(sum(
                1 for words in mids for w in words if w in family))] for family in self.families]
            self.items.append((mids, signs, draws, text.d_from(text.sums(mids))))

    def plant(self, mids, c, p, sign, draws):
        """Move family words of class c toward one end; mids is changed in place."""
        family = self.families[c]
        feed = iter(draws)
        for n, words in enumerate(mids):
            if not any(w in family for w in words):
                continue
            order = range(len(words) - 1, -1, -1) if sign > 0 else range(len(words))
            done = 0
            copied = False
            for j in order:
                if words[j] not in family:
                    continue
                done += 1
                u, v = next(feed)
                if u >= p:
                    continue
                span = range(j + 1, len(words)) if sign > 0 else range(j)
                free = [i for i in span if words[i] not in family]
                if free:
                    if not copied:
                        words = mids[n] = words[:]
                        copied = True
                    i = free[int(v * len(free))]
                    words[i], words[j] = words[j], words[i]

    def planted_d(self, item, ps, signs, only=None):
        mids, _, draws, _ = item
        work = mids[:]
        for c in range(len(ps)) if only is None else (only,):
            self.plant(work, c, ps[c], signs[c], draws[c])
        return self.text.d_from(self.text.sums(work))

    def single(self, c, p):
        """Mean D of class c over the copies with only c planted forward."""
        family, coef = self.families[c], self.coef[c]
        total = 0.0
        for n, (mids, _, draws, base) in enumerate(self.items):
            if c not in self.hits[n]:
                self.hits[n][c] = [(words, pos) for words, pos in zip(mids, self.text.pos)
                                   if any(w in family for w in words)]
            d = base[c]
            feed = iter(draws[c])
            for words, pos in self.hits[n][c]:
                work = words[:]
                for j in range(len(work) - 1, -1, -1):
                    w = work[j]
                    if w not in family:
                        continue
                    u, v = next(feed)
                    if u >= p:
                        continue
                    free = [i for i in range(j + 1, len(work)) if work[i] not in family]
                    if free:
                        i = free[int(v * len(free))]
                        other = work[i]
                        d += (coef.get(w, 0.0) - coef.get(other, 0.0)) * (pos[i] - pos[j])
                        work[i], work[j] = w, other
            total += d
        return total / len(self.items)


def control(text, draws, sd):
    k = len(text.names)
    cal = Copies(text, "cal", 200)
    cal.hits = [{} for _ in cal.items]
    single = []
    for c in range(k):
        low, high = 0.0, 1.0
        for _ in range(20):
            mid = (low + high) / 2
            if cal.single(c, mid) < 0.03:
                low = mid
            else:
                high = mid
        single.append((low + high) / 2)

    def achieved(ps):
        total = [0.0] * k
        for item in cal.items:
            d = cal.planted_d(item, ps, item[1])
            for c in range(k):
                total[c] += item[1][c] * d[c]
        return [t / len(cal.items) for t in total]

    joint = single[:]
    for _ in range(6):
        got = achieved(joint)
        joint = [min(1.0, p * 0.03 / a) for p, a in zip(joint, got)]
    out = {"p_single": single, "p_joint": joint, "achieved_cal": achieved(joint)}
    qs_null = [q_of(row, sd, range(k)) for row in draws]

    def arm(label, ps):
        copies = Copies(text, label, 20)
        rows = []
        signed = [0.0] * k
        for item in copies.items:
            d = item[3] if ps is None else copies.planted_d(item, ps, item[1])
            q = q_of(d, sd, range(k))
            hits = sum(1 for v in qs_null if v >= q)
            rows.append({"q": q, "hits": hits, "pass": (1 + hits) * 100 < 1 + len(qs_null)})
            for c in range(k):
                signed[c] += item[1][c] * d[c] / 20
        qs = sorted(r["q"] for r in rows)
        return {"passes": sum(r["pass"] for r in rows), "low": qs[0], "median": (qs[9] + qs[10]) / 2,
                "high": qs[-1], "signed": signed, "copies": rows}

    out["planted"] = arm("planted", joint)
    out["unplanted"] = arm("unplanted", None)
    out["planted_single_p"] = arm("single", single)
    out["gate"] = out["planted"]["passes"] >= 18 and out["unplanted"]["passes"] <= 1
    return out


def main():
    below_normal()
    dl, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    with open("results/t442/t442b_tables.json", encoding="utf-8") as handle:
        table = json.load(handle)["GC"]
    result = {}
    for name in FILES:
        text = Text(load(os.path.join(dl, "ivtff", name + "-n.txt"), table if name == "GC2a" else None))
        print(name, "lines", len(text.lines), "classes", " ".join(text.names), flush=True)
        scored, draws, sd = score(text, 1633)
        result[name] = scored
        print(name, "Q", round(scored["all"]["q"], 2), "p", scored["all"]["p"], flush=True)
        if name == "GC2a":
            result["control"] = control(text, draws, sd)
            print("planted", result["control"]["planted"]["passes"], "unplanted",
                  result["control"]["unplanted"]["passes"], flush=True)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "counts.json"), "w", encoding="utf-8", newline="\n") as handle:
        json.dump(result, handle, indent=1, sort_keys=True)
        handle.write("\n")


if __name__ == "__main__":
    main()
