import re, sys, os, itertools, json
from collections import Counter, defaultdict

PAGE = re.compile(r"^<(f\w+)>\s*<!\s*(.*?)>")
LOC = re.compile(r"^<(f\w+)\.(\d+)[a-z]?,([@+*=\-]?)([A-Z][a-z0-9]?)>\s*(.*)$")


def pages(path):
    cur = None
    out = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        m = PAGE.match(line)
        if m:
            tags = dict(t.split("=", 1) for t in m.group(2).split() if "=" in t)
            cur = {"page": m.group(1), "tags": tags, "lines": []}
            out.append(cur)
            continue
        if line.startswith("#") or cur is None:
            continue
        m = LOC.match(line)
        if m:
            cur["lines"].append((m.group(4), m.group(5)))
    return out


def clean(text, brace="keep", at="drop", alt="first", gap="sep"):
    t = re.sub(r"<![^>]*>", "", text)
    t = t.replace("<%>", "").replace("<$>", "")
    t = re.sub(r"<->|<~>", ".", t) if gap == "sep" else re.sub(r"<[^>]*>", "", t)
    t = re.sub(r"<[^>]*>", "", t)
    if alt == "first":
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    if brace == "keep":
        t = re.sub(r"\{([^}]*)\}", r"\1", t)
    else:
        t = re.sub(r"\{[^}]*\}", "", t)
    return t


def words(text, **kw):
    t = clean(text, **{k: v for k, v in kw.items() if k in ("brace", "at", "alt", "gap")})
    ws = [w for w in re.split(r"[.,\s]+", t) if w]
    mode = kw.get("filt", "az")
    if mode == "az":
        ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    elif mode == "all":
        ws = [w for w in ws if w]
    elif mode == "noat":
        ws = [w for w in ws if "@" not in w and "?" not in w]
    return ws


def section_words(pgs, group, ptypes=("P",), **kw):
    acc = defaultdict(list)
    for p in pgs:
        key = group(p)
        if key is None:
            continue
        for ty, txt in p["lines"]:
            if ty[0] in ptypes:
                acc[key].extend(words(txt, **kw))
    return acc


if __name__ == "__main__":
    path = sys.argv[1]
    pgs = pages(path)
    print(len(pgs), "pages")
    target = {"HA": 4094, "HB": 2808, "BB": 6796, "PA": 3161, "SB": 10836}
    g = lambda p: p["tags"].get("$I", "?") + p["tags"].get("$L", "?")
    for brace in ("keep", "delete"):
        for filt in ("az", "all", "noat"):
            for ptypes in (("P",), ("P", "L", "R", "C", "S")):
                acc = section_words(pgs, g, ptypes, brace=brace, filt=filt)
                print(brace, filt, "".join(ptypes), {k: len(v) for k, v in sorted(acc.items()) if len(v) >= 1500})
    print("target", target)
