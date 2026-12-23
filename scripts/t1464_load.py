"""T1464 loader: standalone IVTFF text-line reader. Standard library only."""
import re, sys

UNITS = ("cth", "ckh", "cph", "cfh", "ch", "sh")
LOC = re.compile(r"^<(f[^>.]*)\.(\d+)([a-z]*),([^>]*)>\s*(.*)$")
PAGE = re.compile(r"^<(f[^>.]*)>\s+<!(.*)>")


def clean(text, brk="first", brace="keep", comma="space", gap="space"):
    t = re.sub(r"<!.*?>", "", text)
    t = t.replace("<%>", "").replace("<$>", "")
    t = t.replace("<->", " " if gap == "space" else "").replace("<~>", " " if gap == "space" else "")
    t = re.sub(r"<[^>]*>", "", t)
    # [a:b] alternatives, possibly nested braces inside
    def alt(m):
        a, b = m.group(1), m.group(2)
        return a if brk == "first" else b
    for _ in range(3):
        t = re.sub(r"\[([^\[\]:]*):([^\[\]]*)\]", alt, t)
    if brace == "keep":
        t = t.replace("{", "").replace("}", "")
    else:
        t = re.sub(r"\{[^{}]*\}", "", t)
    t = t.replace(",", " " if comma == "space" else "")
    t = t.replace("-", "").replace(".", " ")
    return t


def units(word, apos="zero"):
    """glyph units of a word: cth ckh cph cfh ch sh as one; @NNN; as one; apostrophe zero or own."""
    out = []
    i = 0
    n = len(word)
    while i < n:
        if word[i] == "@":
            j = word.find(";", i)
            out.append(word[i:j + 1]); i = j + 1; continue
        if word[i] == "'":
            if apos == "own":
                out.append("'")
            i += 1; continue
        for u in UNITS:
            if word.startswith(u, i):
                out.append(u); i += len(u); break
        else:
            out.append(word[i]); i += 1
    return out


def read(path, **opt):
    """returns list of pages: dict(page, lang, lines=[dict(words, first, last, idx)])"""
    apos = opt.pop("apos", "zero")
    pages = []
    cur = None
    para_open = False
    for raw in open(path, encoding="latin-1"):
        raw = raw.rstrip("\n")
        if raw.startswith("#"):
            continue
        m = PAGE.match(raw)
        if m:
            h = m.group(2)
            lm = re.search(r"\$L=(\S)", h)
            cur = dict(page=m.group(1), lang=lm.group(1) if lm else "?", lines=[])
            pages.append(cur)
            continue
        m = LOC.match(raw)
        if not m or cur is None:
            continue
        pg, num, sub, loc, text = m.groups()
        if not (len(loc) >= 2 and loc[1] == "P"):
            continue
        first = "<%>" in text
        last = "<$>" in text
        words = [w for w in clean(text, **opt).split() if w]
        cur["lines"].append(dict(words=[units(w, apos) for w in words], first=first, last=last,
                                 ref="%s.%s" % (pg, num), locn=int(num), loc=loc))
    return pages
