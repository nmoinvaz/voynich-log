"""T1676: forecast power of candidate tests from token and unit counts. Method: results/t1676/plan.md.

No form label of the transcription is used: a twin word is read as a token of its twin.

Usage: t1676_census.py DL OUT
"""
import json
import math
import random
import re
import subprocess
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t1663  # noqa: E402

SEED, COPIES, BCOPIES, PERMS, CUT, NEED = 1676, 1000, 500, 1999, 2.3263478740408408, .97
PAIRS = t1663.GLYPHS
# T1663: mean z2 per pair; mean V of its IT2a cells
MEAN_Z2 = {"ch": 2.42, "o": 5.48, "t": 3.28}


def git_show(spec):
    return subprocess.run(["git", "-C", str(ROOT), "show", spec], check=True, capture_output=True, text=True).stdout


def tau_of():
    cells = json.loads((ROOT / "results/t1663/cells_IT2a.json").read_text())["cells"]
    out = {}
    for g in PAIRS:
        v = [c["V"] for c in cells if c["pair"] == g]
        out[g] = math.sqrt((MEAN_Z2[g] - 1) / (sum(v) / len(v)))
    return out


def shares():
    """(pair, twin) -> pooled A share, and word -> [(pair, twin)]."""
    stored = json.loads((ROOT / "results/t1607/pairs.json").read_text())["GC2a"]["pairs"]
    share, index = {}, defaultdict(list)
    for g in PAIRS:
        for number, (a, b, na, nb) in enumerate(stored[g]):
            share[g, number] = na / (na + nb)
            index[a].append((g, number))
            index[b].append((g, number))
    return share, dict(index)


def logit(p):
    return math.log(p / (1 - p))


def expit(x):
    return 1 / (1 + math.exp(-x))


def read_it2a(dl):
    """[(page, header, paragraph lines, label words)] and paragraph records."""
    path = Path(dl) / "ivtff/IT2a-n.txt"
    if t1663.sha(path) != t1663.SHA["IT2a"]:
        raise SystemExit("IT2a: unexpected SHA-256")
    pages, order, para, open_ = {}, [], 0, False
    for raw in path.read_text(encoding="utf-8").splitlines(keepends=True):
        head = t1600.HEADER.match(raw)
        if head:
            pages[head[1]] = {"head": dict(re.findall(r"\$(\w)=(\w+)", head[2])), "raw": raw, "lines": [], "labels": []}
            order.append(head[1])
            open_ = False
            continue
        m = t1600.LOCUS.match(raw.rstrip("\n"))
        if not m:
            continue
        page = pages[m[1]]
        if m[4].startswith("L"):
            for units in t1600.iv.tokens(m[5])[0]:
                page["labels"].append("".join(units).replace("'", ""))
            continue
        if not m[4].startswith("P"):
            continue
        if "<%>" in m[5] or not open_:
            para += 1
            open_ = True
        final = "<$>" in m[5]
        kept = t1600.load([page["raw"], raw], None)
        if kept:
            page["lines"].append((kept[0][0], kept[0][2], final, para))
        if final:
            open_ = False
    return [(name, pages[name]) for name in order]


