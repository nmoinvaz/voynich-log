"""Recount the opening pairs between consecutive labels."""
import json
import random
import re
import sys
from collections import Counter
from operator import add
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = Path.home() / "Source/voynich-log/dl/ivtff"
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CLASSES = ["q", "C", "H", "o", "d", "y", "s", "t", "k", "p", "f", "X"]
PAIRS = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "C"), ("q", "H")]
NAMES = ["y>o", "y>d", "o>q", "d>q", "s>q", "q>ch", "q>sh"]
CODE = {c: i for i, c in enumerate(CLASSES)}
HIT = [0] * 144
for a, b in PAIRS:
    HIT[CODE[a] * 12 + CODE[b]] = 1
HEADER = re.compile(r"^<(f[^.>]+)\.[^,>]+,(.)([A-Z].)>\s*(.*)$")


CONVENTIONS = ("page", "gallows", "bare_bracket", "gap_break", "openers", "chain_shuffle", "plant_gain", "marker")
ON = set(CONVENTIONS)
PAGE = re.compile(r"f\d+[rv]\d?")
BENCH = (("ckh", "k"), ("cth", "t"), ("cph", "p"), ("cfh", "f"))


def cls(word):
    if "gallows" in ON:
        for lead, plain in BENCH:
            if word.startswith(lead):
                return CODE[plain]
    for lead, name in (("ch", "C"), ("sh", "H"), ("cth", "X"), ("ckh", "X"), ("cph", "X"), ("cfh", "X")):
        if word.startswith(lead):
            return CODE[name]
    return CODE[word[0] if word[0] in "qodystkpf" else "X"]


def clean(text, gap):
    colon = "(?::[^\\]]*)?" if "bare_bracket" in ON else ":[^\\]]*"
    text = re.sub(r"\[([^:\]]*)" + colon + r"\]", r"\1", text).replace("<->", gap)
    return re.sub(r"<[^>]*>", "", text).replace("{", "").replace("}", "").replace(",", ".")


def first_word(text):
    text = clean(text, "." if "gap_break" in ON else "")
    for token in text.split("."):
        token = token.strip()
        if token:
            return cls(token) if re.fullmatch("[a-z]+", token) else None
    return None


def parse(path):
    loci = []
    para = 0
    page = None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = HEADER.match(line)
        if not m:
            continue
        pg, marker, kind, text = m.groups()
        if "page" in ON and not PAGE.fullmatch(pg):
            continue
        if "marker" in ON and marker not in "@+*=~&":
            continue
        if pg != page:
            page = pg
            para += 1
        here = None
        if kind[0] == "P":
            if "<%>" in text:
                para += 1
            here = para
            if "<$>" in text:
                para += 1
        loci.append((pg, marker, kind, first_word(text), here))
    return loci


def units(loci):
    pages = {}
    for row in loci:
        pages.setdefault(row[0], []).append(row)
    out = {k: [] for k in ("label", "skip", "any", "opener", "under")}
    chains = []
    for page, rows in pages.items():
        prev = None
        chain = []
        for _, _, kind, word, _ in rows:
            if kind[0] != "L" or word is None:
                prev = None
                chain = []
                continue
            if prev and prev[0] == kind:
                out["label"].append((page, kind, prev[1], word))
                chain.append(word)
                if len(chain) == 1:
                    chain = [prev[1], word]
                    chains.append((page, chain))
            else:
                chain = []
            prev = (kind, word)
        labels = [(k, w) for _, _, k, w, _ in rows if k[0] == "L"]
        for (k1, w1), (k2, w2) in zip(labels, labels[1:]):
            if k1 == k2 and w1 is not None and w2 is not None:
                out["skip"].append((page, k1, w1, w2))
        for r1, r2 in zip(rows, rows[1:]):
            if r1[2][0] == "L" and r2[2][0] == "L" and r1[3] is not None and r2[3] is not None:
                out["any"].append((page, r2[2], r1[3], r2[3]))
        paras = [r for r in rows if r[2][0] == "P"]
        for r1, r2 in zip(paras, paras[1:]):
            if r1[4] == r2[4] and r1[3] is not None and r2[3] is not None:
                out["opener"].append((page, "P", r1[3], r2[3]))
        above = None
        seen = False
        for _, _, kind, word, _ in rows:
            if kind[0] == "P":
                above, seen = word, True
            elif kind[0] == "L" and word is not None and seen and above is not None:
                out["under"].append((page, kind, above, word))
    return out, chains


def glyph_lines(path):
    """Paragraph lines the reviewed code's way: (page, readable words, gap flags, starts, ends)."""
    lang, out = set(), []
    for raw in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=[AB]", raw)
        if head:
            lang.add(head[1])
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        starts, ends = "<%>" in m[3] or m[2] == "@", "<$>" in m[3]
        words, gaps, gap = [], [], False
        for token in clean(m[3], ".GAP." if "<->" in m[3] else "").split("."):
            if token == "GAP":
                gap = True
            elif re.fullmatch("[a-z]+", token):
                words.append(token)
                gaps.append(gap and len(words) > 1)
                gap = False
        if words and m[1] in lang:
            out.append((m[1], words, gaps, starts, ends))
    return out


