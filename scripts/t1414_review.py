"""Recount using the reviewed paragraph folds, score and cutoffs."""
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1414_blind as first

DRAWS = 5000
TOP, BOTTOM = 20, 50
MARKS = ("comma", "alternate", "gap", "any")


def split(body, keep):
    def choice(match):
        a, colon, _ = match[1].partition(":")
        return a + ("!" if colon else "")

    body = re.sub(r"\[([^\]]*)\]", choice, body).replace("<->", ".~.")
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", body)
    for piece in re.finditer(r"[^.,]+", body):
        value = piece[0].replace("!", "")
        if not re.fullmatch("[a-z]+", value):
            continue
        before, after = body[:piece.start()], body[piece.end():]
        flags = (before.endswith(",") or after.startswith(","), "!" in piece[0],
                 before.rstrip(".").endswith("~") or after.lstrip(".").startswith("~"))
        signs = tuple(re.findall("c[tfkp]h|[cs]h|.", value))
        yield first.Token(value, signs, flags + (any(flags),))


def load(rows, keep):
    b_pages = set()
    last = None
    para = -1
    for row in rows:
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=B", row)
        if header:
            b_pages.add(header[1])
        m = re.match(r"<((f\d+[rv]\d?)\.\d+),([@+*=~&]?)P\w?>\s*(.*)", row)
        if not m or m[2] not in b_pages:
            continue
        words = tuple(split(m[4], keep))
        if words:
            para += int(m[2] != last or m[3] == "@" or "<%>" in m[4])
            last = m[2]
            yield first.Line(last, m[1], para, words)


class Table:
    def __init__(self):
        self.cells, self.context, self.response = Counter(), Counter(), Counter()

    def put(self, key, value):
        self.cells[key, value] += 1
        self.context[key] += 1
        self.response[value] += 1

    def term(self, key, value, linked):
        if not self.context[key]:
            return 0.0
        k = len(self.response)
        prior = (2*self.response[value]+1)/(2*self.response.total()+k)
        post = (2*self.cells[key, value]+1)/(2*self.context[key]+k)
        return math.log(post/prior if linked else prior/post)


def score(lines, folded=True):
    freq = Counter(w.signs for row in lines for w in row.words)
    tables = [[Table() for _ in range(3)] for _ in range(2)]
    for row in lines:
        left, across, right = tables[row.para % 2 if folded else 0]
        for pos, (u, v) in enumerate(zip(row.words, row.words[1:])):
            a, b = u.signs[-1], v.signs[0]
            across.put(a, b)
            if pos:
                right.put(a, b)
            if pos+2 < len(row.words):
                left.put(b, a)
    result = {}
    for j, row in enumerate(lines):
        left, across, right = tables[(row.para+1) % 2 if folded else 0]
        for i, (u, t, v) in enumerate(zip(row.words, row.words[1:], row.words[2:]), 1):
            if freq[t.signs] == 1:
                x, y = u.signs[-1], v.signs[0]
                result[j, i] = (left.term(t.signs[0], x, False)
                                + across.term(x, y, True) + right.term(t.signs[-1], y, False))
    return result


