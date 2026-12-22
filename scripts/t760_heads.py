"""T760: same-class gallows in consecutive paragraph heads. Plan: results/t760/plan.md.

Usage: t760_heads.py REPO BIBLES SCRIPTS DL {gate|score} [--mutate=class|expect|plant]
"""
import argparse
from collections import Counter
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
from itertools import permutations
from pathlib import Path
from random import Random
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t418a_recto_head import paragraphs, side
from t658_screen import BENCH

OUT = Path(__file__).resolve().parents[1] / "results/t760"
READINGS = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CLASSES = ("p", "t", "k", "f", "G", "N")
RARE = {132, 133, 156, 159, 176, 177, 180, 181, 183, 199, 216}  # ZL's codes for ornate gallows
NDRAW, NBOOT, COPIES, NEED, PLANT, SEED, PLANT_SEED = 10000, 2000, 20, 16, 1.3, 760, 7601


def check(ok, label):
    if not ok:
        raise ValueError(label)


def first_word(text):
    text = re.sub(r"<[^>]*>", "", text.replace("<->", "."))
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    return next((w for w in re.split(r"[.,]", text) if w), "?")


def classify(word, fault=None):
    """Class of the word's first glyph, or None when it is unreadable."""
    word = word.lstrip("{")
    code = re.match(r"(?:c)?@(\d+);", word)
    if code:
        return "G" if int(code[1]) in RARE else "N"
    if word[:1] == "?":
        return None
    for bench, gallows in BENCH.items():
        if word.startswith(bench):
            return gallows if fault == "class" else "G"
    return word[0] if word[0] in "ptkf" else "N"


