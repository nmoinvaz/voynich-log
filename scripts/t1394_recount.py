#!/usr/bin/env python3
"""T1394: independent recount of T164 and T165 (ZL3b spaces). Standard library only.

usage: t1394_recount.py DL OUT [--set k=v ...] [--draws N]
DL holds ZL3b-n.txt and IT2a-n.txt. Writes OUT/recount.json and OUT/recount.log.
"""
import json
import math
import os
import random
import re
import sys

CONV = {
    "pages": "rv",        # rv | all
    "loci": "P",          # P | all
    "glyph": "tok",       # tok | char
    "alt": "first",       # first | second
    "brace": "keep",      # keep | delete
    "apos": "drop",       # drop | glyph
    "unread": "skip",     # skip | glyph
    "dash": "break",      # break | space
    "tilde": "join",      # join | space
    "wild": "no",         # no | yes   (T165 '?' matches anything)
    "comma165": "space",  # space | nospace
    "shuf": "1",          # shuffles per draw
    "words": "free",      # free | az   (a word that is not [a-z]+ blocks its pairs; T165 skips the line)
    "marker": "any",      # any | rev    (locus marker in [@+*=~&] or none)
}

LOCUS = re.compile(r"^<(f\d+[rv]\d*)\.(\w+)[^>,]*,([@+=*&-])([A-Za-z])\w*[^>]*>\s*(.*)$")
PAGE_RV = re.compile(r"^f\d+[rv]\d?$")


def lower_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


def clean(text):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", "\x01")
    text = text.replace("<~>", "\x02")
    text = re.sub(r"<[^>]*>", "", text)
    idx = 1 if CONV["alt"] == "second" else 0
    text = re.sub(r"\[([^\]]*)\]", lambda m: m.group(1).split(":")[min(idx, len(m.group(1).split(":")) - 1)], text)
    if CONV["brace"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    if CONV["apos"] == "drop":
        text = text.replace("'", "")
    text = text.strip()
    text = text.replace("\x01", "\x01" if CONV["dash"] == "break" else ".")
    text = text.replace("\x02", "" if CONV["tilde"] == "join" else ".")
    return text


TOK_RE = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|[a-z]|.")
CHAR_RE = re.compile(r"@\d+;|.")


def tokens(s):
    return (TOK_RE if CONV["glyph"] == "tok" else CHAR_RE).findall(s)


def readable(g):
    if CONV["unread"] == "glyph":
        return True
    return g == g.lower() and (g.startswith("@") or (len(g) >= 1 and g[0].isalpha() and g.isascii()))


def read(path):
    """-> list of (page, line, locus_key, cleaned text) in file order"""
    out = []
    with open(path, encoding="latin-1") as f:
        for ln, raw in enumerate(f, 1):
            if raw.startswith("#") or not raw.startswith("<f"):
                continue
            m = LOCUS.match(raw.rstrip("\n"))
            if not m:
                continue
            page, line, marker, typ, text = m.groups()
            if CONV["marker"] == "rev" and marker == "-":
                continue
            if CONV["pages"] == "rv" and not PAGE_RV.match(page):
                continue
            if CONV["loci"] == "P" and typ != "P":
                continue
            out.append((page, line, ln, clean(text)))
    return out


def word_list(text):
    """-> list of (sep, word): sep is '', '.', ',' or '\x01' (break); empty words skipped, a run of
    separators merges as break > '.' > ','"""
    rank = {"": 0, ",": 1, ".": 2, "\x01": 3}
    out = []
    sep = ""
    cur = ""
    for ch in text + "\x00":
        if ch in ".,\x01\x00":
            if cur:
                out.append((sep, cur))
                sep = ""
                cur = ""
            if ch != "\x00" and rank[ch] > rank[sep]:
                sep = ch
        else:
            cur += ch
    return out


def valid_word(w):
    if CONV["words"] == "az":
        return re.fullmatch(r"[a-z]+", w) is not None
    return True


def t164_pairs(lines, trace=None):
    comma, clear, within = [], [], []
    for page, line, ln, text in lines:
        wl = word_list(text)
        toks = [tokens(w) for _, w in wl]
        ok = [valid_word(w) for _, w in wl]
        for t, o in zip(toks, ok):
            if not o:
                continue
            for a, b in zip(t, t[1:]):
                if readable(a) and readable(b):
                    within.append((a, b))
        for k in range(1, len(wl)):
            s = wl[k][0]
            if s == "\x01" or not (ok[k - 1] and ok[k]):
                continue
            a, b = toks[k - 1][-1], toks[k][0]
            if readable(a) and readable(b):
                (comma if s == "," else clear).append((a, b))
                if trace is not None and s == ",":
                    trace.append((ln, k, wl[k - 1][1], wl[k][1]))
    return comma, clear, within


def line_struct(text):
    """-> (glyph list, set of token indexes with a space before them, set of break indexes, all valid)"""
    g, sp, brk = [], set(), set()
    allok = True
    for sep, w in word_list(text):
        if not valid_word(w):
            allok = False
        if g and sep == "\x01":
            brk.add(len(g))
        elif g and (sep == "." or (sep == "," and CONV["comma165"] == "space")):
            sp.add(len(g))
        g += tokens(w)
    return g, sp, brk, allok


def t165_spots(zl, it, trace=None):
    zi = {}
    for page, line, ln, text in zl:
        zi.setdefault((page, line), (ln, text))
    ii = {}
    for page, line, ln, text in it:
        ii.setdefault((page, line), (ln, text))
    both, one, none = [], [], []
    stats = {"zl_lines": len(zi), "it_lines": len(ii), "common": 0, "matched": 0, "invalid_lines": 0}
    for key in sorted(zi):
        if key not in ii:
            continue
        stats["common"] += 1
        gz, zsp, zb, zok = line_struct(zi[key][1])
        gi, isp, ib, iok = line_struct(ii[key][1])
        if not (zok and iok):
            stats["invalid_lines"] += 1
            continue
        if CONV["wild"] == "yes":
            if len(gz) != len(gi) or any(a != b and a != "?" and b != "?" for a, b in zip(gz, gi)):
                continue
            g = [a if a != "?" else b for a, b in zip(gz, gi)]
        else:
            if gz != gi:
                continue
            g = gz
        stats["matched"] += 1
        for k in range(1, len(g)):
            a, b = g[k - 1], g[k]
            if k in zb or k in ib:
                continue
            if not (readable(a) and readable(b)):
                continue
            zin, iin = k in zsp, k in isp
            (both if zin and iin else one if zin or iin else none).append((a, b))
            if trace is not None and (zin != iin):
                trace.append((zi[key][0], k, a, b))
    return both, one, none, stats


def mi(pairs):
    n = len(pairs)
    cxy, cx, cy = {}, {}, {}
    for a, b in pairs:
        cxy[(a, b)] = cxy.get((a, b), 0) + 1
        cx[a] = cx.get(a, 0) + 1
        cy[b] = cy.get(b, 0) + 1
    t = 0.0
    for (a, b), c in cxy.items():
        t += (c / n) * math.log2(c * n / (cx[a] * cy[b]))
    return t


def excess(pairs, N, rng):
    sample = list(pairs) if len(pairs) == N else rng.sample(pairs, N)
    real = mi(sample)
    ys = [b for a, b in sample]
    tot = 0.0
    S = int(CONV["shuf"])
    for _ in range(S):
        rng.shuffle(ys)
        tot += mi([(a, y) for (a, b), y in zip(sample, ys)])
    return real - tot / S


def draws(cls_pairs, N, name, ndraw):
    res = []
    for d in range(ndraw):
        rng = random.Random("1394:%s:%d" % (name, d))
        res.append(excess(cls_pairs, N, rng))
    return res


def mean(x):
    return sum(x) / len(x)


def sd(x):
    m = mean(x)
    return math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1))


