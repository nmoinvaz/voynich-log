"""T1489: independent loaders (ZL3b pages, Pliny 20-27, Timm). Standard library only."""
import re

GLY = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.", re.S)
HDR = re.compile(r"^<(f[0-9]+[rv][0-9]*)>\s*<!\s*(.*)>\s*$")
LOC = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.(\d+),(.)(.)(.)[^>]*>\s*(.*)$")


def clean(text, brace="keep", comma="sep", tilde="join"):
    text = re.sub(r"<->", " . ", text)
    text = re.sub(r"<~>", "" if tilde == "join" else " . ", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if brace == "keep":
        text = re.sub(r"[{}]", "", text)
    else:
        text = re.sub(r"\{[^}]*\}", "", text)
    text = text.replace("'", "")
    text = text.replace(",", " . " if comma == "sep" else "")
    return [w for w in re.split(r"[.\s]+", text) if w]


def zl_pages(path, types="P", **kw):
    pages, order, cur = {}, [], None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\n")
            m = HDR.match(line)
            if m:
                attrs = dict(a.split("=", 1) for a in m.group(2).split() if a.startswith("$") and "=" in a)
                cur = {"id": m.group(1), "attrs": attrs, "words": []}
                pages[m.group(1)] = cur
                order.append(m.group(1))
                continue
            m = LOC.match(line)
            if m and cur is not None and m.group(1) == cur["id"] and (types == "all" or m.group(4) in types):
                cur["words"] += clean(m.group(6), **kw)
    return [pages[i] for i in order]


def pliny_words(path, books=range(20, 28)):
    s = open(path, encoding="utf-8").read()
    out = []
    for m in re.finditer(r'<div type="textpart" subtype="book" n="(\d+)">', s):
        pass
    starts = [(int(m.group(1)), m.start()) for m in re.finditer(r'<div type="textpart" subtype="book" n="(\d+)">', s)]
    for k, (n, st) in enumerate(starts):
        if n not in books:
            continue
        en = starts[k + 1][1] if k + 1 < len(starts) else len(s)
        t = s[st:en]
        for tag in ("note", "bibl", "head"):
            t = re.sub(r"<%s[ >].*?</%s>" % (tag, tag), " ", t, flags=re.S)
        t = re.sub(r"<[^>]*>", " ", t)
        out += re.findall(r"[a-z]+", t.lower())
    return out


def timm_words(path):
    out = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if not line.startswith("#"):
                out += line.split()
    return out
