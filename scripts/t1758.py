"""T1758: does a scribe pick a word's abbreviated or full form by how the next word begins?

Method: results/t1758/plan.md.

Usage: t1758.py check
       t1758.py counts|control|score|sides DL OUT
       t1758.py size|forecast OUT
"""
import hashlib
import math
import random
import sys
import unicodedata
from bisect import bisect_left
from collections import Counter
from itertools import accumulate
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1752_pool as p  # noqa: E402

t = p.t
M = t.t1731_load.M
ROOT = t.t1731_load.ROOT

PERMS, NULL_SEED = 10000, 1758
FORECAST_SEED, CONTROL_SEED, SIZE_SEED, TYPE_SEED, LETTER_SEED, CLUSTER_SEED = (
    17581, 17582, 17583, 17584, 17585, 17586)
EFFECT, COPIES, NEED_COPIES, MOST_FALSE, DRAWS, NEED_DRAWS = 0.3, 1000, 970, 20, 20, 18
CLUSTER_SD, CLUSTER_COPIES, MIN_LETTER_V = 0.6, 200, 2
ALPHA, REFUTE, SLACK, Z_ALPHA = 0.01, 0.05, 1e-9, 2.5758293035489004
VOWELS = frozenset("aeiouy")
LINE_FIRST, MID_LINE = 0, 1
PINS = {
    "scripts/t1752_pool.py": "95c69698211e4f831acef1537388de228152adc20d8c8b145bac37718bcd533c",
    "results/t1752/manuscripts.json": "a2147ec5b742b71add0e1fcf566b21c40315b4c46379dd105c22a4927d9352d3",
}


# the next word

def first_letter(word, written=False, spelling=False):
    """The letter a next word begins with, or None if it cannot be read.

    `written` reads the written word even where its expansion is recorded. `spelling` reads a `j` or
    `v` before a consonant as `i` or `u`."""
    form, abbreviated, expansion = word
    if form is None:
        return None
    text = form if written or not abbreviated or expansion is None else expansion
    text = unicodedata.normalize("NFD", text)
    if not text or unicodedata.category(text[0])[0] != "L" or M.is_mark(text[0]):
        return None
    letter = text[0]
    if spelling and letter in "jv":
        rest = [c for c in text[1:] if unicodedata.category(c)[0] == "L"]
        if rest and rest[0] not in VOWELS:
            return {"j": "i", "v": "u"}[letter]
    return letter


# units and cells

def units(manuscripts, min_words=2, **reading):
    """Every twin token with a readable following word, and the number left out per manuscript.

    A unit is ((manuscript, page, twin, place), label, first letter, next word)."""
    out, left_out = [], Counter()
    for key, (ms, twins) in manuscripts.items():
        number = {word: i for i, word in enumerate(twins)}
        for line in ms["lines"]:
            page, words = line[0], line[1]
            if len(words) < min_words:
                continue
            for i in range(len(words) - 1):
                kind = t.type_of(words[i])
                if not kind or kind[0] not in number:
                    continue
                letter = first_letter(words[i + 1], **reading)
                if letter is None:
                    left_out[key] += 1
                    continue
                cell = (key, page, number[kind[0]], LINE_FIRST if i == 0 else MID_LINE)
                after = words[i + 1]
                name = after[2] if after[1] and after[2] is not None else after[0]
                out.append((cell, kind[1], letter, name))
    return out, left_out


def cells_of(rows):
    """cell -> [tokens, before a vowel, abbreviated, abbreviated before a vowel]."""
    cells = {}
    for cell, label, letter, _ in rows:
        c = cells.setdefault(cell, [0, 0, 0, 0])
        vowel = letter in VOWELS
        c[0] += 1
        c[1] += vowel
        c[2] += label
        c[3] += label and vowel
    return cells


def informative(n, v, abbreviated):
    return 0 < v < n and 0 < abbreviated < n


def split(cells):
    """(margins, observed a) of the cells that add to the statistic, in cell order."""
    margins, observed = [], []
    for cell in sorted(cells):
        n, v, abbreviated, a = cells[cell]
        if informative(n, v, abbreviated):
            margins.append((n, v, abbreviated))
            observed.append(a)
    return margins, observed


