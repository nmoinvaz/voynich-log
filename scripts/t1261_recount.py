"""Recount of T622: B one-offs by insertion score and their same-page excess."""
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict

READINGS = (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|.")
# Steps T622's plan leaves open: False is the blind reading, True the reviewed code's.
STEPS = ("unreadable_dropped", "intrusion_tilde_joins", "locus_at_opens_paragraph",
         "lettered_pages_only", "crossfit_log_ratio", "plant_types_two_glyphs")
REVIEWED = set()
FOLD = {"of": lambda par: par % 2}


def load(path):
    """B paragraph lines as dicts; a word of None is unreadable."""
    lines, meta, page, par, seen = [], {}, None, -1, None
    with open(path, encoding="latin-1") as fh:
        for raw in fh:
            raw = raw.rstrip("\n")
            head = re.match(r"<(f\w+)>\s*(.*)", raw)
            if head:
                page = head.group(1)
                meta = dict(re.findall(r"\$(\w)=(\w)", head.group(2)))
                continue
            loc = re.match(r"<(f\w+)\.\w+,(.)(\w)\w?>\s*(.*)", raw)
            if not loc or loc.group(3) != "P" or meta.get("L") != "B":
                continue
            if "lettered_pages_only" in REVIEWED and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            text = loc.group(4)
            first = "<%>" in text or ("locus_at_opens_paragraph" in REVIEWED and loc.group(2) == "@")
            text = text.replace("<->", ".")
            if "intrusion_tilde_joins" not in REVIEWED:
                text = text.replace("<~>", ".")
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            if "unreadable_dropped" in REVIEWED:
                text = re.sub(r"[{}]", "", text)
                words = [w for w in re.split(r"[.,]", text) if re.fullmatch("[a-z]+", w)]
            else:
                text = re.sub(r"[{}'\s]", "", text)
                text = re.sub(r"@\d+;", "?", text)
                words = [None if "?" in w else w for w in re.split(r"[.,]", text) if w]
            if not words:
                continue
            if first or page != seen:
                par, first, seen = par + 1, True, page
            lines.append({"page": page, "sec": meta.get("I"), "first": first, "par": par,
                          "words": words})
    return lines


def glyphs(word):
    return GLYPH.findall(word)


def scorer(lines):
    pairs, left, alphabet = Counter(), Counter(), set()
    for line in lines:
        for a, b in zip(line["words"], line["words"][1:]):
            if a and b:
                x, y = glyphs(a)[-1], glyphs(b)[0]
                pairs[x, y] += 1
                left[x] += 1
                alphabet.add(y)
    size = len(alphabet)
    cache = {}

    def fit(x, y):
        if (x, y) not in cache:
            cache[x, y] = math.log((pairs[x, y] + 0.5) / (left[x] + 0.5 * size))
        return cache[x, y]

    ends = {}

    def score(l, w, r):
        for word in (l, w, r):
            if word not in ends:
                g = glyphs(word)
                ends[word] = g[0], g[-1]
        return (fit(ends[l][1], ends[r][0]) - fit(ends[l][1], ends[w][0])
                - fit(ends[w][1], ends[r][0]))

    return score


def crossfit_scorer(lines):
    """Sum of the three junction log ratios, from tables of the other half of the paragraphs."""
    tables = []
    for fold in (0, 1):
        sides = {"left": Counter(), "right": Counter(), "bridge": Counter()}
        for line in lines:
            if FOLD["of"](line["par"]) not in (fold, None):
                continue
            w = [glyphs(x) if x else None for x in line["words"]]
            for k in range(len(w) - 1):
                if not (w[k] and w[k + 1]):
                    continue
                x, y = w[k][-1], w[k + 1][0]
                sides["bridge"][x, y] += 1
                if k + 1 <= len(w) - 2:
                    sides["left"][y, x] += 1
                if k >= 1:
                    sides["right"][x, y] += 1
        out = {}
        for side, pairs in sides.items():
            given, marginal = Counter(), Counter()
            for (g, v), n in pairs.items():
                given[g] += n
                marginal[v] += n
            out[side] = pairs, given, marginal, len(marginal), sum(marginal.values())
        tables.append(out)

    def ratio(table, g, v):
        pairs, given, marginal, size, total = table
        pm = (marginal[v] + 0.5) / (total + 0.5 * size)
        pc = (pairs[g, v] + 0.5) / (given[g] + 0.5 * size) if given[g] else pm
        return pc, pm

    def score(l, w, r, par):
        half = FOLD["of"](par)
        t = tables[0 if half is None else 1 - half]
        w = glyphs(w)
        x, y = glyphs(l)[-1], glyphs(r)[0]
        pxf, px = ratio(t["left"], w[0], x)
        pyx, pyb = ratio(t["bridge"], x, y)
        pyl, py = ratio(t["right"], w[-1], y)
        return math.log(px / pxf) + math.log(pyx / pyb) + math.log(py / pyl)

    return score


def eligible(lines):
    """Exposure positions: mid-line, after the paragraph's first line, all three words readable."""
    crossfit = "crossfit_log_ratio" in REVIEWED
    score = crossfit_scorer(lines) if crossfit else scorer(lines)
    for line in lines:
        if line["first"]:
            continue
        w = line["words"]
        for i in range(1, len(w) - 1):
            if w[i - 1] and w[i] and w[i + 1]:
                yield line["sec"], line["page"], w[i], score(w[i - 1], w[i], w[i + 1],
                                                       *([line["par"]] if crossfit else []))


class Exposure:
    def __init__(self, positions):
        self.pages = defaultdict(list)
        for sec, page, _, _ in positions:
            self.pages[sec].append(page)
        self.share = {s: {p: n / len(v) for p, n in Counter(v).items()}
                      for s, v in self.pages.items()}

    def stat(self, chosen):
        total = pairs = 0
        for sec, sel in chosen.items():
            m = len(sel)
            counts = Counter(sel)
            total += sum(counts[p] * (counts[p] - 1) - 2 * (m - 1) * counts[p] * q + m * (m - 1) * q * q
                         for p, q in self.share[sec].items())
            pairs += m * (m - 1)
        return 1000 * total / pairs

    def test(self, chosen, rng, draws=999):
        seen = self.stat(chosen)
        sizes = [(s, len(v)) for s, v in sorted(chosen.items())]
        ge = sum(self.stat({s: rng.sample(self.pages[s], m) for s, m in sizes}) >= seen
                 for _ in range(draws))
        return seen, (1 + ge) / (draws + 1)


def analyze(lines, lo, hi, tie_seed, null_seed):
    counts = Counter(w for line in lines for w in line["words"] if w)
    positions = list(eligible(lines))
    pool = [t for t in positions if lo <= counts[t[2]] <= hi]
    rng = random.Random(tie_seed)
    ranked = sorted(pool, key=lambda t: (-t[3], rng.random()))
    top = ranked[:round(0.05 * len(pool))]
    chosen = defaultdict(list)
    for sec, page, _, _ in top:
        chosen[sec].append(page)
    excess, p = Exposure(positions).test(chosen, random.Random(null_seed))
    cut = top[-1][3]
    straddle = (sum(abs(t[3] - cut) < 1e-12 for t in top),
                sum(abs(t[3] - cut) < 1e-12 for t in pool))
    return {"eligible": len(pool), "selected": len(top), "excess": excess, "p": p,
            "tied_in": straddle[0], "tied_all": straddle[1]}


def shuffled(lines, rng):
    """Move body lines among the body slots of their section."""
    slots = defaultdict(list)
    for i, line in enumerate(lines):
        if not line["first"]:
            slots[line["sec"]].append(i)
    out = list(lines)
    for sec in sorted(slots, key=str):
        words = [lines[i]["words"] for i in slots[sec]]
        rng.shuffle(words)
        for i, w in zip(slots[sec], words):
            out[i] = dict(lines[i], words=w)
    return out


def plant(lines, rate, concentrated, rng):
    types = sorted({w for line in lines for w in line["words"] if w})
    donors = types
    if "plant_types_two_glyphs" in REVIEWED:
        donors = [w for w in types if len(glyphs(w)) >= 2]
    body = sum(len(line["words"]) for line in lines if not line["first"])
    n = round(body * rate / (1 - rate))
    used, new = set(types), []
    while len(new) < n:
        a, b = glyphs(rng.choice(donors)), glyphs(rng.choice(donors))
        word = "".join(a[:len(a) // 2] + b[len(b) // 2:])
        if word not in used:
            used.add(word)
            new.append(word)
    gaps = [(i, g) for i, line in enumerate(lines) if not line["first"]
            for g in range(1, len(line["words"]))]
    if concentrated:
        pages = sorted({lines[i]["page"] for i, _ in gaps})
        keep = set(rng.sample(pages, round(0.2 * len(pages))))
        gaps = [(i, g) for i, g in gaps if lines[i]["page"] in keep]
    at = defaultdict(list)
    for (i, g), word in zip(rng.sample(gaps, n), new):
        at[i].append((g, word))
    out = list(lines)
    for i, items in at.items():
        words = list(lines[i]["words"])
        for g, word in sorted(items, reverse=True):
            words.insert(g, word)
        out[i] = dict(lines[i], words=words)
    return out, n


def effects(data):
    """Excess and counts when one step is switched back to the blind reading, or switched alone."""
    print("base step reading eligible selected excess p".replace(" ", "\t"))
    real = [s for s in STEPS if s != "plant_types_two_glyphs"]
    cases = [("reviewed", "none", set(real))]
    cases += [("reviewed", s, set(real) - {s}) for s in real]
    cases += [("blind", "none", set())] + [("blind", s, {s}) for s in real]
    for base, step, on in cases:
        REVIEWED.clear()
        REVIEWED.update(on)
        for name, filename in READINGS:
            r = analyze(load(os.path.join(data, filename)), 1, 1, "tie", "null")
            print(base, step, name, r["eligible"], r["selected"], f"{r['excess']:.3f}",
                  f"{r['p']:.3f}", sep="\t")


def folds(data):
    """Exploratory: the reviewed reading under other splits of the paragraphs for cross-fitting."""
    REVIEWED.update(STEPS)
    print("split reading excess p".replace(" ", "\t"))
    texts = [(name, load(os.path.join(data, f))) for name, f in READINGS]
    splits = [("parity", lambda par: par % 2),
              ("none", lambda par: None)]
    for k in range(200):
        rng = random.Random(f"fold-{k}")
        half = [rng.randrange(2) for _ in range(2000)]
        splits.append((f"random-{k}", lambda par, half=half: half[par]))
    for label, fold in splits:
        FOLD["of"] = fold
        for name, lines in texts:
            r = analyze(lines, 1, 1, "tie", "null")
            print(label, name, f"{r['excess']:.3f}", f"{r['p']:.3f}", sep="\t")


def main():
    data = os.path.join(sys.argv[1], "ivtff")
    if "--folds" in sys.argv:
        return folds(data)
    if "--effects" in sys.argv:
        return effects(data)
    if "--reviewed" in sys.argv:
        REVIEWED.update(STEPS)
    real, ties, control = [], [], []
    for name, filename in READINGS:
        lines = load(os.path.join(data, filename))
        for label, lo, hi in (("1", 1, 1), ("2-4", 2, 4)):
            r = analyze(lines, lo, hi, "tie", "null")
            real.append((name, label, r["eligible"], r["selected"], f"{r['excess']:.3f}",
                         f"{r['p']:.3f}", r["tied_in"], r["tied_all"]))
            spread = [analyze_excess(lines, lo, hi, k) for k in range(200)]
            ties.append((name, label, f"{min(spread):.3f}", f"{sorted(spread)[100]:.3f}",
                         f"{max(spread):.3f}"))
        print(name, "real done", file=sys.stderr)
        for seed in range(62200, 62220):
            base = shuffled(lines, random.Random(f"{seed}-shuffle"))
            for rate in (0.03, 0.01):
                for arm in ("even", "cluster"):
                    key = f"{seed}-{rate}-{arm}"
                    planted, n = plant(base, rate, arm == "cluster", random.Random(key + "-place"))
                    r = analyze(planted, 1, 1, key + "-tie", key + "-null")
                    flag = int(r["excess"] > 0 and r["p"] < 0.01)
                    control.append((name, seed, rate, arm, n, r["eligible"], r["selected"],
                                    f"{r['excess']:.6f}", f"{r['p']:.3f}", flag))
        print(name, "controls done", file=sys.stderr)
    tables = (("reading freq eligible selected excess p tied_selected tied_total", real),
              ("reading freq excess_min excess_median excess_max", ties),
              ("reading seed rate arm inserted eligible top excess p flag", control))
    for header, rows in tables:
        print("\t".join(header.split()))
        for row in rows:
            print("\t".join(map(str, row)))


def analyze_excess(lines, lo, hi, seed):
    counts = Counter(w for line in lines for w in line["words"] if w)
    positions = list(eligible(lines))
    pool = [t for t in positions if lo <= counts[t[2]] <= hi]
    rng = random.Random(f"spread-{seed}")
    ranked = sorted(pool, key=lambda t: (-t[3], rng.random()))
    chosen = defaultdict(list)
    for sec, page, _, _ in ranked[:round(0.05 * len(pool))]:
        chosen[sec].append(page)
    return Exposure(positions).stat(chosen)


if __name__ == "__main__":
    main()
