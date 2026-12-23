"""T1351 first pass: recount T159 from its report, task row and F161, as results/t1351/plan.md says."""
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl"
DRAWS = 200
SEED = 1351


def voynich_paragraphs(language):
    paragraphs, page_language, current = [], None, None
    for raw in (DATA / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        if raw.startswith("#"):
            continue
        page = re.match(r"<f\w+>", raw)
        if page:
            tag = re.search(r"\$L=(\w)", raw)
            page_language, current = tag and tag[1], None
            continue
        locus = re.match(r"<[^,>]+,.P.>\s*(.*)", raw)
        if not locus or page_language != language:
            continue
        text = locus[1]
        if "<%>" in text or current is None:
            current = []
            paragraphs.append(current)
        ends = "<$>" in text
        words = voynich_words(text)
        if words:
            current.append(words)
        if ends:
            current = None
    return [p for p in paragraphs if len(p) >= 2]


def voynich_words(text):
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if w and "?" not in w]


def latin_paragraphs(line_words=8, lines=5, count=700):
    xml = (DATA / "bible/Latin.xml").read_text(encoding="utf-8")
    body = xml[xml.index("<text>"):]
    segments = re.findall(r"<seg[^>]*>(.*?)</seg>", body, re.S)
    words = [w for s in segments for w in re.findall(r"[^\W\d_]+", s.lower())]
    size = line_words * lines
    return [[words[i + j:i + j + line_words] for j in range(0, size, line_words)]
            for i in range(0, size * count, size)]


def divergence(first, later):
    n, m = sum(first.values()), sum(later.values())
    terms = []
    for word in sorted(first.keys() | later.keys()):
        p, q = first[word] / n, later[word] / m
        mid = (p + q) / 2
        if p:
            terms.append(p * math.log2(p / mid) / 2)
        if q:
            terms.append(q * math.log2(q / mid) / 2)
    return math.fsum(terms)


def split_counts(paragraphs, picks, keep):
    first, later = Counter(), Counter()
    for lines, pick in zip(paragraphs, picks):
        for index, line in enumerate(lines):
            if index == pick:
                first.update(filter(keep, line[1:]))
            else:
                later.update(filter(keep, line))
    return first, later


def row(paragraphs, keep, seed):
    rng = random.Random(seed)
    first, later = split_counts(paragraphs, [0] * len(paragraphs), keep)
    observed = divergence(first, later)
    null = [divergence(*split_counts(paragraphs, [rng.randrange(len(p)) for p in paragraphs], keep))
            for _ in range(DRAWS)]
    mean = math.fsum(null) / DRAWS
    sd = math.sqrt(math.fsum((x - mean) ** 2 for x in null) / (DRAWS - 1))
    at_least = sum(x >= observed for x in null)
    return {"js": observed, "null_mean": mean, "null_sd": sd, "p": (1 + at_least) / (DRAWS + 1),
            "paragraphs": len(paragraphs), "lines": sum(map(len, paragraphs)),
            "first_words": sum(first.values()), "later_words": sum(later.values())}


def everything(word):
    return True


def no_p_or_f(word):
    return "p" not in word and "f" not in word


def main(out):
    a, b = voynich_paragraphs("A"), voynich_paragraphs("B")
    rows = [("Latin (negative control)", "all", latin_paragraphs(), everything),
            ("Voynich A", "all", a, everything), ("Voynich A", "no p or f", a, no_p_or_f),
            ("Voynich B", "all", b, everything), ("Voynich B", "no p or f", b, no_p_or_f)]
    result = [{"text": text, "kept": kept, **row(paragraphs, keep, SEED)}
              for text, kept, paragraphs, keep in rows]
    Path(out).write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