def ratio_terms(n, v, abbreviated, a):
    """ad / n and bc / n of one cell."""
    b, c = v - a, abbreviated - a
    return a * (n - v - c) / n, b * c / n


def log_ratio(r, s):
    if r > 0 and s > 0:
        return math.log(r / s)
    return math.inf if r > 0 else -math.inf if s > 0 else 0.0


def statistic(margins, a_counts):
    pairs = [ratio_terms(*m, a) for m, a in zip(margins, a_counts)]
    return log_ratio(math.fsum(r for r, _ in pairs), math.fsum(s for _, s in pairs))


def support(n, v, abbreviated):
    return range(max(0, abbreviated + v - n), min(abbreviated, v) + 1)


def chances(n, v, abbreviated, effect):
    """The chance of each a in support, with `effect` the log odds ratio."""
    logs = [math.log(math.comb(abbreviated, a)) + math.log(math.comb(n - abbreviated, v - a)) + effect * a
            for a in support(n, v, abbreviated)]
    top = max(logs)
    weights = [math.exp(x - top) for x in logs]
    total = math.fsum(weights)
    return [w / total for w in weights]


def draws(margins, effect, copies, rng):
    """log odds ratios of `copies` redeals of the labels within every cell.

    Cells with equal margins are drawn together as a multinomial."""
    lone, shared = [], []
    for (n, v, abbreviated), count in sorted(Counter(margins).items()):
        q = chances(n, v, abbreviated, effect)
        terms = [ratio_terms(n, v, abbreviated, a) for a in support(n, v, abbreviated)]
        if count == 1:
            lone.append((list(accumulate(q))[:-1], terms))
        else:
            tails = list(accumulate(q[::-1]))[::-1]
            shared.append((count, [(min(1.0, x / rest), r, s)
                                   for x, rest, (r, s) in zip(q, tails, terms)][:-1], terms[-1]))
    uniform, binomial = rng.random, rng.binomialvariate
    for _ in range(copies):
        top = bottom = 0.0
        for cumulative, terms in lone:
            r, s = terms[bisect_left(cumulative, uniform())]
            top += r
            bottom += s
        for left, steps, (last_r, last_s) in shared:
            for q, r, s in steps:
                got = binomial(left, q)
                top += got * r
                bottom += got * s
                left -= got
                if not left:
                    break
            top += left * last_r
            bottom += left * last_s
        yield log_ratio(top, bottom)


class Null:
    """The two-sided permutation null of one set of margins."""

    def __init__(self, margins, perms=PERMS, seed=NULL_SEED):
        self.values = list(draws(margins, 0.0, perms, random.Random(seed)))
        self.sizes = sorted(map(abs, self.values))

    def hits(self, value):
        return len(self.sizes) - bisect_left(self.sizes, abs(value) - SLACK)

    def p(self, value):
        return (1 + self.hits(value)) / (1 + len(self.sizes))

    def quantile(self, q):
        return t.t1663.quantile(self.sizes, q)


def below_alpha(null, margins, effect, copies, seed):
    return sum(null.p(x) < ALPHA for x in draws(margins, effect, copies, random.Random(seed)))


def reading(rows, perms=PERMS):
    """The pooled log odds ratio of some units against its own null."""
    cells = cells_of(rows)
    margins, observed = split(cells)
    out = {"units": len(rows), "cells": len(cells), "informative_cells": len(margins),
           "informative_units": sum(m[0] for m in margins)}
    if not margins:
        return {**out, "log_odds_ratio": None, "p": None}
    null = Null(margins, perms)
    value = statistic(margins, observed)
    expected = math.fsum(v * abbreviated / n for n, v, abbreviated in margins)
    return {**out, "log_odds_ratio": value, "hits": null.hits(value), "p": null.p(value),
            "null_abs_q95": null.quantile(95), "null_abs_q99": null.quantile(99),
            "abbreviated_before_vowel": sum(observed), "expected": expected}


def verdict(value):
    return "supported" if value < ALPHA else "refuted" if value > REFUTE else "mixed"


# the corpus and the committed counts

def check_pins():
    for name, digest in PINS.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")


def load(dl):
    """T1752's manuscripts and twins, after its checks."""
    check_pins()
    keys, entries = p.committed(ROOT / "results" / "t1752")
    return dict(zip(keys, p.designs_of(dl, keys, entries)))


