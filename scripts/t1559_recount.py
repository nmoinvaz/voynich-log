"""Recount of T600's controls. Usage: DL OUT [STEP ...]

With no STEP the parse of results/t1559/plan.md runs. Each STEP switches one open step to the
reviewed code's convention; `reviewed` switches all of them."""
import hashlib
import itertools
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

SIZE = 1000
DRAWS = 200
SHUFFLES = 20
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
STEPS = ("seed", "cumulative", "sample", "percentile", "shared", "nearest")
ON = set()


def clean(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<%>", "").replace("<$>", "").replace("<->", ".").replace("<~>", "")
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]


def load(path):
    pages = {}
    name = None
    for raw in path.read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            name = head[1]
            fields = dict(re.findall(r"\$(\w)=(\w+)", head[2]))
            pages[name] = {"hand": fields.get("H"), "quire": fields.get("Q"), "lines": []}
            continue
        locus = re.match(r"<(f\w+)\.\d+\w*,\W(\w)\w*>\s+(.*)", raw)
        if locus and locus[2] == "P":
            words = clean(locus[3])
            if words:
                pages[locus[1]]["lines"].append(words)
    return pages


def hand_pages(pages, hand):
    keyed = []
    for name, page in pages.items():
        folio = re.fullmatch(r"f(\d+)([rv])(\d*)", name)
        if folio and page["hand"] == hand and page["lines"]:
            keyed.append(((page["quire"], int(folio[1]), folio[2], int(folio[3] or 0)), page["lines"]))
    return [lines for _, lines in sorted(keyed, key=lambda item: item[0])]


def blocks(lines):
    out, block, room = [], [], SIZE
    for line in lines:
        while line:
            block.append(line[:room])
            line, room = line[room:], room - len(block[-1])
            if not room:
                out.append(block)
                block, room = [], SIZE
    return out


def mutual_information(firsts, seconds):
    n = len(firsts)
    left, right, joint = Counter(firsts), Counter(seconds), Counter(zip(firsts, seconds))
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def edge_excess(block):
    """Excess and the variance its shuffle mean adds."""
    firsts, seconds = [], []
    for line in block:
        for a, b in zip(line, line[1:]):
            firsts.append(GLYPH.findall(a)[-1])
            seconds.append(GLYPH.findall(b)[0])
    rng = random.Random(0)
    null = []
    mixed = seconds[:]
    for _ in range(SHUFFLES):
        if "sample" in ON:
            mixed = rng.sample(seconds, len(seconds))
        else:
            rng.shuffle(mixed)
        null.append(mutual_information(firsts, mixed))
    mean = sum(null) / SHUFFLES
    var = sum((x - mean) ** 2 for x in null) / (SHUFFLES - 1)
    return mutual_information(firsts, seconds) - mean, var / SHUFFLES


def ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i : j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    return out


def rho(values):
    x = ranks(values)
    mid = (len(values) + 1) / 2
    sxy = sum((i + 1 - mid) * (r - mid) for i, r in enumerate(x))
    sxx = sum((i + 1 - mid) ** 2 for i in range(len(values)))
    syy = sum((r - mid) ** 2 for r in x)
    return sxy / math.sqrt(sxx * syy) if syy else 0.0


def p_value(values):
    seen = rho(values)
    rng = random.Random(600)
    mixed = list(values)
    hits = 0
    for _ in range(2000):
        rng.shuffle(mixed)
        hits += rho(mixed) >= seen - 1e-9
    return (1 + hits) / 2001


def exact_null(n):
    """Distribution of rho over all n! orders, keyed by the sum of squared rank differences."""
    counts = Counter({(0, 0): 1})
    for i in range(n):
        step = Counter()
        for (used, total), c in counts.items():
            for j in range(n):
                if not used >> j & 1:
                    step[used | 1 << j, total + (i - j) ** 2] += c
        counts = step
    dist = Counter()
    for (_, total), c in counts.items():
        dist[1 - 6 * total / (n * (n * n - 1))] += c
    orders = math.factorial(n)
    cdf, p95 = 0, None
    for value in sorted(dist):
        cdf += dist[value]
        if cdf >= .95 * orders:
            p95 = value
            break

    def share(test):
        return sum(c for v, c in dist.items() if test(v)) / orders

    return {
        "lt_.3": share(lambda v: abs(v) < .3 - 1e-9),
        "lt_.65": share(lambda v: abs(v) < .65 - 1e-9),
        "ge_.6": share(lambda v: v >= .6 - 1e-9),
        "p95": p95,
        "sd": math.sqrt(sum(c * v * v for v, c in dist.items()) / orders),
    }


def pstdev(values):
    mean = sum(values) / len(values)
    return math.sqrt(sum((v - mean) ** 2 for v in values) / len(values))