def line_pairs(path):
    """Line openers, and first words after the first drawing gap, of consecutive lines in a paragraph."""
    margin, stem = [], []
    lines = glyph_lines(path)
    for a, b in zip(lines, lines[1:]):
        if a[0] != b[0] or b[3] or a[4]:
            continue
        margin.append((b[0], "P", cls(a[1][0]), cls(b[1][0])))
        if any(a[2]) and any(b[2]):
            stem.append((b[0], "P", cls(a[1][a[2].index(True)]), cls(b[1][b[2].index(True)])))
    return margin, stem


def strata(rows, key=lambda r: r[0]):
    groups = {}
    for r in rows:
        ups, lows = groups.setdefault(key(r), ([], []))
        ups.append(r[2])
        lows.append(r[3])
    return list(groups.values())


def total(ups, lows):
    return sum(HIT[u * 12 + l] for u, l in zip(ups, lows))


def expected_pair(groups, a, b):
    return sum(u.count(a) * l.count(b) / len(u) for u, l in groups)


def expected(groups):
    return sum(expected_pair(groups, CODE[a], CODE[b]) for a, b in PAIRS)


def null(groups, draws, rnd):
    get = HIT.__getitem__
    work = [([u * 12 for u in ups], list(lows)) for ups, lows in groups]
    # strata where no order of the lower classes changes the count
    fixed = sum(total(u, l) for u, l in groups if len(set(u)) == 1 or len(set(l)) == 1)
    work = [w for w in work if len(set(w[0])) > 1 and len(set(w[1])) > 1]
    out = []
    for _ in range(draws):
        t = fixed
        for ups, lows in work:
            rnd.shuffle(lows)
            t += sum(map(get, map(add, ups, lows)))
        out.append(t)
    return out


def percentile(values, q):
    s = sorted(values)
    x = (len(s) - 1) * q
    i = int(x)
    j = min(i + 1, len(s) - 1)
    return s[i] + (s[j] - s[i]) * (x - i)


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** 0.5


def interval(groups, rnd, sets=40, draws=2000):
    cells = [(total(u, l), expected([(u, l)])) for u, l in groups]
    lo, hi = [], []
    for _ in range(sets):
        ratios = []
        for _ in range(draws):
            pick = rnd.choices(cells, k=len(cells))
            e = sum(c[1] for c in pick)
            if e > 0:
                ratios.append(sum(c[0] for c in pick) / e)
        if not ratios:
            return {"lo": None, "lo_se": None, "hi": None, "hi_se": None}
        lo.append(percentile(ratios, 0.025))
        hi.append(percentile(ratios, 0.975))
    return {"lo": mean(lo), "lo_se": sd(lo), "hi": mean(hi), "hi_se": sd(hi)}


def score(groups, draws=100000):
    obs = sum(total(u, l) for u, l in groups)
    exp = expected(groups)
    sims = null(groups, draws, random.Random(726))
    hits = sum(t >= obs for t in sims)
    out = {"pairs": sum(len(u) for u, _ in groups), "strata": len(groups), "O": obs, "E": exp,
           "OE": obs / exp if exp else None, "p": (1 + hits) / (1 + draws), "sim_mean": mean(sims)}
    out.update(interval(groups, random.Random(727)))
    return out, sims


def cut_of(sims):
    counts = Counter(sims)
    above, cut = 0, max(sims) + 1
    for value in sorted(counts, reverse=True):
        above += counts[value]
        if (1 + above) / (1 + len(sims)) >= 0.05:
            break
        cut = value
    return cut


def gate(groups, sims, trials=200):
    exp = expected(groups)
    target = round(1.37 * exp)
    ordered = sorted(sims)
    from bisect import bisect_left

    def p_of(t):
        return (1 + len(ordered) - bisect_left(ordered, t)) / (1 + len(ordered))

    rnd = random.Random(1306)
    done = detected = false = 0
    for _ in range(trials):
        work = []
        for ups, lows in groups:
            lows = list(lows)
            rnd.shuffle(lows)
            work.append((ups, lows))
        t = sum(total(u, l) for u, l in work)
        false += p_of(t) < 0.05
        while t < target:
            moves = []
            for n, (u, l) in enumerate(work):
                for i in range(len(u)):
                    for j in range(i + 1, len(u)):
                        gain = (HIT[u[i] * 12 + l[j]] + HIT[u[j] * 12 + l[i]]
                                - HIT[u[i] * 12 + l[i]] - HIT[u[j] * 12 + l[j]])
                        if gain == 1 or ("plant_gain" in ON and 1 < gain <= target - t):
                            moves.append((n, i, j, gain))
            if not moves:
                break
            n, i, j, gain = rnd.choice(moves)
            low = work[n][1]
            low[i], low[j] = low[j], low[i]
            t += gain
        if t == target:
            done += 1
            detected += p_of(t) < 0.05
    blocks = [sims[i::10] for i in range(10)]
    return {"pairs": sum(len(u) for u, _ in groups), "pages": len(groups), "E": exp, "sd": sd(sims),
            "sd_se": sd([sd(b) for b in blocks]), "cut": cut_of(sims), "cut_se": sd([cut_of(b) for b in blocks]),
            "target": target, "trials": trials, "done": done, "detected": detected, "false": false}