def counts_record(manuscripts):
    rows, left_out = units(manuscripts)
    cells = cells_of(rows)
    out = {}
    for key, (ms, twins) in manuscripts.items():
        mine = [r for r in rows if r[0][0] == key]
        chosen = sorted(c for c in cells if c[0] == key and informative(*cells[c][:3]))
        out[key] = {
            "language": ms["language"], "twins": len(twins), "units": len(mine),
            "units_line_first": sum(r[0][3] == LINE_FIRST for r in mine),
            "units_left_out": left_out[key],
            "units_before_vowel": sum(r[2] in VOWELS for r in mine),
            "units_abbreviated": sum(r[1] for r in mine),
            "next_first_letters": dict(sorted(Counter(r[2] for r in mine).items())),
            "cells": sum(c[0] == key for c in cells), "informative_cells": len(chosen),
            "informative_units": sum(cells[c][0] for c in chosen),
            # page, twin number, place, tokens, before a vowel, abbreviated
            "informative": [[*c[1:], *cells[c][:3]] for c in chosen]}
    return out


def margins_of(out, keys=None):
    record = t.load_json(out, "counts.json")
    return [tuple(row[3:6]) for key in sorted(keys or record) for row in record[key]["informative"]]


def counts(dl, out):
    t.dump(out, "counts.json", counts_record(load(dl)))


def checked(dl, out):
    """The manuscripts, their units and cells, after checking them against the committed counts."""
    manuscripts = load(dl)
    if counts_record(manuscripts) != t.load_json(out, "counts.json"):
        raise ValueError("counts differ from the committed file")
    rows, _ = units(manuscripts)
    return manuscripts, rows


# gates

def size(out):
    check_pins()
    margins = margins_of(out)
    false = below_alpha(Null(margins), margins, 0.0, COPIES, SIZE_SEED)
    t.dump(out, "size.json", {"copies": COPIES, "below_alpha": false, "most": MOST_FALSE,
                              "pass": false <= MOST_FALSE})


def needed_effect(null, margins):
    """The smallest log odds ratio, to .001, with which NEED_COPIES copies pass."""
    low, high = EFFECT, 2 * EFFECT
    while below_alpha(null, margins, high, COPIES, FORECAST_SEED) < NEED_COPIES:
        low, high = high, 2 * high
    while high - low > 0.001:
        middle = (low + high) / 2
        if below_alpha(null, margins, middle, COPIES, FORECAST_SEED) < NEED_COPIES:
            low = middle
        else:
            high = middle
    return high


def forecast(out):
    gates(out, ("size",))
    check_pins()
    margins = margins_of(out)
    null = Null(margins)
    passed = below_alpha(null, margins, EFFECT, COPIES, FORECAST_SEED)
    data = {"copies": COPIES, "log_odds_ratio": EFFECT, "below_alpha": passed, "need": NEED_COPIES,
            "pass": passed >= NEED_COPIES, "informative_cells": len(margins),
            "informative_units": sum(m[0] for m in margins), "null_abs_q95": null.quantile(95),
            "null_abs_q99": null.quantile(99)}
    if not data["pass"]:
        data["log_odds_ratio_needed"] = needed_effect(null, margins)
    t.dump(out, "forecast.json", data)


def gates(out, names):
    for name in names:
        if not t.load_json(out, f"{name}.json")["pass"]:
            raise SystemExit(f"{name} missed its bar, so nothing more is run")


def plant(rows, effect, rng):
    """The rows with each cell's labels redealt at log odds ratio `effect`, keeping its total."""
    by_cell = {}
    for i, row in enumerate(rows):
        by_cell.setdefault(row[0], []).append(i)
    labels = [row[1] for row in rows]
    for cell in sorted(by_cell):
        ids = by_cell[cell]
        vowels = [i for i in ids if rows[i][2] in VOWELS]
        others = [i for i in ids if rows[i][2] not in VOWELS]
        n, v, abbreviated = len(ids), len(vowels), sum(labels[i] for i in ids)
        if not informative(n, v, abbreviated):
            continue
        a = rng.choices(support(n, v, abbreviated), chances(n, v, abbreviated, effect))[0]
        ones = set(rng.sample(vowels, a)) | set(rng.sample(others, abbreviated - a))
        for i in ids:
            labels[i] = int(i in ones)
    return [(row[0], label, row[2], row[3]) for row, label in zip(rows, labels)]


