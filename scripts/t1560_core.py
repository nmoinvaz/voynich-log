"""T1560 loaders and measures, written without the reviewed task's code."""

import math
import pathlib
import random
import re
import xml.etree.ElementTree as ET
from collections import Counter

HOME = pathlib.Path.home()
IVTFF = HOME / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
PLINY = HOME / "Source/voynich-log/dl/pliny/phi0978.phi001.perseus-lat2.xml"
TIMM = HOME / "Source/voynich-research/voynich_phase6/data/timm_generated_text.txt"

MEASURES = ("M1", "M1b", "M2", "M3")


def clean_line(body, braces):
    body = re.sub(r"<!.*?>", "", body)
    body = body.replace("<%>", "").replace("<$>", "")
    body = re.sub(r"<@[^>]*>", "", body)
    body = body.replace("<->", " ").replace("<~>", " ")
    body = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", body)
    if braces == "keep":
        body = body.replace("{", "").replace("}", "")
    else:
        body = re.sub(r"\{[^}]*\}", "", body)
    body = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m.group(1))), body)
    body = body.replace("'", "")
    return re.sub(r"[.,\s]+", " ", body).split()


def voynich(language, braces):
    """Pages in file order; a page is a list of (opens_paragraph, tokens) lines."""
    pages = []
    current = None
    for raw in IVTFF.read_text(encoding="utf-8").split("\n"):
        header = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if header:
            meta = dict(re.findall(r"\$(\w)=(\w)", header.group(2)))
            current = [] if meta.get("L") == language else None
            if current is not None:
                pages.append(current)
            continue
        locus = re.match(r"<f\w+\.\d+,.(\w)\w?>\s*(.*)", raw)
        if not locus or current is None or locus.group(1) != "P":
            continue
        tokens = clean_line(locus.group(2), braces)
        if tokens:
            current.append(("<%>" in locus.group(2), tokens))
    return [p for p in pages if p]


def pour(stream, layout):
    """Fill the layout's line lengths with the stream's tokens from its start."""
    pages = []
    at = 0
    for page in layout:
        lines = []
        for opens, tokens in page:
            take = stream[at:at + len(tokens)]
            at += len(take)
            if take:
                lines.append((opens, take))
        if lines:
            pages.append(lines)
    return pages


def timm_stream():
    out = []
    for line in TIMM.read_text(encoding="utf-8").split("\n"):
        if not line.startswith("#"):
            out.extend(line.split())
    return out


def pliny_stream():
    root = ET.parse(PLINY).getroot()
    books = []
    for element in root.iter():
        name = element.tag.rsplit("}", 1)[-1]
        if (name == "div" and element.get("subtype", "").lower() == "book"
                and element.get("n") in {str(n) for n in range(20, 28)}):
            books.append(element)
    if len(books) != 8:
        raise SystemExit(f"expected 8 Pliny books, found {len(books)}")
    parts = []

    def walk(element):
        if element.tag.rsplit("}", 1)[-1] not in ("note", "bibl", "head"):
            parts.append(element.text or "")
            for child in element:
                walk(child)
                parts.append(child.tail or "")

    for book in books:
        walk(book)
        parts.append(" ")
    return re.findall(r"[^\W\d_]+", "".join(parts).lower())


def one_edit(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    short, long = sorted((a, b), key=len)
    i = 0
    while i < len(short) and short[i] == long[i]:
        i += 1
    return short[i:] == long[i + 1:]


def features(pages):
    """Per-token measures in stream order, as (form, [M1, M1b, M2, M3 or None])."""
    pairs = Counter()
    for page in pages:
        for _, tokens in page:
            for a, b in zip(tokens, tokens[1:]):
                pairs[a[-1], b[0]] += 1
    total = sum(pairs.values())
    left, right = Counter(), Counter()
    for (a, b), n in pairs.items():
        left[a] += n
        right[b] += n
    ratio = {k: math.log(n * total / (left[k[0]] * right[k[1]])) for k, n in pairs.items()}
    out = []
    for page in pages:
        seen = []
        for opens, tokens in page:
            for i, form in enumerate(tokens):
                near = any(one_edit(form, other) for other in seen[-20:])
                edge = ratio[tokens[i - 1][-1], form[0]] if i else None
                out.append((form, [1.0 if opens else 0.0, 1.0 if i == 0 else 0.0,
                                   1.0 if near else 0.0, edge]))
                seen.append(form)
    return out


def first_three(rows):
    uses = {}
    for form, values in rows:
        if "?" in form:
            continue
        got = uses.setdefault(form, [])
        if len(got) < 3:
            got.append(values)
    return [u for u in uses.values() if len(u) == 3]


def diff(types, picks, m):
    s1 = n1 = s2 = n2 = 0
    for uses, pick in zip(types, picks):
        for j in range(3):
            v = uses[j][m]
            if v is None:
                continue
            if j == pick:
                s1 += v
                n1 += 1
            else:
                s2 += v
                n2 += 1
    d = s1 / n1 - s2 / n2
    return d if m == 3 else 100 * d


def measure(types, draws=1000, seed=1560):
    observed = [diff(types, [0] * len(types), m) for m in range(4)]
    hits = [0] * 4
    rng = random.Random(seed)
    for _ in range(draws):
        picks = [rng.randrange(3) for _ in types]
        for m in range(4):
            if abs(diff(types, picks, m)) >= abs(observed[m]) - 1e-12:
                hits[m] += 1
    return {name: {"d": observed[m], "p": (1 + hits[m]) / (1 + draws), "hits": hits[m]}
            for m, name in enumerate(MEASURES)}


def analyze(pages):
    rows = features(pages)
    types = first_three(rows)
    return {"types": len(types), "tokens": len(rows), "lines": sum(len(p) for p in pages),
            "pages": len(pages), "measures": measure(types)}