def median(values):
    s = sorted(values)
    return (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2


def quantile(q):
    return lambda values: sorted(values)[int(q * len(values))]


def bootstrap_se(values, statistic):
    rng = random.Random(1559)
    return pstdev([statistic(rng.choices(values, k=len(values))) for _ in range(2000)])


def summary(draws):
    """draws: one list of (excess, variance) per draw."""
    rhos = [rho([e for e, _ in d]) for d in draws]
    out = {"n": len(draws), "rhos": rhos}
    middle, high = median, quantile(.95)
    if "percentile" in ON:
        middle = lambda values: sorted(values)[len(values) // 2]
        high = lambda values: sorted(values)[int(.95 * len(values)) - 1]
    for name, statistic in (("median", middle), ("p5", quantile(.05)), ("p95", high), ("sd", pstdev)):
        out[name] = {"value": statistic(rhos), "se": bootstrap_se(rhos, statistic)}
    for name, test in (
        ("abs_lt_.3", lambda r: abs(r) < .3 - 1e-9),
        ("abs_lt_.65", lambda r: abs(r) < .65 - 1e-9),
        ("ge_.6", lambda r: r >= .6 - 1e-9),
    ):
        hits = sum(map(test, rhos))
        out[name] = {"value": hits / len(rhos), "hits": hits}
    return out


def averaged(draws, pick):
    """Mean of the picked block values over draws, with its SE."""
    means, noise, count = [], 0.0, 0
    for d in draws:
        chosen = pick(d)
        means.append(sum(e for e, _ in chosen) / len(chosen))
        noise += sum(v for _, v in chosen) / len(chosen)
        count = len(chosen)
    mean = sum(means) / len(means)
    spread = pstdev(means) ** 2 / len(means) if len(means) > 1 else 0.0
    return {"value": mean, "se": math.sqrt(spread + noise / len(means) / count)}


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    ON.update(STEPS if sys.argv[3:] == ["reviewed"] else sys.argv[3:])
    if ON - set(STEPS):
        sys.exit(f"unknown step: {sorted(ON - set(STEPS))}")
    out.mkdir(parents=True, exist_ok=True)
    source = dl / "ivtff" / "ZL3b-n.txt"
    pages = load(source)
    result = {"sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "hands": {}}

    hands = {h: hand_pages(pages, h) for h in "123"}
    for h, own in hands.items():
        words = sum(len(line) for page in own for line in page)
        result["hands"][h] = {"pages": len(own), "words": words, "blocks": words // SIZE}

    first = [line for page in hands["1"] for line in page]
    second = [line for page in hands["2"] for line in page]
    count = result["hands"]["1"]["blocks"]

    rising = list(range(1, count + 1))
    result["known_answer"] = {
        "rho_up": rho(rising),
        "rho_down": rho(rising[::-1]),
        "p_up": p_value(rising),
        "p_down": p_value(rising[::-1]),
    }
    result["exact_null"] = exact_null(count)

    def measure(lines):
        return [edge_excess(b) for b in blocks(lines)]

    rng = random.Random(60001 if "seed" in ON else 6001)
    draws = []
    order = hands["1"][:]
    for _ in range(DRAWS):
        if "cumulative" not in ON:
            order = hands["1"][:]
        rng.shuffle(order)
        draws.append(measure([line for page in order for line in page]))
    result["shuffle"] = summary(draws)
    every = [e for d in draws for e, _ in d]
    result["shuffle"]["block_edge_mean"] = averaged(draws, lambda d: d)
    result["shuffle"]["block_edge_sd"] = {"value": pstdev(every), "se": bootstrap_se(every, pstdev)}

    by_length = {}
    for line in second:
        by_length.setdefault(len(line), []).append(line)
    pool = [word for line in second for word in line]
    starts = list(itertools.accumulate((len(line) for line in first), initial=0))

    def share(position):
        return .5 * min(position // SIZE, count - 1) / (count - 1)

    if ON:
        result["hand1_lines_without_a_same_length_hand2_line"] = [
            {"words": len(line), "block": start // SIZE + 1}
            for line, start in zip(first, starts)
            if len(line) not in by_length
        ]

    def by_line(rng):
        out = []
        for line, start in zip(first, starts):
            same = by_length.get(len(line))
            if "nearest" in ON:
                same = by_length[min(by_length, key=lambda k: (abs(k - len(line)), k))]
            out.append(rng.choice(same) if rng.random() < share(start) and same else line)
        return out

    def by_word(rng):
        return [
            [rng.choice(pool) if rng.random() < share(start + i) else w for i, w in enumerate(line)]
            for line, start in zip(first, starts)
        ]

    arms = {"planted_line": by_line, "planted_word": by_word}
    rngs = {name: random.Random(6000) for name in arms}
    if "shared" in ON:
        rngs = dict.fromkeys(arms, random.Random(6000))
    planted = {name: [] for name in arms}
    totals = {name: [] for name in arms}
    for _ in range(DRAWS):
        for name, plant in arms.items():
            lines = plant(rngs[name])
            totals[name].append(sum(map(len, lines)))
            planted[name].append(measure(lines))
    for name, draws in planted.items():
        result[name] = summary(draws)
        if ON:
            result[name]["words_per_draw"] = [min(totals[name]), max(totals[name])]
            result[name]["blocks_per_draw"] = [min(map(len, draws)), max(map(len, draws))]
        result[name]["mean_edge_by_block"] = [averaged(draws, lambda d, b=b: [d[b]]) for b in range(count)]

    result["hand2_mean"] = averaged([measure(second)], lambda d: d)
    (out / "counts.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main()