def cut(scores):
    values = sorted(scores.values())
    lo = values[len(values)*BOTTOM//100]
    hi = values[len(values)*(100-TOP)//100]
    labels = {k: "H" if v >= hi else "L" for k, v in scores.items() if v >= hi or v < lo}
    return labels, lo, hi


def measure(rows, ratio, rng, draws):
    pages = defaultdict(list)
    groups = defaultdict(list)
    for page, band, value in rows:
        pages[page].append((band == "H", value))
        groups[band].append(value)
    high, low = groups["H"], groups["L"]
    a, b = mean(high), mean(low)
    effect = a/max(1e-9, b) if ratio else a-b
    # With fixed totals, both statistics increase with the high group sum.
    observed = sum(high)
    blocks = []
    for block in pages.values():
        tags, values = zip(*block)
        active = [i for i, v in enumerate(values) if v]
        blocks.append((tags, values, active))
    hits = 0
    for _ in range(draws):
        total = 0
        for tags, values, active in blocks:
            sample = list(tags)
            rng.shuffle(sample)
            for i in active:
                if sample[i]:
                    total += values[i]
        hits += total >= observed
    return (len(high), len(low), sum(high), sum(low), a, b, effect, hits, (hits+1)/(draws+1))


def audit(mode, lines, scores, labels, baseline):
    count = Counter(labels.values())
    metrics = list(first.widths(lines, labels))
    band = Counter(tag for _, tag, _ in metrics)
    mixed = sum({labels.get((j, i)) for i in range(len(lines[j].words))} >= {"H","L"}
                for j, _, _ in metrics)
    keys = {(lines[j].locus, i): tag for (j, i), tag in labels.items()}
    changed = sum(keys.get(k) != baseline.get(k) for k in keys.keys() | baseline.keys())
    return (mode, len(scores), count["H"], count["L"], changed, len(metrics),
            band["H"], band["L"], mixed, band["-"])


def run(data, out):
    raw = (data/"ZL3b-n.txt").read_text().splitlines()
    blind = list(first.parse(raw))
    base = first.rank(blind)
    old = first.bands(base)
    ref = {(blind[j].locus, i): t for (j, i), t in old.items()}
    stages = [audit("blind", blind, base, old, ref)]
    summaries, pools, tokens, excess, ties = [], [], [], [], []
    for mode in ("keep", "delete"):
        lines = list(load(raw, mode == "keep"))
        scores = score(lines)
        labels, lo, hi = cut(scores)
        if mode == "keep":
            for title, values in [("parse", first.rank(lines)), ("tables", score(lines, False)),
                                  ("folds", scores)]:
                stages.append(audit(title, lines, values, first.bands(values), ref))
        stages.append(audit(mode, lines, scores, labels, ref))
        pools.append((mode, len({r.page for r in lines}), lines[-1].para+1, len(lines),
                      sum(len(r.words) for r in lines), len(scores), lo, hi,
                      len(scores)-len(labels)))
        for (j, i), value in scores.items():
            r = lines[j]
            record = (mode, r.locus, i, r.para, value, labels.get((j,i), "-"),
                      *map(int, r.words[i].marks))
            tokens.append(record)
            if value in (hi, lo):
                ties.append(record)
        units = []
        for j, tag, x in first.widths(lines, labels):
            r = lines[j]
            excess.append((mode, r.locus, r.para, tag, x))
            if tag != "-":
                units.append((r.page, tag, x))
        result = measure(units, False, random.Random(338), DRAWS)
        summaries.append((mode, "width", *result, DRAWS))
        # Start a separate stream for marks because the control is excluded.
        rng = random.Random(1414)
        for m, title in enumerate(MARKS):
            units = [(lines[j].page, tag, int(lines[j].words[i].marks[m]))
                     for (j, i), tag in labels.items()]
            summaries.append((mode, title, *measure(units, True, rng, DRAWS), DRAWS))
    fields = "braces locus index paragraph score band comma alternate gap any"
    first.write(out/"tokens.csv", fields, tokens)
    first.write(out/"cutoffs.csv", fields, ties)
    first.write(out/"lines.csv", "braces locus paragraph band excess", excess)
    first.write(out/"summary.csv",
                "braces metric n_high n_low sum_high sum_low high low effect hits p draws", summaries)
    first.write(out/"pools.csv",
                "braces pages paragraphs lines words scored median high_cut unclassified", pools)
    first.write(out/"stages.csv",
                "step scored high low changed_vs_blind middle high_lines low_lines mixed excluded", stages)


def test(mutate):
    check = first.require
    sample = "a,sh.[ch:s]<->c{k}h"
    kept, deleted = (list(split(sample, b)) for b in (True, False))
    check(kept[2].marks == (False, True, True, True) and kept[1].marks[0], "adjacency")
    check(kept[-1].signs == ("ckh",) and deleted[-1].signs == ("ch",), "braces")
    t = Table()
    t.put("a", "b")
    t.put("c", "d")
    check(t.term("a", "b", False) == math.log(2/3) and t.term("z", "a", True) == 0, "smoothing")
    toy = dict(enumerate([1, 2, 2, 3, 3]))
    check(cut(toy)[0] == {0:"L", 3:"H", 4:"L" if mutate else "H"}, "tie cutoffs")
    data = ["<f2r> $L=B", "<f2r.1,@P0> a.b.c", "<f2r.2,+P0> a.d.c", "<f2r.3,@P0> a.e.c"]
    lines = list(load(data, True))
    expected = (math.log(0.5), math.log(0.5), math.log((0.5/3.5)/(2.5/5.5)))
    check(all(math.isclose(a, b) for a, b in zip(score(lines).values(), expected))
          and len(score(lines)) == 3, "opposite fold")
    fixed = [(1, "H", 1), (2, "L", 0)]
    check(measure(fixed, True, random.Random(0), 4)[-2:] == (4, 1), "fixed pages")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
