"""T1330 independent recount of T702: parsing, classes, counts. Standard library only."""
import math
import re
from collections import defaultdict

CLASSES = ["q", "ch", "sh", "o", "d", "y", "s", "t", "k", "p", "f", "other"]
BENCH = {"cth": "t", "ckh": "k", "cph": "p", "cfh": "f"}
SEVEN = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "ch"), ("q", "sh")]

# conventions; pass1 values are the reading fixed in plan.md
PASS1 = dict(
    comma_splits=True,
    alt="first",          # [a:b] -> a
    brace="keep",         # {xy} -> xy
    apostrophe="drop",
    fixed="first,second,last",  # lines held in the vertical shuffle
    junction_from_word=2,
    dash_splits=False,
    az_only=False,
    lang_filter=False,
    para_end=True,
    at_starts_para=False,
)

LOCUS = re.compile(r"^<(f\w+)\.(\d+)([a-z]*),([@+*=~&]?)(\w)(\w?)>\s*(.*)$")
HDR = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")


def clean(text, conv):
    para_start = "<%>" in text
    para_end = "<$>" in text
    if conv["dash_splits"]:
        text = text.replace("<->", ".")
    text = re.sub(r"<[^>]*>", "", text)
    if conv["alt"] == "first":
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    else:
        text = re.sub(r"\[[^:\]]*:([^\]]*)\]", r"\1", text)
    if conv["brace"] == "keep":
        text = text.replace("{", "").replace("}", "")
    else:
        text = re.sub(r"\{[^}]*\}", "", text)
    if conv["apostrophe"] == "drop":
        text = text.replace("'", "")
    text = re.sub(r"@\d+;", "@", text)
    seps = r"[.,]" if conv["comma_splits"] else r"[.]"
    if not conv["comma_splits"]:
        text = text.replace(",", "")
    words = [w for w in re.split(seps, text.strip()) if w]
    if conv["az_only"]:
        words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
    return words, para_start, para_end


def first_class(w):
    if w.startswith("q"):
        return "q"
    if w.startswith("ch"):
        return "ch"
    if w.startswith("sh"):
        return "sh"
    for b, c in BENCH.items():
        if w.startswith(b):
            return c
    return w[0] if w[0] in "odystkpf" else "other"


def last_class(w):
    if w.endswith("ch"):
        return "ch"
    if w.endswith("sh"):
        return "sh"
    for b, c in BENCH.items():
        if w.endswith(b):
            return c
    if w[-1] == "q":
        return "q"
    return w[-1] if w[-1] in "odystkpf" else "other"


def load(path, conv):
    """pages: dict page -> {'lines': [word lists of P lines], 'paras': [[word lists]]}"""
    pages = {}
    order = []
    cur = None
    para = None
    lang = {}
    with open(path, encoding="latin-1") as fh:
        for n, raw in enumerate(fh, 1):
            raw = raw.rstrip("\n")
            if not raw.startswith("<f"):
                continue
            h = HDR.match(raw)
            if h:
                lang[h[1]] = h[2]
                continue
            m = LOCUS.match(raw)
            if not m:
                continue
            page, num, sub, cont, typ, sub2, text = m.groups()
            if typ != "P":
                if para is not None and cur is not None:
                    pass
                continue
            if conv["lang_filter"] and page not in lang:
                continue
            words, ps, pe = clean(text, conv)
            if conv["at_starts_para"] and cont == "@":
                ps = True
            if page not in pages:
                pages[page] = {"lines": [], "paras": []}
                order.append(page)
                para = None
            cur = pages[page]
            if ps or para is None:
                para = []
                cur["paras"].append(para)
            if words:
                cur["lines"].append(words)
                para.append(words)
            if pe and conv["para_end"]:
                para = None
    return pages, order


def empty():
    return defaultdict(float)


def vert_counts(paras, fixed, obs, exp):
    for lines in paras:
        cls = [first_class(l[0]) for l in lines]
        n = len(cls)
        for i in range(n - 1):
            if cls[i] != cls[i + 1]:
                obs[(cls[i], cls[i + 1])] += 1
        if fixed == "first,second,last":
            lo, hi = 2, n - 1   # movable indexes lo..hi-1
        elif fixed == "first":
            lo, hi = 1, n
        elif fixed == "none":
            lo, hi = 0, n
        else:
            raise ValueError(fixed)
        m = max(0, hi - lo)
        if m == 0:
            for i in range(n - 1):
                if cls[i] != cls[i + 1]:
                    exp[(cls[i], cls[i + 1])] += 1
            continue
        mid = cls[lo:hi]
        pre = cls[:lo]
        post = cls[hi:]
        for i in range(len(pre) - 1):
            if pre[i] != pre[i + 1]:
                exp[(pre[i], pre[i + 1])] += 1
        for i in range(len(post) - 1):
            if post[i] != post[i + 1]:
                exp[(post[i], post[i + 1])] += 1
        cnt = defaultdict(int)
        for c in mid:
            cnt[c] += 1
        if pre:
            a = pre[-1]
            for b, k in cnt.items():
                if a != b:
                    exp[(a, b)] += k / m
        if post:
            b = post[0]
            for a, k in cnt.items():
                if a != b:
                    exp[(a, b)] += k / m
        for a, ka in cnt.items():
            for b, kb in cnt.items():
                if a != b:
                    exp[(a, b)] += ka * kb / m


def horiz_counts(lines, obs, exp, jobs, jexp, jfrom=2):
    for words in lines:
        ws = words[1:]
        m = len(ws)
        if m < 2:
            continue
        fc = [first_class(w) for w in ws]
        for i in range(m - 1):
            if fc[i] != fc[i + 1]:
                obs[(fc[i], fc[i + 1])] += 1
        cnt = defaultdict(int)
        for c in fc:
            cnt[c] += 1
        for a, ka in cnt.items():
            for b, kb in cnt.items():
                if a != b:
                    exp[(a, b)] += ka * kb / m
        jw = words[jfrom - 1:] if jfrom == 1 else ws
        mj = len(jw)
        if mj < 2:
            continue
        f2 = [first_class(w) for w in jw]
        l2 = [last_class(w) for w in jw]
        for i in range(mj - 1):
            if l2[i] != f2[i + 1]:
                jobs[(l2[i], f2[i + 1])] += 1
        lc = defaultdict(int)
        fcn = defaultdict(int)
        both = defaultdict(int)
        for a, b in zip(l2, f2):
            lc[a] += 1
            fcn[b] += 1
            both[(a, b)] += 1
        for a, ka in lc.items():
            for b, kb in fcn.items():
                if a != b:
                    jexp[(a, b)] += (ka * kb - both.get((a, b), 0)) / mj


def page_tables(pages, order, conv):
    out = {}
    for pg in order:
        d = pages[pg]
        t = {k: empty() for k in ("vo", "ve", "ho", "he", "jo", "je")}
        vert_counts([p for p in d["paras"] if len(p) >= 1], conv["fixed"], t["vo"], t["ve"])
        horiz_counts(d["lines"], t["ho"], t["he"], t["jo"], t["je"], conv["junction_from_word"])
        out[pg] = t
    return out


def total(ptabs, key, pgs=None):
    s = defaultdict(float)
    for pg in (pgs if pgs is not None else ptabs):
        for k, v in ptabs[pg][key].items():
            s[k] += v
    return s


def ranks(xs):
    idx = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[idx[j + 1]] == xs[idx[i]]:
            j += 1
        for k in range(i, j + 1):
            r[idx[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else float("nan")


def logoe(o, e):
    return math.log(o / e) if o > 0 and e > 0 else None