def control(dl, out):
    gates(out, ("size", "forecast"))
    _, rows = checked(dl, out)
    margins = margins_of(out)
    null = Null(margins)
    rng = random.Random(CONTROL_SEED)
    values = []
    for _ in range(DRAWS):
        got, a_counts = split(cells_of(plant(rows, EFFECT, rng)))
        if got != margins:
            raise ValueError("a planted copy changed the margins")
        values.append(statistic(got, a_counts))
    passed = sum(null.p(x) < ALPHA for x in values)
    t.dump(out, "control.json", {"copies": DRAWS, "log_odds_ratio": EFFECT, "values": values,
                                 "below_alpha": passed, "need": NEED_DRAWS, "pass": passed >= NEED_DRAWS})


def score(dl, out):
    gates(out, ("size", "forecast", "control"))
    _, rows = checked(dl, out)
    deciding = reading(rows)
    t.dump(out, "score.json", {"deciding": deciding, "verdict": verdict(deciding["p"])})


# readings that do not decide

def letters_of(rows, perms=PERMS, seed=LETTER_SEED):
    """Chi-square of the abbreviated count over the next word's first letter, within the same cells."""
    cells = {}
    for cell, label, letter, _ in rows:
        cells.setdefault(cell, []).append((label, letter))
    used = []
    for cell in sorted(cells):
        labels = [x for x, _ in cells[cell]]
        if 0 < sum(labels) < len(labels) and len({x for _, x in cells[cell]}) > 1:
            used.append(cells[cell])
    expected, spread = Counter(), Counter()
    for cell in used:
        n, ones = len(cell), sum(x for x, _ in cell)
        for letter, k in sorted(Counter(x for _, x in cell).items()):
            expected[letter] += ones * k / n
            spread[letter] += ones * (n - ones) * k * (n - k) / (n * n * (n - 1))
    kept = sorted(x for x in spread if spread[x] >= MIN_LETTER_V)
    where = {x: i for i, x in enumerate(kept)}
    rare = len(kept)
    e, v = [0.0] * (rare + 1), [0.0] * (rare + 1)
    for x in sorted(expected):
        e[where.get(x, rare)] += expected[x]
        v[where.get(x, rare)] += spread[x]
    groups = [i for i in range(rare + 1) if v[i] > 0]

    def chi(observed):
        return math.fsum((observed[i] - e[i]) ** 2 / v[i] for i in groups)

    observed = [0] * (rare + 1)
    for cell in used:
        for label, letter in cell:
            observed[where.get(letter, rare)] += label
    value = chi(observed)
    # redraw whichever form is the fewer in a cell, then take the rest from the cell's totals
    fixed, drawn = [0] * (rare + 1), []
    for cell in used:
        ids = [where.get(x, rare) for _, x in cell]
        ones = sum(x for x, _ in cell)
        if 2 * ones <= len(ids):
            drawn.append((ids, ones, 1))
        else:
            for i in ids:
                fixed[i] += 1
            drawn.append((ids, len(ids) - ones, -1))
    rng, hits = random.Random(seed), 0
    for _ in range(perms):
        got = fixed[:]
        sample = rng.sample
        for ids, k, sign in drawn:
            for i in sample(ids, k):
                got[i] += sign
        hits += chi(got) >= value - SLACK
    names = kept + ["rare"]
    return {"informative_cells": len(used), "letters": len(groups), "chi_square": value, "hits": hits,
            "p": (1 + hits) / (1 + perms),
            "z_by_letter": {names[i]: (observed[i] - e[i]) / math.sqrt(v[i]) for i in groups}}


