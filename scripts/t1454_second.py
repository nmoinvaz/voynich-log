"""Second reader and line-overlap routine for T1454, copied from scripts/t1444_recount.py."""
import re
from collections import Counter
from fractions import Fraction
from itertools import combinations

DEFAULT = {"loci": "P", "pages": "rv", "comma": "split", "tilde": "join", "braces": "delete",
           "unreadable": "drop"}
RV = re.compile(r"f[0-9]+[rv][0-9]?")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.([0-9a-z]+),[@+*=&~/!]([A-Z])[0-9a-z]>\s*(.*)$")


def words_of(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".")
    if opt["tilde"] == "break":
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if opt["braces"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    if opt["comma"] == "join":
        text = text.replace(",", "")
    found = [w for w in re.split(r"[.,\s]+", text) if w]
    if opt["unreadable"] == "drop":
        found = [w for w in found if re.fullmatch(r"[a-z]+", w)]
    return found


def read_pages(path, opt):
    """[[[word]]]: pages in order of first appearance, lines without words left out."""
    pages = {}
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LOCUS.match(raw)
        if not m:
            continue
        page, _, kind, text = m.groups()
        if opt["loci"] == "P" and kind != "P":
            continue
        if opt["pages"] == "rv" and not RV.fullmatch(page):
            continue
        found = words_of(text, opt)
        if found:
            pages.setdefault(page, []).append(found)
    return list(pages.values())


def mean(pairs):
    by_size = Counter()
    for hit, size in pairs:
        by_size[size] += hit
    return sum(Fraction(h, s) for s, h in by_size.items()) / len(pairs)


def overlap(pages):
    near, far = [], []
    for page in pages:
        sets = [set(line) for line in page if line]
        for i, j in combinations(range(len(sets)), 2):
            gap = j - i
            if gap != 1 and gap < 6:
                continue
            a, b = sets[i], sets[j]
            (near if gap == 1 else far).append((len(a & b), len(a | b)))
    return float(mean(near) / mean(far))