def rval(c, s, w):
    return (mean(c) - mean(s)) / (mean(w) - mean(s))


def jack(c, s, w):
    n = len(c)
    rs = [rval(c[:i] + c[i + 1:], s[:i] + s[i + 1:], w[:i] + w[i + 1:]) for i in range(n)]
    m = mean(rs)
    return math.sqrt((n - 1) / n * sum((v - m) ** 2 for v in rs))


def summarize(name_x, X, S, W, N, ndraw):
    ex = draws(X, N, name_x, ndraw)
    es = draws(S, N, name_x + "-clear", ndraw)
    ew = draws(W, N, name_x + "-within", ndraw)
    n = len(ex)
    return {
        "N": N,
        "excess": {"x": mean(ex), "clear": mean(es), "within": mean(ew)},
        "se": {"x": sd(ex) / math.sqrt(n), "clear": sd(es) / math.sqrt(n), "within": sd(ew) / math.sqrt(n)},
        "r": rval(ex, es, ew),
        "r_se": jack(ex, es, ew),
        "draws": {"x": ex, "clear": es, "within": ew},
    }


def main(argv):
    args = argv[1:]
    sets, ndraw, pos = [], 20, []
    i = 0
    while i < len(args):
        if args[i] == "--set":
            sets.append(args[i + 1])
            i += 2
        elif args[i] == "--preset":
            assert args[i + 1] == "reviewed"
            sets += ["words=az", "apos=glyph", "dash=space", "marker=rev", "shuf=5"]
            i += 2
        elif args[i] == "--draws":
            ndraw = int(args[i + 1])
            i += 2
        else:
            pos.append(args[i])
            i += 1
    DL, OUT = pos
    for kv in sets:
        k, v = kv.split("=", 1)
        assert k in CONV, k
        CONV[k] = v
    lower_priority()
    zl = read(os.path.join(DL, "ZL3b-n.txt"))
    it = read(os.path.join(DL, "IT2a-n.txt"))
    assert zl and it
    comma, clear, within = t164_pairs(zl)
    both, one, none, stats = t165_spots(zl, it)
    res = {
        "conventions": dict(CONV),
        "draws": ndraw,
        "zl_lines": len(zl),
        "it_lines": len(it),
        "t164_counts": {"comma": len(comma), "clear": len(clear), "within": len(within)},
        "t165_counts": {"both": len(both), "one": len(one), "none": len(none)},
        "t165_lines": stats,
    }
    if len(comma) and len(one):
        res["t164"] = summarize("t164", comma, clear, within, len(comma), ndraw)
        res["t165"] = summarize("t165", one, both, none, len(one), ndraw)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "recount.json"), "w", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    lines = ["conventions " + json.dumps(CONV, sort_keys=True),
             "ZL lines %d IT lines %d" % (len(zl), len(it)),
             "T164 spots comma %d clear %d within %d" % (len(comma), len(clear), len(within)),
             "T165 spots both %d one-only %d none %d  %s" % (len(both), len(one), len(none), json.dumps(stats, sort_keys=True))]
    for k in ("t164", "t165"):
        if k in res:
            r = res[k]
            lines.append("%s N=%d x %+.4f (se %.4f) clear %+.4f (%.4f) within %+.4f (%.4f) r %.4f (jack se %.4f)" % (
                k, r["N"], r["excess"]["x"], r["se"]["x"], r["excess"]["clear"], r["se"]["clear"],
                r["excess"]["within"], r["se"]["within"], r["r"], r["r_se"]))
    text = "\n".join(lines) + "\n"
    with open(os.path.join(OUT, "recount.log"), "w", newline="\n") as f:
        f.write(text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main(sys.argv)