def tables(groups):
    out = {"pair": {}, "same": {}}
    for name, (a, b) in zip(NAMES, PAIRS):
        obs = sum(sum(x == CODE[a] and y == CODE[b] for x, y in zip(u, l)) for u, l in groups)
        out["pair"][name] = [obs, expected_pair(groups, CODE[a], CODE[b])]
    for c, i in CODE.items():
        obs = sum(sum(x == i and y == i for x, y in zip(u, l)) for u, l in groups)
        out["same"][c] = [obs, expected_pair(groups, i, i)]
    return out


def shuffler(chains):
    """Chains as lists, and a function that permutes their classes in place."""
    work = [list(c) for _, c in chains]
    pages = {}
    for (page, _), c in zip(chains, work):
        pages.setdefault(page, []).append(c)

    def shuffle(rnd):
        if "chain_shuffle" not in ON:
            for c in work:
                rnd.shuffle(c)
            return
        for group in pages.values():
            flat = [x for c in group for x in c]
            rnd.shuffle(flat)
            k = 0
            for c in group:
                c[:] = flat[k:k + len(c)]
                k += len(c)

    return work, shuffle


def chain_test(chains, draws=10000):
    rnd = random.Random(726)
    obs = sum(total(c[:-1], c[1:]) for _, c in chains)
    work, shuffle = shuffler(chains)
    sims = []
    for _ in range(draws):
        shuffle(rnd)
        sims.append(sum(total(c[:-1], c[1:]) for c in work))
    return {"O": obs, "mean": mean(sims), "sd": sd(sims), "p": (1 + sum(t >= obs for t in sims)) / (1 + draws)}


def calibration(chains, sets=200, draws=1000):
    rnd = random.Random(726)
    fires, ratios = 0, []
    work, shuffle = shuffler(chains)
    for _ in range(sets):
        shuffle(rnd)
        rows = [(page, "", a, b) for (page, _), c in zip(chains, work) for a, b in zip(c, c[1:])]
        groups = strata(rows)
        obs = sum(total(u, l) for u, l in groups)
        sims = null(groups, draws, rnd)
        fires += (1 + sum(t >= obs for t in sims)) / (1 + draws) < 0.05
        ratios.append(obs / expected(groups))
    return {"fires": fires, "sets": sets, "OE": mean(ratios), "OE_sd": sd(ratios)}


def run(reading):
    loci = parse(DATA / FILES[reading])
    u, chains = units(loci)
    labels = [r for r in loci if r[2][0] == "L"]
    res = {"units": {
        "loci": len(loci), "label_loci": len(labels), "label_pages": len({r[0] for r in labels}),
        "unreadable": sum(r[3] is None for r in labels), "pairs": len(u["label"]),
        "pages": len({r[0] for r in u["label"]}), "under": len(u["under"]),
        "under_pages": len({r[0] for r in u["under"]}),
        "pairs_type": Counter(r[1] for r in u["label"]),
        "pages_type": {k: len({r[0] for r in u["label"] if r[1] == k}) for k in {r[1] for r in u["label"]}},
        "loci_type": Counter(r[2] for r in labels), "markers": Counter(r[1] for r in labels),
        "o_share": sum(r[3] == CODE["o"] for r in labels) / sum(r[3] is not None for r in labels),
    }}
    stem = None
    if "openers" in ON:
        u["opener"], stem = line_pairs(DATA / FILES[reading])
    pages = {r[0] for r in u["label"]}
    opener_here = [r for r in u["opener"] if r[0] in pages]
    res["units"]["opener_pairs"] = len(opener_here)
    sets = {"label": strata(u["label"]), "opener_label_pages": strata(opener_here),
            "opener_all": strata(u["opener"]), "under": strata(u["under"]),
            "page_type": strata(u["label"], lambda r: (r[0], r[1])), "skip": strata(u["skip"]),
            "any": strata(u["any"])}
    if stem is not None:
        sets["stem"] = strata(stem)
    res["score"], res["table"] = {}, {}
    for name, groups in sets.items():
        res["score"][name], sims = score(groups, 10000 if name.startswith("opener") else 100000)
        if name == "label":
            res["gate"] = gate(groups, sims)
        res["table"][name] = tables(groups)
        print(reading, name, res["score"][name]["O"], res["score"][name]["pairs"], flush=True)
    res["type"] = {k: score(strata([r for r in u["label"] if r[1] == k]))[0]
                   for k in sorted({r[1] for r in u["label"]})}
    res["chain"] = chain_test(chains)
    res["calibration"] = calibration(chains)
    return res


if __name__ == "__main__":
    out = Path(sys.argv[1])
    if "--blind" in sys.argv:
        ON.clear()
    out.write_text(json.dumps({r: run(r) for r in FILES}, indent=1, sort_keys=True) + "\n")
