"""Independent recount of T403's Voynich rows. Usage: t1339_recount.py DL OUT"""
import itertools
import json
import os
import re
import sys
from collections import Counter

SOURCES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
PAGE = re.compile(r"^<(f[^.>]+)>\s*(<!.*>)?\s*$")
LOCUS = re.compile(r"^<([^.>]+)\.[^,>]+,[^A-Za-z>]*([A-Za-z])[^>]*>\s*(.*)$")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")
KINDS = ("sub", "ins", "del", "swap")
DEFAULT = dict(loci="P", comma="split", odd="drop", symbols="letters", pool="all", gap="join")
SWEEP = dict(loci=("P", "all"), comma=("split", "join"), odd=("drop", "keep"),
             symbols=("letters", "glyphs"), pool=("all", "nonbase"), gap=("join", "split"))


def lower_priority():
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint)
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def read(path):
    """Yield (language, locus type, text) for each locus line."""
    lang = {}
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.rstrip("\r\n")
            m = PAGE.match(line)
            if m:
                found = re.search(r"\$L=([AB])", m.group(2) or "")
                lang[m.group(1)] = found.group(1) if found else None
                continue
            m = LOCUS.match(line)
            if m:
                yield lang.get(m.group(1)), m.group(2), m.group(3)


def words(text, cfg):
    text = re.sub(r"<[-~]>", "." if cfg["gap"] == "split" else "", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    if cfg["comma"] == "join":
        text = text.replace(",", "")
    for w in re.split(r"[.,\s]+", text):
        if w and (cfg["odd"] == "keep" or re.fullmatch("[a-z]+", w)):
            yield w


def tokens(rows, lang, cfg, limit=10000):
    out = []
    for row_lang, kind, text in rows:
        if row_lang != lang or (cfg["loci"] == "P" and kind != "P"):
            continue
        out.extend(words(text, cfg))
        if len(out) >= limit:
            break
    return out[:limit]


def neighbours(w, alphabet):
    n = len(w)
    swap = {w[:i] + (w[i + 1], w[i]) + w[i + 2:] for i in range(n - 1) if w[i] != w[i + 1]}
    sub = {w[:i] + (c,) + w[i + 1:] for i in range(n) for c in alphabet if c != w[i]}
    ins = {w[:i] + (c,) + w[i:] for i in range(n + 1) for c in alphabet}
    dele = {w[:i] + w[i + 1:] for i in range(n)}
    return dict(sub=sub, ins=ins, swap=swap, **{"del": dele})


def count(toks, cfg, min_count=5):
    split = GLYPH.findall if cfg["symbols"] == "glyphs" else list
    freq = Counter(tuple(split(t)) for t in toks)
    base = {w for w, c in freq.items() if c >= min_count}
    pool = set(freq) - base if cfg["pool"] == "nonbase" else set(freq)
    alphabet = sorted({c for w in freq for c in w})
    total = Counter()
    for b in sorted(base):
        for kind, forms in neighbours(b, alphabet).items():
            total[kind] += len(forms & pool)
    res = {k: total[k] for k in KINDS}
    res["pairs"] = sum(total.values())
    res.update(tokens=len(toks), types=len(freq), base=len(base))
    return res


def rows_for(dl):
    return {k: list(read(os.path.join(dl, v))) for k, v in SOURCES.items()}


def cell(data, cfg):
    return {f"{src} {lang}": count(tokens(data[src], lang, cfg), cfg)
            for src in SOURCES for lang in "AB"}


def main():
    lower_priority()
    dl, out = sys.argv[1], sys.argv[2]
    data = rows_for(dl)
    cells = []
    for values in itertools.product(*SWEEP.values()):
        cfg = dict(zip(SWEEP, values))
        cells.append(dict(cfg=cfg, rows=cell(data, cfg)))
    default = next(c["rows"] for c in cells if c["cfg"] == DEFAULT)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "blind.json"), "w", newline="\n") as f:
        json.dump(dict(default_cfg=DEFAULT, default=default, sweep=cells), f, indent=1, sort_keys=True)
        f.write("\n")
    for name, r in default.items():
        print(name, r, f"T={r['swap'] / r['pairs']:.6f}")


if __name__ == "__main__":
    main()
