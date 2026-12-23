#!/usr/bin/env python3
"""T1496: independent recount of T864's context depth curves.
Usage: t1496_recount.py DL OUTDIR [--set key=value ...] [--only voynich|bible]
Defaults are the reviewed conventions for the steps T864's reports leave unstated.
"""
import html
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ORDERS = 7
READINGS = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
OPTS = {"gap": "join", "tag": "join", "comma": "split", "brace": "keep", "alt": "first",
        "pages": "rv", "word": "whole", "start": "logged", "vocab": "stream", "line": "space",
        "loo": "all", "k": "1", "glyph": "chsh",
        "latin": "fold", "stretch": "13", "markup": "keep"}
LANGS = ("Afrikaans Albanian Bulgarian Croatian Czech Dutch English Finnish French German Hungarian "
         "Italian Latin Lithuanian Polish Portuguese Romanian Spanish Swedish").split()
SIZES = {"A": 11200, "B": 23000}
FRACS = (.05, .25, .45, .65, .85)
SEG = re.compile(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", re.S)

PAGE = re.compile(r"^<(f[0-9a-zA-Z]+)>\s*(.*)$")
LOCUS = re.compile(r"^<(f[0-9a-zA-Z]+)\.[^,>]+,([^>]*)>\s*(.*)$")


def words(text, o):
    if o["gap"] == "space":
        text = text.replace("<->", ".")
    text = re.sub(r"<[^>]*>", "" if o["tag"] == "join" else ".", text)
    pick = 1 if o["alt"] == "first" else 2
    text = re.sub(r"\[([^:\]]*):([^:\]]*)[^\]]*\]", lambda m: m.group(pick), text)
    text = re.sub(r"\{([^}]*)\}", lambda m: m.group(1) if o["brace"] == "keep" else "", text)
    text = text.replace(",", "." if o["comma"] == "split" else "")
    chunks = [c for c in re.split(r"[.\s]+", text) if c]
    if o["word"] == "whole":
        return [c for c in chunks if re.fullmatch(r"[a-z]+", c)]
    return [w for c in chunks for w in re.findall(r"[a-z]+", c)]


def load(path, o):
    """Lines of words per Currier language, P loci in file order."""
    out = {"A": [], "B": []}
    lang = page = None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LOCUS.match(raw)
        if m:
            name, kind, text = m.groups()
            if name == page and lang in out and kind[1:2] == "P":
                out[lang].append(words(text, o))
            continue
        m = PAGE.match(raw)
        if m:
            page = m.group(1)
            found = re.search(r"\$L=(\w)", m.group(2))
            lang = found.group(1) if found else None
            if o["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
                lang = None
    return out


def glyphs(word, o):
    if o["glyph"] == "chsh":
        word = word.replace("ch", "C").replace("sh", "S")
    return word


def stream(lines, o, spaced):
    if not spaced:
        return "".join(glyphs(w, o) for line in lines for w in line)
    if o["line"] == "space":
        return "".join(glyphs(w, o) + " " for line in lines for w in line)
    return "\n".join(" ".join(glyphs(w, o) for w in line) for line in lines if line) + "\n"


def curve(s, o):
    """h_0..h_6 in bits per symbol."""
    k = float(o["k"])
    vocab = len(set(s))
    start = o["start"]
    if start == "pad":
        s = " " * (ORDERS - 1) + s
        first = ORDERS - 1
    elif start == "wrap":
        s = s[-(ORDERS - 1):] + s
        first = ORDERS - 1
    else:
        first = 0
    if start == "logged":
        first = ORDERS - 1
    n_pos = len(s)
    prob = [1.0 / vocab] * n_pos
    out = []
    for n in range(ORDERS):
        lo = {"skip_n": n, "skip_max": ORDERS - 1, "logged": n}.get(start, first)
        ctxs = [s[max(0, i - n):i] for i in range(lo, n_pos)]
        grams = [s[max(0, i - n):i + 1] for i in range(lo, n_pos)]
        cc, cg = Counter(ctxs), Counter(grams)
        own = 1 if o["loo"] == "all" else 0
        logs = []
        for j, i in enumerate(range(lo, n_pos)):
            p = (cg[grams[j]] - own + k * prob[i]) / (cc[ctxs[j]] - own + k)
            prob[i] = p
            if start != "logged" or i >= first:
                logs.append(math.log2(p))
        out.append(-math.fsum(logs) / len(logs))
    return out


def summarize(h):
    best = min(range(ORDERS), key=h.__getitem__)
    return {"h": h, "min_order": best, "h2_h3": h[2] - h[3]}


def voynich(dl, o):
    res = {}
    for reading, name in READINGS:
        cells = load(Path(dl) / "ivtff" / name, o)
        for lang in "AB":
            lines = cells[lang]
            assert lines, (reading, lang)
            for spaced in (True, False):
                s = stream(lines, o, spaced)
                res[f"{reading}-{lang}-{'space' if spaced else 'nospace'}"] = dict(
                    summarize(curve(s, o)), lines=len(lines),
                    words=sum(map(len, lines)), symbols=len(s), vocab=len(set(s)))
    return res


def bible_words(path, lang, o):
    words = []
    for seg in SEG.findall(path.read_text(encoding="utf-8")):
        if o["markup"] == "strip":
            seg = re.sub(r"<[^>]*>", " ", seg)
        found = re.findall(r"[^\W\d_]+", html.unescape(seg).lower())
        if lang == "Latin" and o["latin"] == "fold":
            found = [w.replace("j", "i").replace("v", "u") for w in found]
        words += found
    return words


def stretches(words, n):
    starts = (int(f * len(words)) for f in FRACS)
    out = [words[a:a + n] for a in starts if a + n <= len(words)]
    return out or ([words[:n]] if len(words) >= .9 * n else [])


def bible(dl, o):
    res = {}
    for lang in LANGS:
        words = bible_words(Path(dl) / "bible" / f"{lang}.xml", lang, o)
        for size, n in SIZES.items():
            cut = stretches(words, n)
            for i in (int(c) for c in o["stretch"]):
                if i >= len(cut):
                    continue
                for spaced in (True, False):
                    s = (" " if spaced else "").join(cut[i]) + (" " if spaced else "")
                    res[f"{lang}-{i}-{size}-{'space' if spaced else 'nospace'}"] = dict(
                        summarize(curve(s, o)), lines=0, words=len(cut[i]), symbols=len(s),
                        vocab=len(set(s)))
        print("done", lang, file=sys.stderr, flush=True)
    return res


def options(argv):
    o = dict(OPTS)
    for i, a in enumerate(argv):
        if a == "--set":
            key, value = argv[i + 1].split("=")
            assert key in o, key
            o[key] = value
    return o


def below_normal():
    if sys.platform == "win32":
        import ctypes
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        assert k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)


def table(res):
    head = "cell,lines,words,symbols,vocab," + ",".join(f"h{n}" for n in range(ORDERS))
    rows = [head + ",min_order,h2_h3"]
    for name, r in res.items():
        rows.append(",".join([name, str(r["lines"]), str(r["words"]), str(r["symbols"]),
                              str(r["vocab"]), *(f"{x:.6f}" for x in r["h"]),
                              str(r["min_order"]), f"{r['h2_h3']:.6f}"]))
    return "\n".join(rows) + "\n"


def main():
    below_normal()
    dl, outdir = sys.argv[1], Path(sys.argv[2])
    o = options(sys.argv[3:])
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    outdir.mkdir(parents=True, exist_ok=True)
    for name, fn in (("voynich", voynich), ("bible", bible)):
        if only in (None, name):
            res = fn(dl, o)
            (outdir / f"{name}.csv").write_text(table(res), encoding="utf-8", newline="\n")
            (outdir / f"{name}.json").write_text(json.dumps(res, indent=1), encoding="utf-8",
                                                 newline="\n")
    print("ok")


if __name__ == "__main__":
    main()
