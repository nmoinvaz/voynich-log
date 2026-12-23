"""Reconstruct T739 units directly from IVTFF records."""
from collections import defaultdict
from itertools import pairwise
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
LOCUS = re.compile(r"^<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)P\w?>\s*(.*)")
TARGETS = (3, 4, 5, 7, 9, 12, 15, 19, 24, 30, 38, 48, 62, 80, 104, 130)


def initial(word):
    glyph = re.match(r"c[ktpf]h|[cs]h|.", word)[0]
    if len(glyph) == 3:
        return glyph[1]
    return glyph if glyph in ("ch", "sh") or glyph in "qodystkpf" else "other"


def read(path, mapping=None):
    meta, tokens, lines = {}, {}, []
    with path.open(encoding="utf-8") as source:
        for raw in source:
            head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
            if head:
                meta[head[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", head[2]))
            m = LOCUS.match(raw)
            if not m:
                continue
            page, num, loc, text = m.groups()
            text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
            key = page, int(num)
            # Keep separate token positions for matching the three editions.
            clean = re.sub(r"<!.*?>|<@[^>]*>", "", text)
            clean = re.sub(r"\{([^}]*)\}", r"\1", clean)
            clean = re.sub(r"<[-~]>", ".", clean)
            clean = re.sub(r"<[^>]*>|\s", "", clean)
            words = [w for w in re.split(r"[.,]+", clean) if w]
            if mapping:
                words = ["".join(mapping.get(u, "?") for u in re.findall(r"@\d{3};|.", w))
                         for w in words]
            tokens[key] = words
            if mapping or loc in ("/", "!") or meta[page].get("L") not in ("A", "B"):
                continue
            body = re.sub(r"<[^>]*>", "", text.replace("<->", ".|."))
            body = re.sub(r"\{([^}]*)\}", r"\1", body)
            first = after = None
            gap = False
            pos = 0
            for word in re.split("[.,]", body):
                if word == "|":
                    gap = True
                    continue
                if re.fullmatch("[a-z]+", word):
                    if first is not None and gap and after is None:
                        after = (initial(word), pos)
                    first = first or initial(word)
                    gap = False
                pos += bool(word.strip())
            if first:
                lines.append((key, loc == "@" or "<%>" in text, "<$>" in text,
                              first, after, pos, "<~>" in text))
    margin, stem = defaultdict(list), []
    for a, b in pairwise(lines):
        if a[0][0] == b[0][0] and not (a[2] or b[1]):
            margin[a[0][0]].append((a[3], b[3]))
            if a[4] and b[4]:
                stem.append((a, b))
    return meta, tokens, margin, stem


def mapped(pair, tokens):
    result = []
    for key, _, _, _, (_, index), length, tilde in pair:
        row = tokens.get(key, [])
        if tilde or len(row) != length or not re.fullmatch("[a-z]+", row[index]):
            return None
        result.append(initial(row[index]))
    return tuple(result)


def sources(dl):
    files = dl / "ivtff"
    zl = read(files / "ZL3b-n.txt")
    it = read(files / "IT2a-n.txt")
    gc_map = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
    gc = read(files / "GC2a-n.txt", gc_map)[1]
    post = defaultdict(list)
    transfer = [defaultdict(list) for _ in range(3)]
    for a, b in zl[3]:
        page = a[0][0]
        post[page].append((a[4][0], b[4][0]))
        matches = [mapped((a, b), t) for t in (zl[1], gc, it[1])]
        if matches[0] and matches[1]:
            for group, match in zip(transfer, matches):
                if match:
                    group[page].append(match)
    extra = list(zip(["T732 ZL3b on M", "T732 GC2a on M", "T732 IT2a on M3"], transfer))
    for edition, (meta, _, _, pairs) in (("ZL3b", zl), ("IT2a", it)):
        for family, tag in (("hand", "H"), ("section", "I"), ("currier", "L")):
            groups = defaultdict(lambda: defaultdict(list))
            for a, b in pairs:
                page = a[0][0]
                code = (zl[0] if tag == "I" else meta)[page].get(tag)
                if code:
                    groups[code][page].append((a[4][0], b[4][0]))
            for code, group in sorted(groups.items()):
                if sum(map(len, group.values())) >= 20:
                    extra.append((f"T736 {edition} {family}|{code}", group))
    return zl[2], post, extra