def marked(path, pages=r"f\d+[rv]\d?"):
    """(language, page, head word, None, start, end) for every paragraph-text line."""
    lang, out = {}, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        header = re.match(rf"<({pages})>\s.*\$L=([AB])", raw)
        if header:
            lang[header[1]] = header[2]
            continue
        line = re.match(rf"<({pages})\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if line and lang.get(line[1]):
            out.append((lang[line[1]], line[1], first_word(line[2]), None, "<%>" in line[2], "<$>" in line[2]))
    return out


def heads(rows, fault=None):
    """language -> page -> [(class or None, head word)] in page order."""
    out = {"A": {}, "B": {}}
    for para in paragraphs(rows):
        row = rows[para[0]]
        if row[4]:
            out[row[0]].setdefault(row[1], []).append((classify(row[2], fault), row[2]))
    return out


def shape(classes):
    """Known heads and, for each, whether it follows the previous known head directly."""
    known, links, previous = [], [], False
    for c in classes:
        if c is not None:
            known.append(c)
            links.append(previous)
        previous = c is not None
    return known, links


def same(seq, links):
    return sum(link and a == b for a, b, link in zip(seq, seq[1:], links[1:]))


def expected(known, links, fault=None):
    n, m = len(known), sum(links)
    if not m:
        return 0.0
    tied = sum(c * (c if fault == "expect" else c - 1) for c in Counter(known).values())
    return m * tied / (n * (n - 1))


def cell_expected(known, links, a, b):
    n, m, c = len(known), sum(links), Counter(known)
    return m * c[a] * (c[b] - (a == b)) / (n * (n - 1)) if m else 0.0


def units(pages):
    """[(page, known classes, links)] for pages with at least one pair."""
    out = []
    for page, seq in pages.items():
        known, links = shape([c for c, _ in seq])
        if any(links):
            out.append((page, known, links))
    return out


def null_draws(data, ndraw=NDRAW):
    rng, totals = Random(SEED), []
    work = [(list(known), links) for _, known, links in data]
    for _ in range(ndraw):
        total = 0
        for seq, links in work:
            rng.shuffle(seq)
            total += same(seq, links)
        totals.append(total)
    return totals


def pvalue(obs, null):
    up = (1 + sum(v >= obs for v in null)) / (len(null) + 1)
    low = (1 + sum(v <= obs for v in null)) / (len(null) + 1)
    return min(1.0, 2 * min(up, low))


def interval(per_page):
    """Central 95% of sum O / sum E over page draws."""
    rng, n, values = Random(SEED), len(per_page), []
    for _ in range(NBOOT):
        pick = rng.choices(per_page, k=n)
        e = sum(x for _, x in pick)
        values.append(sum(o for o, _ in pick) / e if e else float("nan"))
    values.sort()
    return values[int(.025 * NBOOT)], values[int(.975 * NBOOT) - 1]


def score(data, observed, null):
    """observed: same-class count per page, in data's order."""
    per_page = [(o, expected(known, links)) for o, (_, known, links) in zip(observed, data)]
    o, e = sum(o for o, _ in per_page), sum(e for _, e in per_page)
    low, high = interval(per_page)
    return dict(pages=len(data), pairs=sum(sum(links) for _, _, links in data), o=o, e=e,
                oe=o / e if e else float("nan"), p=pvalue(o, null), low=low, high=high)


def arrangements(known, links):
    """Return dist(i, left, last): {same count: number of ways} to fill positions i onward."""
    @lru_cache(maxsize=None)
    def dist(i, left, last):
        if i == len(known):
            return {0: 1}
        out = Counter()
        for j, (cls, count) in enumerate(left):
            if count:
                rest = left[:j] + ((cls, count - 1),) + left[j + 1:]
                add = int(links[i] and cls == last)
                for k, ways in dist(i + 1, rest, cls).items():
                    out[k + add] += ways * count
        return dict(out)
    return dist, tuple(sorted(Counter(known).items()))


def tilted_mean(tables, weight):
    total = 0.0
    for table in tables:
        mass = {k: ways * weight ** k for k, ways in table.items()}
        total += sum(k * v for k, v in mass.items()) / sum(mass.values())
    return total


def solve(tables, target):
    low, high = 1e-6, 1.0
    while tilted_mean(tables, high) < target:
        high *= 2
        check(high < 1e9, "planted excess is out of reach")
    for _ in range(200):
        mid = (low + high) / 2
        low, high = (mid, high) if tilted_mean(tables, mid) < target else (low, mid)
    return high


def sample(dist, left, links, weight, rng):
    seq, last = [], None
    for i in range(len(links)):
        options = []
        for j, (cls, count) in enumerate(left):
            if count:
                rest = left[:j] + ((cls, count - 1),) + left[j + 1:]
                add = int(links[i] and cls == last)
                mass = count * weight ** add * sum(w * weight ** k for k, w in dist(i + 1, rest, cls).items())
                options.append((mass, cls, rest))
        _, last, left = rng.choices(options, weights=[o[0] for o in options])[0]
        seq.append(last)
    return seq


def plant(data, fault=None):
    """Weight giving PLANT times the expected count, and COPIES per-page same-class counts."""
    built = [arrangements(tuple(known), tuple(links)) for _, known, links in data]
    tables = [dist(0, left, None) for dist, left in built]
    e = sum(expected(known, links) for _, known, links in data)
    weight = 1.0 if fault == "plant" else solve(tables, PLANT * e)
    check(abs(tilted_mean(tables, weight) - PLANT * e) < 1e-6 * e, "tilt misses its target")
    rng = Random(PLANT_SEED)
    copies = []
    for _ in range(COPIES):
        copies.append([same(sample(dist, left, links, weight, rng), links)
                       for (dist, left), (_, known, links) in zip(built, data)])
    return weight, copies


def fixture(fault):
    words = "pol tol kol fol cthol ckhy cphy cfhy {cth}o {c@132;h}o {c@216;h}od {c@155;h}o @176;orain @183;ol ?ol shol".split()
    got = [classify(w, fault) for w in words]
    check(got == ["p", "t", "k", "f", "G", "G", "G", "G", "G", "G", "G", "N", "G", "G", None, "N"], "head classes")
    check(first_word("<%>{c@132;h}o<->dy.ol") == "{c@132;h}o" and first_word("<%>[t:k]shody,x") == "tshody", "first word")
    for seq in (["p", "p", "t", "p"], ["p", None, "p", "p", "N"]):
        known, links = shape(seq)
        every = [same(order, links) for order in permutations(known)]
        check(abs(expected(known, links, fault) - sum(every) / len(every)) < 1e-12, "expectation")
        total = sum(cell_expected(known, links, a, a) for a in CLASSES)
        check(abs(total - sum(every) / len(every)) < 1e-12, "cell expectation")
        dist, left = arrangements(tuple(known), tuple(links))
        check(dist(0, left, None) == dict(Counter(every)), "arrangement counts")
    known, links = shape(["p", "p", "t", "k", "p"])
    dist, left = arrangements(tuple(known), tuple(links))
    rng = Random(1)
    draws = [same(sample(dist, left, links, 3.0, rng), links) for _ in range(20000)]
    check(abs(sum(draws) / len(draws) - tilted_mean([dist(0, left, None)], 3.0)) < .02, "sampler")
    check(shape(["p", None, "t"])[1] == [False, False], "unreadable head breaks the chain")


def prepare(repo):
    result = {}
    for name, file in READINGS.items():
        pages = heads(marked(repo / "voynich_20261028/data" / file))
        for lg in "AB":
            data = units(pages[lg])
            result[name, lg] = pages[lg], data, null_draws(data)
    return result


def table(title, columns):
    print(f"\n## {title}\n")
    print("| " + " | ".join(columns.split()) + " |")
    print("|" + " --- |" * len(columns.split()))


def row(*cells):
    print("| " + " | ".join(map(str, cells)) + " |")


def f3(x):
    return f"{x:.3f}"


def gate(ready, fault):
    print("# T760 · Gate before any observed share")
    table("Heads and pages", "Reading Language Pages-with-heads Heads Unreadable Pages-with-pairs Pairs E E-share")
    for (name, lg), (pages, data, _) in ready.items():
        e, m = sum(expected(k, l) for _, k, l in data), sum(sum(l) for _, _, l in data)
        row(name, lg, len(pages), sum(map(len, pages.values())), sum(c is None for s in pages.values() for c, _ in s),
            len(data), m, f3(e), f3(e / m))
    table("Planted copies at 1.3 E", "Reading Language Copy O E O/E p Low High Detected")
    totals = []
    for (name, lg), (_, data, null) in ready.items():
        e, top = sum(expected(k, l) for _, k, l in data), ceiling(data)
        if PLANT * e > top:
            totals.append((name, lg, f3(top / e), "—", "—", "—", NEED, "untestable"))
            continue
        weight, hits, mean = detections(data, null, fault, name, lg)
        totals.append((name, lg, f3(top / e), f3(weight), f3(mean), hits, NEED, "passed" if hits >= NEED else "untestable"))
    table("Gate", "Reading Language Ceiling/E Weight Mean-O/E Detected Required Status")
    for t in totals:
        row(*t)
    print("\nCeiling is the largest count any exchange can reach. Above it the plant cannot be made.")
    status = {(t[0], t[1]): t[7] == "passed" for t in totals}
    table("Only pages where the exchange can change the count, a check", "Reading Language Pages E Ceiling/E Detected")
    for (name, lg), (_, data, _) in ready.items():
        part = [u for u in data if movable(u)]
        e, top = sum(expected(k, l) for _, k, l in part), ceiling(part)
        hits = detections(part, null_draws(part), fault)[1] if PLANT * e <= top else "—"
        row(name, lg, len(part), f3(e), f3(top / e), hits)
    return status


def counts_table(known, links):
    dist, left = arrangements(tuple(known), tuple(links))
    return dist(0, left, None)


def ceiling(data):
    return sum(max(counts_table(k, l)) for _, k, l in data)


def movable(unit):
    return len(counts_table(unit[1], unit[2])) > 1


def detections(data, null, fault, name=None, lg=None):
    """(weight, detected copies, mean O/E); rows are printed when the group is named."""
    weight, copies = plant(data, fault)
    hits, total = 0, 0.0
    for number, observed in enumerate(copies, 1):
        s = score(data, observed, null)
        hit = s["oe"] > 1 and s["p"] < .05
        hits += hit
        total += s["oe"]
        if name:
            row(name, lg, number, s["o"], f3(s["e"]), f3(s["oe"]), f"{s['p']:.4f}", f3(s["low"]), f3(s["high"]),
                "yes" if hit else "no")
    return weight, hits, total / COPIES


def call(passed, s):
    if not passed:
        return "untestable"
    if s["oe"] > 1 and s["p"] < .05:
        return "match"
    if s["oe"] < 1 and s["p"] < .05:
        return "avoid"
    return "independent" if s["low"] >= .8 and s["high"] <= 1.25 else "mixed"


def observed_counts(pages, data):
    return [same(*shape([c for c, _ in pages[page]])) for page, _, _ in data]


def measured(pages):
    data = units(pages)
    return score(data, observed_counts(pages, data), null_draws(data))


def first_and_later(pages):
    """The first-to-second pair under the page exchange, and pairs among later heads only."""
    pairs, rng = [], Random(SEED)
    for page, known, links in units(pages):
        first, second = pages[page][0][0], pages[page][1][0]
        if first is not None and second is not None:
            pairs.append((known, int(first == second), expected(known, links) / sum(links)))
    null = []
    for _ in range(NDRAW):
        total = 0
        for known, _, _ in pairs:
            a, b = rng.sample(known, 2)
            total += a == b
        null.append(total)
    o, e = sum(x for _, x, _ in pairs), sum(x for _, _, x in pairs)
    low, high = interval([(x, y) for _, x, y in pairs])
    opening = dict(pages=len(pairs), pairs=len(pairs), o=o, e=e, oe=o / e, p=pvalue(o, null), low=low, high=high)
    later = measured({page: seq[1:] for page, seq in pages.items()})
    return opening, later


def cells(row_label, s):
    row(*row_label, s["pages"], s["pairs"], s["o"], f3(s["e"]), f3(s["oe"]), f"{s['p']:.4f}", f3(s["low"]), f3(s["high"]))


STATS = "Pages Pairs O E O/E p Low High"


def report(repo, ready, passed):
    print("# T760 · Consecutive paragraph heads")
    main = {key: score(data, observed_counts(pages, data), null) for key, (pages, data, null) in ready.items()}
    print(f"\nDecision — A: {call(passed['ZL', 'A'], main['ZL', 'A'])}. B: {call(passed['ZL', 'B'], main['ZL', 'B'])}.")
    table("Same-class pairs", f"Reading Language {STATS} Call")
    for (name, lg), s in main.items():
        row(name, lg, s["pages"], s["pairs"], s["o"], f3(s["e"]), f3(s["oe"]), f"{s['p']:.4f}", f3(s["low"]),
            f3(s["high"]), call(passed[name, lg], s))
    table("Recto and verso, beside", f"Reading Language Side {STATS}")
    for (name, lg), (pages, _, _) in ready.items():
        for letter, label in (("r", "recto"), ("v", "verso")):
            cells((name, lg, label), measured({p: s for p, s in pages.items() if side(p)[1] == letter}))
    table("First head against the rest, beside", f"Reading Language Subset {STATS}")
    for (name, lg), (pages, _, _) in ready.items():
        opening, later = first_and_later(pages)
        cells((name, lg, "first to second"), opening)
        cells((name, lg, "later heads only"), later)
    table("Head classes by position", "Reading Language Position Heads " + " ".join(CLASSES))
    for (name, lg), (pages, _, _) in ready.items():
        for label, part in (("first", slice(0, 1)), ("later", slice(1, None))):
            counts = Counter(c for s in pages.values() for c, _ in s[part] if c is not None)
            n = sum(counts.values())
            row(name, lg, label, n, *[f3(counts[c] / n) for c in CLASSES])
    for (name, lg), (pages, data, _) in ready.items():
        obs = Counter()
        for page, _, _ in data:
            seq = [c for c, _ in pages[page]]
            obs.update((a, b) for a, b in zip(seq, seq[1:]) if a is not None and b is not None)
        table(f"Transitions, {name} {lg}: O, E, O/E", "Previous " + " ".join(CLASSES))
        for a in CLASSES:
            out = []
            for b in CLASSES:
                e = sum(cell_expected(k, l, a, b) for _, k, l in data)
                out.append(f"{obs[a, b]} / {e:.2f} / {obs[a, b] / e:.2f}" if e else f"{obs[a, b]} / 0 / —")
            row(a, *out)
    table("Heads with a rare-glyph code, which T328's loader drops", "Reading Language Heads With-code")
    for (name, lg), (pages, _, _) in ready.items():
        words = [w for s in pages.values() for _, w in s]
        row(name, lg, len(words), sum("@" in w for w in words))
    table("With the rosettes page, added after the result", f"Reading Language {STATS} Call")
    for name, file in READINGS.items():
        every = heads(marked(repo / "voynich_20261028/data" / file, r"f(?:\d+[rv]\d?|Ros)"))
        for lg in "AB":
            s = measured(every[lg])
            row(name, lg, s["pages"], s["pairs"], s["o"], f3(s["e"]), f3(s["oe"]), f"{s['p']:.4f}", f3(s["low"]),
                f3(s["high"]), call(passed[name, lg], s))
    print("\nThe loader's page pattern leaves out fRos. Its marked blocks sit around a diagram.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repo", type=Path)
    parser.add_argument("bibles")
    parser.add_argument("scripts")
    parser.add_argument("dl")
    parser.add_argument("mode", choices=("gate", "score"))
    parser.add_argument("--mutate", choices=("class", "expect", "plant"))
    args = parser.parse_args()
    fixture(args.mutate)
    ready = prepare(args.repo)
    with redirect_stdout(StringIO()) as buf:
        passed = gate(ready, args.mutate)
    if args.mode == "gate":
        print(buf.getvalue(), end="")
    else:
        check((OUT / "gate.md").read_text() == buf.getvalue(), "gate changed")
        report(args.repo, ready, passed)


if __name__ == "__main__":
    main()
