"""Recount of directed line-opening pairs: loading, exact nulls, BH, displacement."""
import collections
import functools
import json
import math
import os
import re

CLASSES = ["q", "ch", "sh", "o", "d", "y", "s", "t", "k", "p", "f", "other"]
READINGS = ["ZL3b", "GC2a", "IT2a"]
LOCUS = re.compile(r"^<(f\w+)\.(\w+),([@+*=&~/!])(\w\w)(?:;\w)?>\s*(.*)$")


def loci(path):
    """Paragraph-type loci as (key, raw text)."""
    with open(path, encoding="latin-1") as handle:
        for line in handle:
            match = LOCUS.match(line.rstrip("\n"))
            if match and match.group(4)[0] == "P":
                yield (match.group(1), match.group(2)), match.group(5)


def clean_first_word(text):
    text = re.sub(r"<[^<>]*->|<->|<~>", ".", text)
    text = re.sub(r"<[^<>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    for word in re.split(r"[.,\s]+", text):
        if word:
            return word
    return ""


def eva_class(word):
    word = word.lower()
    for prefix, name in (("cth", "t"), ("ckh", "k"), ("cph", "p"), ("cfh", "f"),
                         ("ch", "ch"), ("sh", "sh")):
        if word.startswith(prefix):
            return name
    return word[:1] if word[:1] in CLASSES else "other"


def v101_glyph(word):
    match = re.match(r"@\d+;|.", word)
    return match.group(0) if match else ""


def v101_map(folder):
    zl = {k: eva_class(clean_first_word(t)) for k, t in loci(os.path.join(folder, "ZL3b-n.txt"))}
    it = {k: eva_class(clean_first_word(t)) for k, t in loci(os.path.join(folder, "IT2a-n.txt"))}
    votes = collections.defaultdict(collections.Counter)
    for key, text in loci(os.path.join(folder, "GC2a-n.txt")):
        if key in zl and zl[key] == it.get(key):
            votes[v101_glyph(clean_first_word(text))][zl[key]] += 1
    return {glyph: count.most_common(1)[0][0] for glyph, count in votes.items()}


def paragraphs(folder, reading):
    """List of paragraphs, each a list of opening classes."""
    mapping = v101_map(folder) if reading == "GC2a" else None
    result, current = [], None
    for _, text in loci(os.path.join(folder, reading + "-n.txt")):
        if "<%>" in text:
            if current:
                result.append(current)
            current = []
        if current is None:
            continue
        word = clean_first_word(text)
        current.append(mapping.get(v101_glyph(word), "other") if mapping is not None
                       else eva_class(word))
        if "<$>" in text:
            result.append(current)
            current = None
    if current:
        result.append(current)
    return result


REVIEWED = {"marks": "code", "unreadable": "drop", "labels": "AB", "gc": "t442"}
HEADER = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
REVIEWED_LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
NATIVE_LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)")


def render(line, table):
    """A native GC locus with each word's units replaced by EVA strings, unknown units by ?."""
    match = NATIVE_LOCUS.match(line)
    if not match:
        return line
    pieces = []
    for piece in re.split(r"(<[^>]*>|[.,])", match.group(5)):
        if piece and not piece.startswith("<") and piece not in ".,":
            piece = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", piece)
            piece = re.sub(r"\{([^}]*)\}", r"\1", piece)
            piece = "".join(table.get(u, "?") for u in re.findall(r"@\d{3};|.", piece)
                            if not u.isspace())
        pieces.append(piece)
    return line[:match.start(5)] + "".join(pieces)


def split_words(text):
    """Words of a locus text, split as the reviewed reader splits them."""
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
    return text.split(".")


