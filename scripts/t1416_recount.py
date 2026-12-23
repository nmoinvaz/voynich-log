import math, os, random, re, statistics, sys

DATA = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
DRAWS = 20


def load(path, delete_braces):
    lines = {"A": [], "B": []}
    lang = None
    for row in open(path, encoding="latin-1"):
        head = re.match(r"<(f[0-9a-zA-Z]+)>\s", row)
        if head:
            found = re.search(r"\$L=(\w)", row)
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f[^.>]+\.[^,>]+,(..)\w?>\s+(.*)", row)
        if not locus or "P" not in locus.group(1) or lang not in lines:
            continue
        text = locus.group(2).replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if delete_braces:
            text = re.sub(r"\{[^}]*\}", "", text)
        text = text.replace("{", "").replace("}", "").lower()
        words = [w for w in re.split(r"[.,\s]+", text) if re.fullmatch(r"[a-z]+", w)]
        if words:
            lines[lang].append([tuple(re.findall(r"c[tkpf]h|ch|sh|[a-z]", w)) for w in words])
    return lines


def distance(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[-1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


CACHE = {}


def near(a, b):
    key = (a, b)
    if key not in CACHE:
        CACHE[key] = distance(a, b) <= 2
    return CACHE[key]


def corr(lines, skip_near):
    xs, ys = [], []
    for line in lines:
        for a, b in zip(line, line[1:]):
            if skip_near and near(a, b):
                continue
            xs.append(len(a))
            ys.append(len(b))
    return statistics.correlation(xs, ys), len(xs)


def measure(lines, seed, draws):
    raw, pairs = corr(lines, False)
    far, far_pairs = corr(lines, True)
    rng = random.Random(seed)
    null, null_far = [], []
    for _ in range(draws):
        shuffled = [rng.sample(line, len(line)) for line in lines]
        null.append(corr(shuffled, False)[0])
        null_far.append(corr(shuffled, True)[0])
    out = {"lines": len(lines), "words": sum(map(len, lines)), "pairs": pairs,
           "near_removed_pairs": far_pairs, "raw": raw,
           "excess": raw - statistics.fmean(null), "near": far - statistics.fmean(null_far),
           "se_excess": statistics.stdev(null) / math.sqrt(draws),
           "se_near": statistics.stdev(null_far) / math.sqrt(draws)}
    return out


def main(out_path):
    rows = ["loader,language,name,value"]
    for name, delete in (("keep_braces", False), ("delete_braces", True)):
        lines = load(DATA, delete)
        for lang in "AB":
            for key, value in measure(lines[lang], 1416, DRAWS).items():
                text = str(value) if isinstance(value, int) else f"{value:.6f}"
                rows.append(f"{name},{lang},{key},{text}")
    with open(out_path, "w") as f:
        f.write("\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main(sys.argv[1])
