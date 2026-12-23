"""The 12 traits, texts and layout behind T450, rewritten from the reviewed conventions (no imports)."""
import collections
import html
import math
import os
import random
import re
import statistics
import unicodedata

HOME = os.path.expanduser("~/Source/")
DL = HOME + "voynich-log/dl/"
ZL = DL + "ivtff/ZL3b-n.txt"
TIMM = HOME + "voynich-research/voynich_phase6/data/timm_generated_text.txt"
SIGN = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
KEYS = ["edge", "R", "reset", "wordmi", "near", "oneedit", "halves", "drift", "types",
        "MF", "CV", "Rlast"]
FLOOR = {"edge": .02, "R": .02, "reset": .15, "wordmi": .01, "near": .05, "oneedit": .03,
         "halves": .03, "types": 300, "MF": .03, "CV": .03, "Rlast": .03}
SEED = 448


def signs(word):
    return tuple(SIGN.findall(word))


def voynich(language):
    """Pages -> paragraphs -> lines -> words."""
    current, pages, last = {}, [], None
    for raw in open(ZL, encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            current[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not locus or current.get(locus[1]) != language:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[3]).replace("<->", ".")
        opens = "<%>" in text or locus[2] == "@"
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        words = [signs(w) for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
        if not words:
            continue
        if locus[1] != last:
            pages.append([])
            last = locus[1]
        if opens or not pages[-1]:
            pages[-1].append([])
        pages[-1][-1].append(words)
    return pages


def latin_norm(word):
    return re.sub(r"[^a-z]", "", word.lower().replace("j", "i").replace("v", "u"))


def bible():
    raw = open(DL + "bible/Latin.xml", encoding="utf-8").read()
    words = []
    for segment in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        text = unicodedata.normalize("NFC", html.unescape(segment).lower())
        run = ""
        for ch in text + " ":
            if unicodedata.category(ch)[0] in "LM":
                run += ch
            elif run:
                words.append(run)
                run = ""
        if len(words) >= 60000:
            break
    return [tuple(w) for w in map(latin_norm, words) if w]


def pliny():
    folder = DL + "pliny/"
    name = sorted(f for f in os.listdir(folder) if f.endswith(".xml"))[0]
    raw = open(folder + name, encoding="utf-8").read()
    body = re.sub(r"<note.*?</note>", " ", raw[raw.find("<body"):], flags=re.S)
    found = re.findall(r"[A-Za-z]+", re.sub(r"<[^>]+>", " ", body))
    return [tuple(w) for w in map(latin_norm, found) if w]


def timm():
    return [signs("".join(SIGN.findall(w)))
            for line in open(TIMM) if not line.startswith("#") for w in line.split()]


def flat_words(text):
    return [w for page in text for para in page for line in para for w in line]


def page_words(text):
    return [[w for para in page for line in para for w in line] for page in text]


def page_lines(text):
    return [[line for para in page for line in para] for page in text]


def mean_length(words):
    return sum(map(len, words)) / len(words)


def pour(stream, template, scale):
    out, at = [], 0
    for page in template:
        counts = []
        for para in page:
            body = para[:-1] if len(para) > 1 else para
            width = sum(sum(map(len, line)) for line in body) / len(body)
            counts.append((sum(map(len, para)), width))
        if at + sum(n for n, _ in counts) > len(stream):
            break
        built = []
        for n, width in counts:
            lines, line, used = [], [], 0
            for word in stream[at:at + n]:
                if line and used + len(word) > width * scale:
                    lines.append(line)
                    line, used = [], 0
                line.append(word)
                used += len(word)
            lines.append(line)
            built.append(lines)
            at += n
        out.append(built)
    return out


def layout(stream, language, template):
    skip = 30000 if language == "B" and len(stream) > 200000 else 0
    scale = mean_length(stream[:20000]) / mean_length(flat_words(template))
    return pour(stream[skip:], template, scale)


def mi(pairs):
    n = len(pairs)
    left = collections.Counter(a for a, _ in pairs)
    right = collections.Counter(b for _, b in pairs)
    joint = collections.Counter(pairs)
    return sum(c / n * math.log2(c * n / (left[a] * right[b])) for (a, b), c in joint.items())


def pair_excess(pairs):
    firsts = [a for a, _ in pairs]
    total = 0
    for seed in range(5):
        seconds = [b for _, b in pairs]
        random.Random(seed).shuffle(seconds)
        total += mi(list(zip(firsts, seconds)))
    return mi(pairs) - total / 5


def entropy(items):
    n = len(items)
    return -sum(c / n * math.log2(c / n) for c in collections.Counter(items).values())


def edge(text):
    pages = page_words(text)

    def joins(ps):
        return [(p[i][-1], p[i + 1][0]) for p in ps for i in range(len(p) - 1)]

    total = 0
    for seed in range(5):
        rng = random.Random(seed)
        total += mi(joins([rng.sample(p, len(p)) for p in pages]))
    return mi(joins(pages)) - total / 5


def line_reset(text, rng):
    inside = [(a[-1], b[0]) for page in text for para in page for line in para
              for a, b in zip(line, line[1:])]
    across = [(a[-1][-1], b[0][0]) for page in text for para in page
              for a, b in zip(para, para[1:]) if a and b]
    n = min(len(inside), len(across))
    top = sum(pair_excess(rng.sample(across, n)) for _ in range(20)) / 20
    bottom = sum(pair_excess(rng.sample(inside, n)) for _ in range(20)) / 20
    return top / bottom


def word_pair(text, rng):
    pairs = [(a, b) for page in text for para in page for line in para
             for a, b in zip(line, line[1:])]
    n = min(4000, len(pairs))
    return sum(pair_excess(rng.sample(pairs, n)) for _ in range(10)) / 10


def differ_once(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long = sorted((a, b), key=len)
    return any(long[:i] + long[i + 1:] == short for i in range(len(long)))


def repeat_share(pages):
    hits = total = 0
    for page in pages:
        for line in page:
            for i, word in enumerate(line):
                hits += any(x == word for x in line[max(0, i - 1):i]) or any(
                    differ_once(word, x) for x in line[max(0, i - 3):i])
                total += 1
    return hits / total


def near(text, rng):
    pages = page_lines(text)
    observed = repeat_share(pages)
    total = 0
    for _ in range(20):
        mixed = []
        for page in pages:
            words = [w for line in page for w in line]
            rng.shuffle(words)
            feed = iter(words)
            mixed.append([[next(feed) for _ in line] for line in page])
        total += repeat_share(mixed)
    return observed / (total / 20) - 1


def one_edit(text, repeated_only=True):
    counts = collections.Counter(flat_words(text)[:10000])
    buckets = collections.defaultdict(set)
    for t in counts:
        buckets[t].add(t)
        for i in range(len(t)):
            buckets[t[:i] + t[i + 1:]].add(t)
    chosen = [t for t, c in counts.items() if c >= (2 if repeated_only else 1)]
    have = 0
    for t in chosen:
        close = set(buckets.get(t, ()))
        for i in range(len(t)):
            close |= buckets.get(t[:i] + t[i + 1:], set())
        have += any(differ_once(t, u) for u in close)
    return have / len(chosen)


def halves(text):
    split = [(w[:len(w) // 2], w[len(w) // 2:]) for w in flat_words(text) if len(w) >= 4]
    if not split:
        return math.nan
    return pair_excess(split) / min(entropy([a for a, _ in split]), entropy([b for _, b in split]))


def ranks(values, average=False):
    """Ties are broken by position, as the reviewed code does, unless average is set."""
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and values[order[end + 1]] == values[order[start]]:
            end += 1
        for at, k in enumerate(order[start:end + 1], start):
            out[k] = (start + end) / 2 if average else at
        start = end + 1
    return out


def pearson(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    top = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return top / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** .5


def divergence(a, b, order):
    na, nb = sum(a.values()), sum(b.values())
    total = 0
    for key in order(set(a) | set(b)):
        p, q = a[key] / na, b[key] / nb
        m = (p + q) / 2
        total += (p * math.log2(p / m) if p else 0) + (q * math.log2(q / m) if q else 0)
    return total / 2


def drift(text, order=sorted, average=False):
    """order=list keeps the set's own order, as the reviewed code does."""
    rng = random.Random(5)
    counts = [collections.Counter(rng.sample(p, 80)) for p in page_words(text) if len(p) >= 80]
    n = len(counts)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    distance = [divergence(counts[i], counts[j], order) for i, j in pairs]
    ranked = ranks(distance, average)
    real = pearson(ranked, ranks([j - i for i, j in pairs], average))
    rng, hits = random.Random(6), 0
    for _ in range(200):
        perm = list(range(n))
        rng.shuffle(perm)
        hits += pearson(ranked, ranks([abs(perm[j] - perm[i]) for i, j in pairs], average)) >= real
    return [real, (1 + hits) / 201]


def end_lock(words, rng):
    words = [w for w in words if len(w) >= 2]
    values = []
    for _ in range(200):
        start = rng.randrange(len(words) - 150)
        window = words[start:start + 150]
        every = collections.Counter(s for w in window for s in w)
        last = collections.Counter(w[-1] for w in window)
        values.append(sum(last[w[-1]] / every[w[-1]] for w in window) / len(window))
    return statistics.mean(values)


def last_sign(words, rng):
    words = [w for w in words if len(w) >= 2]
    rests = collections.Counter(w[:-1] for w in words)
    words = [w for w in words if rests[w[:-1]] >= 20]
    if len(words) < 200:
        return math.nan
    x, y = [w[:-1] for w in words], [w[-1] for w in words]

    def plain_mi(a, b):
        n = len(a)
        ca, cb = collections.Counter(a), collections.Counter(b)
        return sum(k / n * math.log2(k * n / (ca[i] * cb[j]))
                   for (i, j), k in collections.Counter(zip(a, b)).items())

    h = -sum(v / len(y) * math.log2(v / len(y)) for v in collections.Counter(y).values())
    null = statistics.mean(plain_mi(x, rng.sample(y, len(y))) for _ in range(20))
    return (plain_mi(x, y) - null) / h


def measures(text):
    rng = random.Random(SEED)
    words = flat_words(text)
    out = {"edge": edge(text)}
    out["R"] = out["edge"] / mi([(a, b) for w in words for a, b in zip(w, w[1:])])
    out["reset"] = line_reset(text, rng)
    out["wordmi"] = word_pair(text, rng)
    out["near"] = near(text, rng)
    out["oneedit"] = one_edit(text)
    out["halves"] = halves(text)
    out["drift"] = drift(text)
    out["types"] = len(set(words[:10000])) * 10000 / min(10000, len(words))
    rng = random.Random(SEED)
    out["MF"] = end_lock(words, rng)
    out["CV"] = statistics.pstdev(map(len, words)) / statistics.mean(map(len, words))
    out["Rlast"] = last_sign(words, rng)
    return out


def matches(key, value, target):
    if key == "drift":
        def drifts(v):
            return v[0] >= .1 and v[1] < .01
        return drifts(value) == drifts(target)
    return abs(value - target) <= max(.25 * abs(target), FLOOR[key])