def reviewed_paragraphs(folder, reading, tables, **change):
    """Paragraphs under the reviewed code's convention; keyword changes undo one choice."""
    option = dict(REVIEWED, **change)
    with open(tables) as handle:
        table = json.load(handle)["GC"]
    majority = (v101_map(folder) if reading == "GC2a" and option["gc"] == "majority" else None)
    language, current, page_of, inside = {}, None, None, False
    groups = {"A": [], "B": []} if option["labels"] == "AB" else {"all": []}
    previous = {}
    with open(os.path.join(folder, reading + "-n.txt"), encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            header = HEADER.match(line)
            if header:
                language[header.group(1)] = header.group(2)
                continue
            native = line
            if reading == "GC2a":
                line = render(line, table)
            match = REVIEWED_LOCUS.match(line)
            if not match:
                continue
            page, locator, text = match.group(1), match.group(3), match.group(4)
            group = language.get(page) if option["labels"] == "AB" else "all"
            words = split_words(text)
            readable = [i for i, w in enumerate(words) if re.fullmatch(r"[a-z]+", w)]
            start, end = "<%>" in text or locator == "@", "<$>" in text
            if option["marks"] != "code":
                start = "<%>" in text
            if group not in groups:
                continue
            state = previous.setdefault(group, {"page": None, "open": False, "pending": False})
            if option["marks"] == "code":
                if not readable:
                    continue
                new = start or state["page"] != page
            else:
                state["pending"] = state["pending"] or start
                if state["pending"]:
                    new, state["open"] = True, True
                elif state["open"]:
                    new = False
                else:
                    continue
                if end:
                    state["open"] = False
                if not readable:
                    continue
                state["pending"] = False
            if option["unreadable"] == "drop":
                index = readable[0]
            else:
                index = next((i for i, w in enumerate(words) if w.strip()), 0)
            if majority is not None:
                raw = split_words(REVIEWED_LOCUS.match(native).group(4))
                name = majority.get(v101_glyph(raw[index]), "other")
            elif re.fullmatch(r"[a-z]+", words[index]):
                name = eva_class(words[index])
            else:
                name = "other"
            if new:
                groups[group].append([])
            groups[group][-1].append(name)
            state["page"] = page
    return [p for group in groups.values() for p in group]


def fixed_slots(length):
    return {0, 1, length - 1}


@functools.lru_cache(maxsize=None)
def joint(pattern, na, nb, no):
    """Probabilities of (forward, backward) adjacencies; pattern holds 0, 1, 2 or None."""
    states = {(na, nb, no, -1): {(0, 0): 1}}
    for slot in pattern:
        nxt = collections.defaultdict(lambda: collections.defaultdict(int))
        for (ra, rb, ro, prev), dist in states.items():
            if slot is None:
                options = [(c, n) for c, n in enumerate((ra, rb, ro)) if n]
            else:
                options = [(slot, 1)]
            for c, weight in options:
                left = [ra, rb, ro]
                if slot is None:
                    left[c] -= 1
                df = int(prev == 0 and c == 1)
                db = int(prev == 1 and c == 0)
                target = nxt[(left[0], left[1], left[2], c)]
                for (f, b), ways in dist.items():
                    target[(f + df, b + db)] += ways * weight
        states = nxt
    total = collections.defaultdict(int)
    for dist in states.values():
        for key, ways in dist.items():
            total[key] += ways
    scale = sum(total.values())
    return {key: ways / scale for key, ways in total.items()}


def paragraph_key(para, a, b):
    code = [0 if c == a else 1 if c == b else 2 for c in para]
    fixed = fixed_slots(len(para))
    middle = [code[i] for i in range(len(para)) if i not in fixed]
    pattern = tuple(code[i] if i in fixed else None for i in range(len(para)))
    return pattern, middle.count(0), middle.count(1), middle.count(2)


def adjacencies(paras, a, b):
    return sum(1 for p in paras for x, y in zip(p, p[1:]) if x == a and y == b)


def exact_mean(paras, a, b):
    total = []
    for para in paras:
        fixed = fixed_slots(len(para))
        middle = [c for i, c in enumerate(para) if i not in fixed]
        m, na, nb = len(middle), middle.count(a), middle.count(b)
        for i in range(len(para) - 1):
            left, right = i in fixed, i + 1 in fixed
            if not left and not right:
                total.append(na * nb / (m * (m - 1)))
            else:
                pa = float(para[i] == a) if left else na / m
                pb = float(para[i + 1] == b) if right else nb / m
                total.append(pa * pb)
    return math.fsum(total)


def convolve(left, right):
    out = [0.0] * (len(left) + len(right) - 1)
    for i, x in enumerate(left):
        if x:
            for j, y in enumerate(right):
                out[i + j] += x * y
    return out


def as_list(dist):
    out = [0.0] * (max(dist) + 1)
    for k, v in dist.items():
        out[k] += v
    return out


def forward_distribution(paras, a, b):
    total = [1.0]
    for para in paras:
        dist = collections.defaultdict(float)
        for (f, _), prob in joint(*paragraph_key(para, a, b)).items():
            dist[f] += prob
        if set(dist) != {0}:
            total = convolve(total, as_list(dist))
    return total


def orientation_upper(paras, a, b):
    total = [1.0]
    for para in paras:
        k = sum(1 for x, y in zip(para, para[1:]) if {x, y} == {a, b})
        if not k:
            continue
        dist = {f: p for (f, bk), p in joint(*paragraph_key(para, a, b)).items() if f + bk == k}
        norm = sum(dist.values())
        total = convolve(total, as_list({f: p / norm for f, p in dist.items()}))
    return min(1.0, math.fsum(total[adjacencies(paras, a, b):]))


def tails(dist, obs):
    upper = min(1.0, math.fsum(dist[obs:]))
    lower = min(1.0, math.fsum(dist[:obs + 1]))
    return upper, lower, min(1.0, 2 * min(upper, lower))


def bh(pvalues, level=0.05):
    """Adjusted p and pass flags."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    adjusted, running = [1.0] * m, 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]
        running = min(running, pvalues[i] * m / rank)
        adjusted[i] = running
    cut = max((rank for rank in range(1, m + 1) if pvalues[order[rank - 1]] <= level * rank / m),
              default=0)
    flags = [False] * m
    for rank in range(cut):
        flags[order[rank]] = True
    return adjusted, flags


def displaced(pairs, raw, flags, excess):
    """For each passing deficit, the strongest qualifying excess."""
    out = {}
    for i, (a, b) in enumerate(pairs):
        if not flags[i] or excess[i]:
            continue
        by = [j for j, (c, d) in enumerate(pairs)
              if flags[j] and excess[j] and (c == a or d == b) and raw[j] < raw[i]]
        if by:
            out[i] = min(by, key=lambda j: raw[j])
    return out


def testable(paras):
    means = {(a, b): exact_mean(paras, a, b) for a in CLASSES for b in CLASSES if a != b}
    return [pair for pair, mean in means.items() if mean >= 5]
