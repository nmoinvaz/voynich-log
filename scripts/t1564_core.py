import collections
import math
import random
import re
import xml.etree.ElementTree as ET
from operator import add, eq

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
PAIRS = ("h1", "h2", "h3", "ss", "ss2", "ee", "es", "ab")
FIVE = ("F-F", "L-L", "F-L", "L-F", "len-len", "word-word")
FEATS = {
    "h1": ("L-F", "F-F", "L-L", "F-L", "len-len", "word-word"),
    "h2": ("L-F", "F-F", "L-L", "F-L", "len-len", "word-word"),
    "h3": ("L-F", "F-F", "L-L", "F-L", "len-len", "word-word"),
    "ss": FIVE + ("nw-nw",),
    "ss2": ("F-F", "word-word"),
    "ee": FIVE,
    "es": ("L-F", "F-F", "L-L", "word-word"),
    "ab": ("F-F", "L-L", "L-F", "word-word"),
}


def load(path):
    lines = []
    lang = section = None
    para = []
    n_para = 0
    open_para = False

    def close():
        nonlocal para, n_para, open_para
        kept = [ln for ln in para if ln["words"]]
        for i, ln in enumerate(kept):
            ln["para"], ln["idx"], ln["last"] = n_para, i, i == len(kept) - 1
        lines.extend(kept)
        n_para += bool(kept)
        para, open_para = [], False

    with open(path, encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            page = re.match(r"<f\w+>\s+<!(.*)>", raw)
            if page:
                close()
                head = dict(re.findall(r"\$(\w)=(\w)", page.group(1)))
                lang, section = head.get("L"), head.get("I")
                continue
            m = re.match(r"<f\w+\.\w+,.P\w>\s+(.*)", raw)
            if not m:
                continue
            text = m.group(1)
            if "<%>" in text:
                close()
                open_para = True
            end = "<$>" in text
            text = re.sub(r"<!.*?>", "", text)
            text = re.sub(r"<[-~]>", ".", text)
            text = re.sub(r"<.*?>", "", text)
            text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
            text = re.sub(r"[{}]", "", text)
            words = [w for w in re.split(r"[.,\s]+", text.lower()) if re.fullmatch(r"[a-z]+", w)]
            if lang in ("A", "B"):
                para.append({"lang": lang, "section": section, "words": words})
            if end:
                close()
    close()
    return lines


def pliny(path):
    root = ET.parse(path).getroot()
    words = []

    def walk(el, inside):
        tag = el.tag.rsplit("}", 1)[-1]
        if tag in ("note", "bibl", "head"):
            return
        if tag == "div" and el.get("subtype") == "book":
            inside = el.get("n") in {str(b) for b in range(20, 28)}
        if inside and el.text:
            words.append(el.text)
        for child in el:
            walk(child, inside)
            if inside and child.tail:
                words.append(child.tail)

    walk(root, False)
    return re.findall(r"[a-z]+", "".join(words).lower())


def with_words(lines, per_line):
    return [dict(ln, words=w) for ln, w in zip(lines, per_line)]


def paragraphs(lines):
    groups = collections.defaultdict(list)
    for ln in lines:
        groups[ln["para"]].append(ln)
    return list(groups.values())


def latin_layout(lines, words):
    it = iter(words)
    return with_words(lines, [[next(it) for _ in ln["words"]] for ln in lines])


def planted(lines, rnd):
    by_end = collections.defaultdict(list)
    tokens = [w for ln in lines for w in ln["words"]]
    for w in tokens:
        by_end[GLYPH.findall(w)[-1]].append(w)
    other = {}
    out = []
    for ln in lines:
        words = list(ln["words"])
        for i in range(len(words) - 1):
            if rnd.random() < 0.25:
                words[i + 1] = rnd.choice(by_end[GLYPH.findall(words[i])[-1]])
        out.append(dict(ln, words=words))
    for para in paragraphs(out):
        for up, down in zip(para, para[1:]):
            end = GLYPH.findall(up["words"][-1])[-1]
            if GLYPH.findall(down["words"][-1])[-1] == end and rnd.random() < 0.60:
                if end not in other:
                    other[end] = [w for w in tokens if GLYPH.findall(w)[-1] != end]
                down["words"][-1] = rnd.choice(other[end])
    return out


def place(i, n):
    return "first" if i == 0 else "last" if i == n - 1 else "middle"


def shuffled(lines, rnd, by_place):
    out = []
    for para in paragraphs(lines):
        new = [list(ln["words"]) for ln in para]
        pools = collections.defaultdict(list)
        for j, words in enumerate(new):
            for i in range(len(words)):
                pools[place(i, len(words)) if by_place else ""].append((j, i))
        for slots in pools.values():
            values = [new[j][i] for j, i in slots]
            rnd.shuffle(values)
            for (j, i), v in zip(slots, values):
                new[j][i] = v
        out.extend(with_words(para, new))
    return out


def tokens_of(lines):
    words, nw, where = [], [], []
    for ln in lines:
        start = len(words)
        words.extend(ln["words"])
        nw.extend([len(ln["words"])] * len(ln["words"]))
        where.append(range(start, len(words)))
    return words, nw, where


def pairings(lines, where):
    out = {p: ([], [], [], []) for p in PAIRS}  # first, second, stratum, forbidden set

    def put(p, a, b, key, own):
        for lst, v in zip(out[p], (a, b, key, own)):
            lst.append(v)

    offset = 0
    for para in paragraphs(lines):
        spans = where[offset:offset + len(para)]
        offset += len(para)
        for j, (ln, span) in enumerate(zip(para, spans)):
            n = len(span)
            for k in (1, 2, 3):
                for i in range(n - k):
                    key = (ln["para"], place(i + k, n), j == 0)
                    put(f"h{k}", span[i], span[i + k], key, range(span[i], span[i] + 1))
            for step, names in ((1, ("ss", "ee", "es", "ab")), (2, ("ss2",))):
                if j + step >= len(para):
                    continue
                low, lspan = para[j + step], spans[j + step]
                key = (low["section"], low["idx"], low["last"])
                for p in names:
                    if p in ("ss", "ss2"):
                        put(p, span[0], lspan[0], key, span)
                    elif p == "ee":
                        put(p, span[-1], lspan[-1], key, span)
                    elif p == "es":
                        put(p, span[-1], lspan[0], key, span)
                    else:
                        for r in range(min(n, len(lspan))):
                            put(p, span[r], lspan[r], key + (r,), span)
    return out


def permute(second, strata, own, rnd):
    out = second[:]
    for idx in strata:
        vals = [second[i] for i in idx]
        rnd.shuffle(vals)
        for i, v in zip(idx, vals):
            out[i] = v
        for i in idx:
            if out[i] in own[i]:
                for _ in range(20):
                    j = idx[rnd.randrange(len(idx))]
                    if out[j] not in own[i] and out[i] not in own[j]:
                        out[i], out[j] = out[j], out[i]
                        break
    return out


def mean_sd(total, squares, n, ddof):
    mean = total / n
    return mean, math.sqrt(max(squares - n * mean * mean, 0.0) / (n - ddof))


def screen(lines, rnd, draws=200, ddof=0, tok=GLYPH.findall, pair=pairings, perm=permute,
           len_cap=10**9, nw_cap=10**9):
    words, nw, where = tokens_of(lines)
    glyphs = [tok(w) for w in words]
    raw = {
        "F": [g[0] for g in glyphs],
        "L": [g[-1] for g in glyphs],
        "len": [min(len(g), len_cap) for g in glyphs],
        "word": words,
        "nw": [min(v, nw_cap) for v in nw],
    }
    names = {}
    codes = {}
    ids = {}
    for f, vals in raw.items():
        space = "glyph" if f in ("F", "L") else f
        table = ids.setdefault(space, {})
        codes[f] = [table.setdefault(v, len(table)) for v in vals]
        names[f] = table
    values = {f: list(t) for f, t in names.items()}
    clog = [0.0] + [c * math.log2(c) for c in range(1, len(words) + 1)]

    rows, cells = [], []
    for p, (first, second, keys, own) in pair(lines, where).items():
        n = len(first)
        groups = collections.defaultdict(list)
        for i, key in enumerate(keys):
            groups[key].append(i)
        strata = list(groups.values())
        state = []
        for feat in FEATS[p]:
            fa, fb = feat.split("-")
            a = [codes[fa][i] for i in first]
            width = len(names[fb])
            state.append({"feat": feat, "fa": fa, "fb": fb, "a": a,
                          "scaled": [x * width for x in a], "width": width,
                          "same": [0, 0], "mi": [0.0, 0.0], "cells": collections.defaultdict(list)})

        def stats(s, partner):
            b = [codes[s["fb"]][i] for i in partner]
            same = sum(map(eq, s["a"], b))
            if s["feat"] == "word-word":
                return same, None, None
            joint = collections.Counter(map(add, s["scaled"], b))
            mi = math.fsum(map(clog.__getitem__, joint.values()))
            return same, mi, joint

        observed = [stats(s, second) for s in state]
        for _ in range(draws):
            partner = perm(second, strata, own, rnd)
            for s in state:
                same, mi, joint = stats(s, partner)
                s["same"][0] += same
                s["same"][1] += same * same
                if joint is None:
                    s["cells"]["same"].append(same)
                    continue
                s["mi"][0] += mi
                s["mi"][1] += mi * mi
                for code, c in joint.items():
                    s["cells"][code].append(c)

        for s, (same, mi, joint) in zip(state, observed):
            mean, sd = mean_sd(s["same"][0], s["same"][1], draws, ddof)
            row = {"pair": p, "feat": s["feat"], "n": n, "same": same, "same_exp": mean,
                   "same_sd": sd, "same_oe": same / mean if mean else 0.0,
                   "same_z": (same - mean) / sd if sd else 0.0, "mi_z": None}
            if joint is not None:
                m, d = mean_sd(s["mi"][0], s["mi"][1], draws, ddof)
                # MI is H(A) + H(B) - H(AB) and the margins are fixed, so its z is that of sum c log c
                row["mi_z"] = (mi - m) / d if d else 0.0
                seen = {code: c for code, c in joint.items()}
                todo = [(code, seen.get(code, 0)) for code in set(seen) | set(s["cells"])]
            else:
                todo = [("same", same)]
            rows.append(row)
            for code, obs in sorted(todo, key=lambda t: str(t[0])):
                draws_c = s["cells"].get(code, [])
                exp, esd = mean_sd(sum(draws_c), sum(c * c for c in draws_c), draws, ddof)
                if exp < 5:
                    continue
                lo = 0 if len(draws_c) < draws else min(draws_c)
                hi = max(draws_c, default=0)
                z = (obs - exp) / esd if esd else 0.0
                if code == "same":
                    cell = "same"
                else:
                    ai, bi = divmod(code, s["width"])
                    cell = f"{values[s['fa']][ai]}>{values[s['fb']][bi]}"
                cells.append({"pair": p, "feat": s["feat"], "cell": cell, "obs": obs, "exp": exp,
                              "sd": esd, "oe": obs / exp, "z": z, "lo": lo, "hi": hi,
                              "odd": abs(z) >= 4 and (obs < lo or obs > hi)})
    return rows, cells