def types_held(rows, perms=PERMS, seed=TYPE_SEED):
    """The vowel mark shuffled among each manuscript's next-word types, tokens staying beside their word."""
    cells = cells_of(rows)
    weight, vowel = {}, {}
    for cell, label, letter, name in rows:
        n, _, abbreviated, _ = cells[cell]
        if 0 < abbreviated < n:
            kind = (cell[0], name, letter)
            weight[kind] = weight.get(kind, 0.0) + label - abbreviated / n
            vowel[kind] = letter in VOWELS
    groups = {}
    for kind in sorted(weight):
        groups.setdefault(kind[0], []).append(kind)
    lists = [([weight[k] for k in kinds], sum(vowel[k] for k in kinds)) for _, kinds in sorted(groups.items())]
    value = math.fsum(weight[k] for k in sorted(weight) if vowel[k])
    centre = math.fsum(math.fsum(w) * k / len(w) for w, k in lists)
    rng = random.Random(seed)
    null = [math.fsum(math.fsum(rng.sample(w, k)) for w, k in lists) - centre for _ in range(perms)]
    hits = sum(abs(x) >= abs(value - centre) - SLACK for x in null)
    return {"next_word_types": len(weight), "vowel_types": sum(vowel.values()),
            "observed_minus_expected": value - centre, "hits": hits, "p": (1 + hits) / (1 + perms),
            "null_abs_q95": t.t1663.quantile(sorted(map(abs, null)), 95)}


def normal_test(rows):
    """The Mantel-Haenszel z of some units."""
    top, spread = [], []
    for n, v, abbreviated, a in cells_of(rows).values():
        if informative(n, v, abbreviated):
            top.append(a - v * abbreviated / n)
            spread.append(v * (n - v) * abbreviated * (n - abbreviated) / (n * n * (n - 1)))
    return math.fsum(top) / math.sqrt(math.fsum(spread))


