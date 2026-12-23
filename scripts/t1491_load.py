"""Loader for ZL3b running text under named conventions (own code; no t592/t252 imports)."""
import re

UNITS = ("cth", "ckh", "cph", "cfh", "ch", "sh")
LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+)[a-z]?,([^>]*)>\s*(.*)")
HDR = re.compile(r"<(f\d+[rv]\d?)>\s+<!(.*)>")


def glyphs(w):
    out = []
    i = 0
    while i < len(w):
        for u in UNITS:
            if w.startswith(u, i):
                out.append(u)
                i += len(u)
                break
        else:
            out.append(w[i])
            i += 1
    return tuple(out)


def read_pages(path):
    """-> list of (page, lang, [(locus_type, text)])."""
    pages = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = HDR.match(line)
        if m:
            lang = re.search(r"\$L=(\S)", m.group(2))
            pages.append([m.group(1), lang.group(1) if lang else None, []])
            continue
        m = LOC.match(line)
        if m and pages and m.group(1) == pages[-1][0]:
            pages[-1][2].append((m.group(3), m.group(4)))
    return pages


def words_of(text, conv):
    t = re.sub(r"<![^>]*>", "", text)  # comments
    t = t.replace("<%>", "").replace("<$>", "")
    g = " " if conv["gap"] == "split" else ""
    t = t.replace("<->", g).replace("<~>", " " if conv["tilde"] == "split" else "")
    t = re.sub(r"<[^>]*>", "", t)
    # [a:b]
    def alt(m):
        a, b = m.group(1), m.group(2)
        return a if conv["alt"] == "first" else b
    t = re.sub(r"\[((?:\{[^}]*\}|[^:\]])*):([^\]]*)\]", alt, t)
    if conv["brace"] == "delete":
        t = re.sub(r"\{[^}]*\}", "", t)
    else:
        t = re.sub(r"\{([^}]*)\}", r"\1", t)
    if conv["apos"] == "delete":
        t = t.replace("'", "")
    t = t.replace(",", " " if conv["comma"] == "split" else "")
    t = t.replace(".", " ").replace("-", " ")
    out = []
    for w in t.split():
        if conv["bad"] == "drop" and ("?" in w or "@" in w):
            continue
        if conv["bad"] == "dropq" and "?" in w:
            continue
        if conv["apos"] == "drop" and "'" in w:
            continue
        if not w:
            continue
        out.append(glyphs(w))
    return out


def load(path, conv, loci="P"):
    """-> {'A': [(page, [[words per line]...])...], 'B': ...} lines are lists of words."""
    res = {"A": [], "B": []}
    for pg, lang, rows in read_pages(path):
        if lang not in res:
            continue
        lines = []
        for typ, text in rows:
            if typ[1:2] in loci:
                ws = words_of(text, conv)
                if ws:
                    lines.append(ws)
        if lines:
            res[lang].append((pg, lines))
    return res


BASE = dict(gap="split", tilde="join", alt="first", brace="keep", apos="drop", comma="split", bad="drop")