def midline(pages, index):
    """(page number, pair, twin, language, fifth, rightwardness, paragraph, final line, glyph length)."""
    out = []
    for number, (_, page) in enumerate(pages):
        for lang, words, final, para in page["lines"]:
            n = len(words)
            length = sum(len(t1600.GLYPH.findall(w)) for w in words)
            for i in range(1, n - 1):
                for g, twin in index.get(words[i], ()):
                    out.append((number, g, twin, lang, 5 * i // (n - 1), i / (n - 1), para, final, length))
    return out


class Design:
    """Tokens with a stratum and a cell (page number, pair); draws synthetic labels."""

    def __init__(self, keys, share):
        """keys: (cell, stratum key, pair, twin)."""
        cells = sorted({k[0] for k in keys})
        strata = sorted({k[1] for k in keys})
        ci = {c: i for i, c in enumerate(cells)}
        si = {s: i for i, s in enumerate(strata)}
        self.cells = cells
        self.n = [0] * len(strata)
        inc, groups = defaultdict(int), defaultdict(int)
        for cell, stratum, g, twin in keys:
            self.n[si[stratum]] += 1
            inc[ci[cell], si[stratum]] += 1
            groups[ci[cell], si[stratum], logit(share[g, twin])] += 1
        self.inc = [(c, s, n) for (c, s), n in sorted(inc.items())]
        self.groups = [(c, s, b, n) for (c, s, b), n in sorted(groups.items())]

    def draw(self, rng, lean):
        """(observed A count per cell, A count per stratum); lean is log-odds per cell."""
        a = [0] * len(self.cells)
        k = [0] * len(self.n)
        rand = rng.random
        for c, s, base, n in self.groups:
            p = expit(base + lean[c])
            hits = 0
            for _ in range(n):
                if rand() < p:
                    hits += 1
            a[c] += hits
            k[s] += hits
        return a, k

    def scores(self, a, k):
        """O - E and V per cell."""
        u = [float(x) for x in a]
        v = [0.0] * len(a)
        for c, s, n in self.inc:
            total, ones = self.n[s], k[s]
            u[c] -= n * ones / total
            if total > 1:
                v[c] += n * (total - n) * ones * (total - ones) / (total * total * (total - 1))
        return u, v


def page_leans(design, rng, tau, scale=1.0):
    return [rng.gauss(0, scale * tau[g]) for _, g in design.cells]


def share_of(passes, copies):
    return sum(passes(random.Random(f"{SEED}:{i}")) for i in range(copies)) / copies


def bisect(value_at, low, high, steps=7):
    """The smallest plant in [low, high] whose pass share reaches NEED, or None."""
    if value_at(high) < NEED:
        return None
    for _ in range(steps):
        mid = (low + high) / 2
        if value_at(mid) >= NEED:
            high = mid
        else:
            low = mid
    return high


def p_below(observed, draw):
    """Is p = (1 + draws at or above observed) / (PERMS + 1) below .01? Stops once it cannot be."""
    hits, most = 0, math.ceil(.01 * (PERMS + 1)) - 2
    for _ in range(PERMS):
        if draw() >= observed - 1e-9:
            hits += 1
            if hits > most:
                return False
    return True


def estimates(design, u, v, tau):
    """cell -> (shrunk lean, raw lean, weight) for cells with V above 0."""
    out = {}
    for cell, uu, vv in zip(design.cells, u, v):
        if vv > 0:
            t2 = tau[cell[1]] ** 2
            out[cell] = (t2 * uu / (1 + t2 * vv), uu / vv, vv / (1 + t2 * vv))
    return out


# (a)

def sheets_of(pages):
    """(quire, sheet) -> page numbers."""
    out = defaultdict(list)
    for number, (_, page) in enumerate(pages):
        out[page["head"].get("Q", "?"), page["head"].get("B", "?")].append(number)
    return dict(out)


def side_layout(pages):
    """Per whole sheet of 4 pages: the three matchings (side, leaf, cross)."""
    out = []
    for _, numbers in sorted(sheets_of(pages).items()):
        found = [re.fullmatch(r"f(\d+)([rv])", pages[p][0]) for p in numbers]
        if len(numbers) != 4 or not all(found):
            continue
        at = {(int(m[1]), m[2]): p for m, p in zip(found, numbers)}
        folios = sorted({f for f, _ in at})
        if len(folios) != 2:
            continue
        x, y = folios
        if not all(pages[p][1]["lines"] for p in numbers):
            continue
        out.append([[(at[x, "r"], at[y, "v"]), (at[x, "v"], at[y, "r"])],
                    [(at[x, "r"], at[x, "v"]), (at[y, "r"], at[y, "v"])],
                    [(at[x, "r"], at[y, "r"]), (at[x, "v"], at[y, "v"])]])
    return out


def cand_a(design, layout, tau):
    side_of = {}
    for i, matching in enumerate(layout):
        for j, pair in enumerate(matching[0]):
            for p in pair:
                side_of[p] = (i, j)

    def passes(rng, fraction, scale):
        own = {}
        side = {}
        lean = []
        for p, g in design.cells:
            sd = scale * tau[g]
            if p in side_of:
                key = (side_of[p], g)
                if key not in side:
                    side[key] = rng.gauss(0, 1)
                lean.append(sd * (math.sqrt(fraction) * side[key] + math.sqrt(1 - fraction) * rng.gauss(0, 1)))
            else:
                own[p, g] = rng.gauss(0, sd)
                lean.append(own[p, g])
        est = estimates(design, *design.scores(*design.draw(rng, lean)), tau)
        options = [[sum(est[p, g][0] * est[q, g][0] for p, q in matching for g in PAIRS
                        if (p, g) in est and (q, g) in est) for matching in sheet] for sheet in layout]
        observed = sum(o[0] for o in options)
        rand = rng.random
        return p_below(observed, lambda: sum(o[int(rand() * 3)] for o in options))

    return passes


# (b)

def cand_b(pages, text, labels, tau, share):
    def passes(rng, plant, scale):
        lean = page_leans(text, rng, tau, scale)
        by_cell = dict(zip(text.cells, lean))
        est = estimates(text, *text.scores(*text.draw(rng, lean)), tau)
        label_lean = [plant * by_cell[c] for c in labels.cells]
        a, k = labels.draw(rng, label_lean)
        u, _ = labels.scores(a, k)
        x = [est[c][0] if c in est else 0.0 for c in labels.cells]
        total = sum(xx * uu for xx, uu in zip(x, u))
        sums = defaultdict(lambda: [0.0, 0.0])
        for c, s, n in labels.inc:
            sums[s][0] += n * x[c]
            sums[s][1] += n * x[c] * x[c]
        var = 0.0
        for s, (first, second) in sums.items():
            n, ones = labels.n[s], k[s]
            if n > 1:
                var += ones * (n - ones) / (n * (n - 1)) * (second - first * first / n)
        return var > 0 and total / math.sqrt(var) > CUT

    return passes


# (c)

def successor_counts(pages, twins):
    words = {w for pair in twins for w in pair[:2]}
    out = []
    for _, page in pages:
        out.append(sum(w in words for _, line, _, _ in page["lines"] for w in line[:-1]))
    return out


def conditional(n1, n0, k, psi, cache={}):
    """Mean, variance and fourth central moment of the sh q count given the margins."""
    key = n1, n0, k
    if key not in cache:
        support = range(max(0, k - n0), min(n1, k) + 1)
        weight = [math.comb(n1, y) * math.comb(n0, k - y) * psi ** y for y in support]
        total = sum(weight)
        mean = sum(y * w for y, w in zip(support, weight)) / total
        var = sum((y - mean) ** 2 * w for y, w in zip(support, weight)) / total
        four = sum((y - mean) ** 4 * w for y, w in zip(support, weight)) / total
        cache[key] = mean, var, four
    return cache[key]


def cand_c(counts, tau_ch):
    sh, ch, q_sh, q_ch = 1799, 2555, 626, 527  # T1652, IT2a
    p_sh, p_ch = q_sh / sh, q_ch / ch
    psi = p_sh / (1 - p_sh) / (p_ch / (1 - p_ch))
    base = logit(sh / (sh + ch))

    def passes(rng, sd):
        rand = rng.random
        stat = mean_ = var_ = 0.0
        for n in counts:
            if n < 2:
                continue
            share = expit(base + rng.gauss(0, tau_ch))
            n1 = sum(rand() < share for _ in range(n))
            n0 = n - n1
            if not n1 or not n0:
                continue
            rate = min(.99, max(.01, p_sh + (rng.gauss(0, sd) if sd else 0)))
            y1 = sum(rand() < rate for _ in range(n1))
            y0 = sum(rand() < p_ch for _ in range(n0))
            mean, var, four = conditional(n1, n0, y1 + y0, psi)
            if var > 1e-12:
                stat += (y1 - mean) ** 2 / var
                mean_ += 1
                var_ += four / var ** 2 - 1
        nu = 2 * mean_ ** 2 / var_
        cut = mean_ * (1 - 2 / (9 * nu) + CUT * math.sqrt(2 / (9 * nu))) ** 3
        return stat > cut

    return passes


# (d)

def cand_d(tokens, pages, share):
    lengths = sorted(sum(len(t1600.GLYPH.findall(w)) for w in words) for _, page in pages
                     for _, words, _, _ in page["lines"])
    half = len(lengths) // 2
    median = lengths[half] if len(lengths) % 2 else (lengths[half - 1] + lengths[half]) / 2
    stored = json.loads(git_show("origin/runs/i1210-t1607:results/t1607/score.json"))["GC2a"]["all"]
    full_d = {g: stored[g]["D"] for g in PAIRS}
    places = defaultdict(list)
    for t in tokens:
        _, g, twin, _, _, x, _, final, length = t
        short = length < .7 * median
        if short and final:
            places[g, twin].append((x, 0))
        elif not short and not final:
            places[g, twin].append((x, 1))
    # mean per twin and group; variance within twin pooled per pair and group, so ratio 1 gives equal D
    plan, squares = {}, defaultdict(lambda: [0.0, 0])
    for key, rows in places.items():
        means = []
        for group in (0, 1):
            xs = [x for x, f in rows if f == group]
            mean = sum(xs) / len(xs) if xs else 0.0
            means.append(mean)
            cell = squares[key[0], group]
            cell[0] += sum((x - mean) ** 2 for x in xs)
            cell[1] += max(0, len(xs) - 1)
        plan[key] = means, rows
    spread = {key: total / n for key, (total, n) in squares.items()}
    used = [sum(f == group for _, rows in plan.values() for _, f in rows) for group in (0, 1)]

    def passes(rng, ratio):
        rand = rng.random
        parts = {g: [[0.0, 0.0, 0], [0.0, 0.0, 0]] for g in PAIRS}  # weighted diff, variance, tokens
        for (g, twin), (means, rows) in sorted(plan.items()):
            q = share[g, twin]
            slope = [full_d[g] * ratio * q * (1 - q) / spread[g, 0], full_d[g] * q * (1 - q) / spread[g, 1]]
            forms = [([], []), ([], [])]
            for x, group in rows:
                forms[group][rand() < q + slope[group] * (x - means[group])].append(x)
            for group, (b, a) in enumerate(forms):
                n = len(a) + len(b)
                if not a or not b:
                    continue
                m = (sum(a) + sum(b)) / n
                s2 = (sum((x - m) ** 2 for x in a) + sum((x - m) ** 2 for x in b)) / (n - 1)
                part = parts[g][group]
                part[0] += n * (sum(a) / len(a) - sum(b) / len(b))
                part[1] += n * n * s2 * (1 / len(a) + 1 / len(b))
                part[2] += n
        top = bottom = 0.0
        for g in PAIRS:
            short, full = parts[g]
            if short[2] and full[2]:
                delta = full[0] / full[2] - short[0] / short[2]
                var = full[1] / full[2] ** 2 + short[1] / short[2] ** 2
                if var > 0:
                    top += delta / var
                    bottom += 1 / var
        return bottom > 0 and top / math.sqrt(bottom) > CUT

    info = {"median_glyphs": median, "tokens_short": used[0], "tokens_full": used[1], "full_D": full_d,
            "short_final_lines": sum(1 for _, page in pages for _, words, final, _ in page["lines"]
                                     if final and sum(len(t1600.GLYPH.findall(w)) for w in words) < .7 * median)}
    return passes, info


# (e), (f)

def blocks_sheet(pages, by_language):
    """[(groups of page numbers, labels)] : a block's sheets and which is outer."""
    quires = defaultdict(dict)
    for (q, b), numbers in sheets_of(pages).items():
        quires[q][b] = numbers

    def first(numbers):
        return min(int(re.match(r"f(\d+)", pages[p][0])[1]) for p in numbers if pages[p][0] != "fRos")

    out = []
    for q, sheets in sorted(quires.items()):
        if len(sheets) < 2:
            continue
        outer = min(sheets, key=lambda b: first(sheets[b]))
        langs = defaultdict(lambda: defaultdict(list))
        for b, numbers in sorted(sheets.items()):
            for p in numbers:
                lines = pages[p][1]["lines"]
                if lines:
                    langs[pages[p][1]["head"].get("L", "?") if by_language else ""][b].append(p)
        for _, block in sorted(langs.items()):
            if outer in block and len(block) > 1:
                out.append((list(block.values()), list(block).index(outer)))
    return out


def blocks_hand(pages, by_language):
    """[(groups of page numbers, their hands)] per quire: a unit is the pages of one hand on one sheet."""
    out = defaultdict(lambda: defaultdict(list))
    for number, (_, page) in enumerate(pages):
        head = page["head"]
        hand, q = head.get("H", "?"), head.get("Q", "?")
        if hand.isdigit() and page["lines"]:
            block = (q, head.get("L", "?") if by_language else "")
            out[block][head.get("B", "?"), hand].append(number)
    result = []
    for _, units in sorted(out.items()):
        hands = [h for _, h in sorted(units)]
        if len(set(hands)) > 1:
            result.append(([units[k] for k in sorted(units)], hands))
    return result


def allocations(hands):
    if not hands:
        return [()]
    out = []
    for h in sorted(set(hands)):
        rest = list(hands)
        rest.remove(h)
        out += [(h, *tail) for tail in allocations(rest)]
    return out


def contrasts(kind, blocks):
    """Per block: units and the possible labellings {key: unit indexes}; labelling 0 is the true one."""
    out = []
    for groups, label in blocks:
        if kind == "sheet":
            options = [{("outer",): [i]} for i in [label] + [i for i in range(len(groups)) if i != label]]
        else:
            ref = min(label)
            options = []
            every = allocations(label)
            every.remove(tuple(label))
            for hands in [tuple(label)] + every:
                options.append({(ref, h): [i for i, x in enumerate(hands) if x == h]
                                for h in sorted(set(hands)) if h != ref})
        out.append((groups, options))
    return out


def cand_ef(design, table, tau, signed=True):
    keys = sorted({k for _, options in table for k in options[0]})

    def passes(rng, plant, scale):
        signs = {(k, g): rng.choice((-1, 1)) for k in keys for g in PAIRS}
        shift = {}
        for b, (groups, options) in enumerate(table):
            for key, members in options[0].items():
                flip = {g: signs[key, g] if signed else rng.choice((-1, 1)) for g in PAIRS}
                for i in members:
                    for p in groups[i]:
                        for g in PAIRS:
                            shift[p, g] = plant * flip[g]
        lean = [x + shift.get(c, 0) for c, x in zip(design.cells, page_leans(design, rng, tau, scale))]
        est = estimates(design, *design.scores(*design.draw(rng, lean)), tau)
        values = []  # per block, per labelling: {(key, pair): contrast}
        for groups, options in table:
            rows = []
            for g in PAIRS:
                units = [[est[p, g] for p in group if (p, g) in est] for group in groups]
                weight = sum(e[2] for unit in units for e in unit)
                mean = sum(e[2] * e[1] for unit in units for e in unit) / weight if weight else 0
                rows.append([sum(e[2] * (e[1] - mean) for e in unit) for unit in units])
            values.append([{(key, g): sum(row[i] for i in members)
                            for key, members in option.items() for g, row in zip(PAIRS, rows)}
                           for option in options])
        rand = rng.random
        if signed:
            names = [(k, g) for k in keys for g in PAIRS]
            vectors = [[[o.get(n, 0.0) for n in names] for o in block] for block in values]
            mu = [sum(sum(o[j] for o in block) / len(block) for block in vectors) for j in range(len(names))]
            var = [0.0] * len(names)
            for block in vectors:
                for j in range(len(names)):
                    m = sum(o[j] for o in block) / len(block)
                    var[j] += sum((o[j] - m) ** 2 for o in block) / len(block)
            live = [j for j in range(len(names)) if var[j] > 1e-12]

            def stat(choice):
                total = list(map(sum, zip(*choice)))
                return sum((total[j] - mu[j]) ** 2 / var[j] for j in live)

            observed = stat([block[0] for block in vectors])
            return p_below(observed, lambda: stat([block[int(rand() * len(block))] for block in vectors]))
        else:
            scalars = [[sum(x * x for x in o.values()) for o in block] for block in values]
            observed = sum(block[0] for block in scalars)
            return p_below(observed, lambda: sum(block[int(rand() * len(block))] for block in scalars))

    return passes


def unit_info(design, table):
    pages = {p for groups, _ in table for group in groups for p in group}
    total = 1
    for _, options in table:
        total *= len(options)
    cells = {i for i, c in enumerate(design.cells) if c[0] in pages}
    return {"blocks": len(table), "sheet_units": sum(len(g) for g, _ in table),
            "pages": len({design.cells[i][0] for i in cells}),
            "tokens": sum(n for c, _, n in design.inc if c in cells), "labellings": total}


# (g)

def cand_g(mid, pages, share, tau):
    t1663.MIN_V = Fraction(1, 2)
    paras = sorted({t[6] for t in mid})
    pid = {p: i for i, p in enumerate(paras)}
    records = [("", {}, [])] * len(paras)
    for t in mid:
        records[pid[t[6]]] = (f"{pages[t[0]][0]}|{t[6]}", pages[t[0]][1]["head"], [])

    cache = {}

    def build(number):
        rng = random.Random(f"{SEED}:world:{number}")
        lean = defaultdict(lambda: None)
        rows = []
        for page, g, twin, lang, fifth, _, para, _, _ in mid:
            if lean[page, g] is None:
                lean[page, g] = rng.gauss(0, tau[g])
            label = int(rng.random() < expit(logit(share[g, twin]) + lean[page, g]))
            rows.append((pid[para], g, (lang, g, twin, fifth, page), label))
        design = t1663.build(records, iter(rows))
        groups = {"all": list(range(len(design["cells"])))}
        null = sorted(t1663.statistics(design, groups, t1663.redeal(design, rng))["all"] for _ in range(2000))
        return design, groups, null[math.ceil(.99 * len(null)) - 1]

    def world(number, shifts):
        if number not in cache:
            cache[number] = build(number)
        design, groups, cut = cache[number]
        out = []
        for shift, copies in shifts:
            t1663.SHIFT = shift
            prng = random.Random(f"{SEED}:plant:{number}")
            out.append(sum(t1663.statistics(design, groups, t1663.planted(design, prng))["all"] > cut
                           for _ in range(copies)) / copies)
        cells = design["cells"]
        return out, {"cells": len(cells), "paragraphs": len({c["page"] for c in cells}),
                     "pages": len({c["page"].split("|")[0] for c in cells}),
                     "tokens": sum(c["tokens"] for c in cells)}

    return world


def main():
    dl, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    tau = tau_of()
    share, index = shares()
    pages = read_it2a(dl)
    mid = midline(pages, index)
    text = Design([((p, g), (lang, g, twin, f), g, twin) for p, g, twin, lang, f, *_ in mid], share)
    result = {"tau": tau, "midline_twin_memberships": len(mid)}

    def done(name):
        path = out / f"part_{name}.json"
        if path.exists():
            result[name] = json.loads(path.read_text(encoding="utf-8"))
        return path.exists()

    def note(name, data):
        result[name] = data
        part = out / f"part_{name}.tmp"
        part.write_text(json.dumps(data, sort_keys=True) + "\n", encoding="utf-8")
        part.replace(out / f"part_{name}.json")
        print(name, json.dumps(data, sort_keys=True), flush=True)

    if not done("calibration"):
        # calibration of the synthetic page lean against T1663
        totals = {g: [0.0, 0, 0] for g in PAIRS}
        for i in range(100):
            rng = random.Random(f"{SEED}:cal:{i}")
            u, v = text.scores(*text.draw(rng, page_leans(text, rng, tau)))
            for (_, g), uu, vv in zip(text.cells, u, v):
                if vv >= 2:
                    totals[g][0] += uu * uu / vv
                    totals[g][1] += 1
            for g in PAIRS:
                totals[g][2] += 1
        note("calibration", {g: {"mean_z2": s / n, "cells": n / c, "target": MEAN_Z2[g]}
                             for g, (s, n, c) in totals.items()})

    if not done("c"):
        counts = successor_counts(pages, json.loads(git_show(
            "origin/runs/i1255-t1652:results/t1652/twins.json"))["IT2a"])
        c = cand_c(counts, tau["ch"])
        note("c", {"pages": sum(n >= 2 for n in counts), "tokens": sum(n for n in counts if n >= 2),
                   "power": share_of(lambda r: c(r, .10), COPIES), "null": share_of(lambda r: c(r, 0), COPIES),
                   "plant97": bisect(lambda x: share_of(lambda r: c(r, x), BCOPIES), 0, .5)})

    if not done("d"):
        d, info = cand_d(mid, pages, share)
        info.update(power=share_of(lambda r: d(r, .5), COPIES), null=share_of(lambda r: d(r, 1), COPIES),
                    power_ratio0=share_of(lambda r: d(r, 0), COPIES))
        # searched as the shortfall 1 - ratio; above 1 the short lines drift backwards
        shortfall = bisect(lambda x: share_of(lambda r: d(r, 1 - x), BCOPIES), 0, 6)
        info["plant97"] = None if shortfall is None else 1 - shortfall
        note("d", info)

    if not done("a"):
        layout = side_layout(pages)
        a = cand_a(text, layout, tau)
        side_pages = {p for sheet in layout for pair in sheet[0] for p in pair}
        fraction = bisect(lambda x: share_of(lambda r: a(r, x, 1), BCOPIES), 0, 1, 6)
        note("a", {"sheets": len(layout), "pages": len(side_pages),
                   "tokens": sum(n for c_, _, n in text.inc if text.cells[c_][0] in side_pages),
                   "power": share_of(lambda r: a(r, .5, 1), COPIES), "null": share_of(lambda r: a(r, 0, 1), COPIES),
                   "power_fraction1": share_of(lambda r: a(r, 1, 1), COPIES), "plant97": fraction,
                   "scale97": bisect(lambda x: share_of(lambda r: a(r, .5, x), BCOPIES), 1, 4, 5)})

    if not done("b"):
        have = set(text.cells)
        label_keys = [((p, g), (page["head"].get("L", "?"), g, twin), g, twin)
                      for p, (_, page) in enumerate(pages) for word in page["labels"]
                      for g, twin in index.get(word, ()) if (p, g) in have]
        every_label = sum(len(index.get(w, ())) for _, page in pages for w in page["labels"])
        info = {"label_tokens_all": every_label, "label_tokens": len(label_keys),
                "cells": len({k[0] for k in label_keys}), "pages": len({k[0][0] for k in label_keys})}
        info["text_tokens"] = sum(n for c_, _, n in text.inc if text.cells[c_] in {k[0] for k in label_keys})
        for tag, q in (("", share), ("_lopsided", {k: .9 if v >= .5 else .1 for k, v in share.items()})):
            labels = Design(label_keys, q)
            b = cand_b(pages, text, labels, tau, q)
            info["power" + tag] = share_of(lambda r: b(r, 1, 1), COPIES)
            info["null" + tag] = share_of(lambda r: b(r, 0, 1), COPIES)
            info["plant97" + tag] = bisect(lambda x: share_of(lambda r: b(r, 1, x), BCOPIES), 1, 8)
        note("b", info)

    for name, kind, blocks in (("e", "sheet", blocks_sheet(pages, True)),
                               ("f", "hand", blocks_hand(pages, False)),
                               ("f2", "hand", blocks_hand(pages, True))):
        if done(name):
            continue
        table = contrasts(kind, blocks)
        info = unit_info(text, table)
        if name == "f2" and info["labellings"] < 100:
            # no draw can reach p below .01
            info.update(power=0.0, plant97=None)
            note(name, info)
            continue
        for tag, signed in (("", True), ("_own_sign", False)):
            e = cand_ef(text, table, tau, signed)
            info["power" + tag] = share_of(lambda r: e(r, .3, 1), COPIES)
            info["null" + tag] = share_of(lambda r: e(r, 0, 1), COPIES)
            info["plant97" + tag] = bisect(lambda x: share_of(lambda r: e(r, x, 1), BCOPIES), 0, 3)
        note(name, info)

    if not done("g"):
        world = cand_g(mid, pages, share, tau)
        runs = [world(i, [(.6, 200), (0.0, 200)]) for i in range(10)]
        powers = [r[0][0] for r in runs]
        info = {"power": sum(powers) / 10, "power_low": min(powers), "power_high": max(powers),
                "null": sum(r[0][1] for r in runs) / 10,
                **{k: sum(r[1][k] for r in runs) / 10 for k in ("cells", "paragraphs", "pages", "tokens")}}
        info["plant97"] = bisect(lambda x: sum(world(i, [(x, 100)])[0][0] for i in range(5)) / 5, 0, 1.2, 6)
        note("g", info)

    (out / "census.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