def phrase_copies(rows, copies=CLUSTER_COPIES, seed=CLUSTER_SEED):
    """Copies that pass when each twin and next-word type has its own lean, whatever its first letter."""
    by_cell = {}
    for i, row in enumerate(rows):
        by_cell.setdefault(row[0], []).append(i)
    phrase = [(row[0][0], row[0][2], row[3]) for row in rows]
    mixed = []
    for cell in sorted(by_cell):
        ids = by_cell[cell]
        ones = sum(rows[i][1] for i in ids)
        if 0 < ones < len(ids):
            mixed.append((ids, ones))
    names = sorted(set(phrase))
    rng = random.Random(seed)
    passed, sizes = 0, []
    for _ in range(copies):
        lean = {name: rng.gauss(0, CLUSTER_SD) for name in names}
        labels = [row[1] for row in rows]
        for ids, ones in mixed:
            odds = ones / (len(ids) - ones)
            q = [1 / (1 + math.exp(-lean[phrase[i]]) / odds) for i in ids]
            while True:  # rejecting draws with the wrong total keeps the cell's total
                hit = [rng.random() < x for x in q]
                if sum(hit) == ones:
                    break
            for i, h in zip(ids, hit):
                labels[i] = int(h)
        z = normal_test([(row[0], x, row[2], row[3]) for row, x in zip(rows, labels)])
        sizes.append(abs(z))
        passed += abs(z) > Z_ALPHA
    return {"copies": copies, "lean_sd": CLUSTER_SD, "below_alpha": passed,
            "median_abs_z": sorted(sizes)[copies // 2], "max_abs_z": max(sizes)}


def sides(dl, out):
    observed = t.load_json(out, "score.json")["deciding"]
    manuscripts, rows = checked(dl, out)

    def only(keep):
        return reading([r for r in rows if keep(r)])

    def reread(**options):
        return reading(units(manuscripts, **options)[0])

    languages = sorted({ms["language"] for ms, _ in manuscripts.values()})
    data = {
        "first_letter_in_full": letters_of(rows),
        "next_word_type_held": types_held(rows),
        "phrase_leans": phrase_copies(rows),
        "mantel_haenszel_z": normal_test(rows),
        "deciding_log_odds_ratio": observed["log_odds_ratio"],
        "per_manuscript": {k: only(lambda r: r[0][0] == k) for k in manuscripts},
        "without_H1": only(lambda r: r[0][0] != "H1"),
        "by_language": {x: only(lambda r: manuscripts[r[0][0]][0]["language"] == x) for x in languages},
        "line_first_only": only(lambda r: r[0][3] == LINE_FIRST),
        "mid_line_only": only(lambda r: r[0][3] == MID_LINE),
        "lines_of_4_words_or_more": reread(min_words=t.MIN_WORDS),
        "next_word_as_written": reread(written=True),
        "initial_j_and_v_read_as_i_and_u": reread(spelling=True),
    }
    t.dump(out, "sides.json", data)


def check():
    check_pins()
    word = lambda form, abbreviated=False, expansion=None: (form, abbreviated, expansion)
    assert first_letter(word("ende")) == "e" and first_letter(word("\u00fcber")) == "u"
    assert first_letter(word("\u204a", True, "ende")) == "e" and first_letter(word("\u204a", True)) is None
    assert first_letter(word("\u204a", True, "ende"), written=True) is None
    assert first_letter(word("d\u0113", True, "den")) == "d" and first_letter(word(None)) is None
    assert first_letter(word("jn")) == "j" and first_letter(word("jn"), spelling=True) == "i"
    assert first_letter(word("vte"), spelling=True) == "u" and first_letter(word("van"), spelling=True) == "v"
    assert verdict(0.001) == "supported" and verdict(0.01) == "mixed" and verdict(0.05) == "mixed"
    assert verdict(0.0501) == "refuted"
    # line-final tokens are left out, line-first and mid-line are told apart, both line lengths count
    lines = [(0, [word("de"), word("d\u0113", True, "de"), word("aen"), word("de")]),
             (1, [word("de"), word("\u204a", True)])]
    rows, left = units({"m": ({"lines": lines}, {"de": (1, 1)})})
    assert [(r[0], r[1], r[2], r[3]) for r in rows] == [
        (("m", 0, 0, 0), 0, "d", "de"), (("m", 0, 0, 1), 1, "a", "aen")] and left["m"] == 1
    assert len(units({"m": ({"lines": lines}, {"de": (1, 1)})}, min_words=3)[0]) == 2
    # the Mantel-Haenszel ratio of two tables worked by hand
    margins = [(10, 5, 4), (20, 8, 10)]
    value = statistic(margins, [3, 6])
    assert abs(value - math.log((3 * 4 / 10 + 6 * 8 / 20) / (2 * 1 / 10 + 2 * 4 / 20))) < 1e-12
    # the multinomial draws against shuffled labels, with repeated and lone margins
    margins = [(6, 3, 2)] * 7 + [(9, 4, 5), (5, 2, 2)]
    rng = random.Random(1)
    shuffled = []
    for _ in range(20000):
        a_counts = []
        for n, v, ones in margins:
            labels = [1] * ones + [0] * (n - ones)
            rng.shuffle(labels)
            a_counts.append(sum(labels[:v]))
        shuffled.append(statistic(margins, a_counts))
    drawn = list(draws(margins, 0.0, 20000, random.Random(2)))
    for cut in (-1.0, -0.3, 0.0, 0.3, 1.0):
        gap = sum(x <= cut + SLACK for x in shuffled) - sum(x <= cut + SLACK for x in drawn)
        assert abs(gap) / 20000 < 0.02, (cut, gap)
    q = chances(10, 5, 4, 0.0)
    assert abs(q[0] - math.comb(6, 5) / math.comb(10, 5)) < 1e-12 and abs(sum(q) - 1) < 1e-12
    # a planted effect is recovered through the whole path, and margins stay
    rows = [((("m", i, 0, 1)), int(j < 20), "a" if j % 2 else "d", "w") for i in range(100) for j in range(40)]
    got, a_counts = split(cells_of(plant(rows, 0.8, random.Random(3))))
    assert got == split(cells_of(rows))[0] == [(40, 20, 20)] * 100
    assert abs(statistic(got, a_counts) - 0.8) < 0.12
    assert reading(plant(rows, 0.8, random.Random(3)), 500)["p"] < ALPHA
    flat = reading(rows, 500)
    assert flat["log_odds_ratio"] == 0 and flat["p"] == 1
    # the side readings: a letter effect is found, and classes shuffled over many types keep it
    rows = [(("m", i, 0, 1), int((j % 2 and j % 8 != 1) or j % 16 == 0), "a" if j % 2 else "d",
             f"{'a' if j % 2 else 'd'}{j % 10}") for i in range(30) for j in range(40)]
    assert letters_of(rows, 200)["p"] < 0.01 and types_held(rows, 500)["p"] < 0.05
    assert normal_test(rows) > Z_ALPHA
    assert phrase_copies(rows, copies=20)["below_alpha"] <= 20
    print("check passed")


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    if phase == "check":
        check()
    else:
        {"counts": counts, "size": size, "forecast": forecast, "control": control, "score": score,
         "sides": sides}[phase](*args)
