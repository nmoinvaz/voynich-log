"""T1052: independent recount of T824's shared cross-page three-word repeats.

Usage: python3 -I -B scripts/t1052_recount.py DL OUTDIR [--set key=value ...]
Standard library only. Writes counts.csv and keys_<reading>_<cell>.csv into OUTDIR.
"""
import os
import re
import sys
from collections import Counter, defaultdict

READINGS = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
CELLS = ("A", "B")

# Blind-pass conventions (plan.md): tilde=split, codes=split, apos=split. The values below are the
# conventions adopted after the blind pass missed T790's published ZL3b word counts.
DEFAULTS = {
    "bracket": "0",      # index of the [a:b:c] branch taken
    "brace": "keep",     # keep | drop
    "qmark": "drop",     # drop (word removed, no barrier) | split | keepchunk | barrier
    "gap": "split",      # <-> and <~> : split | join
    "page": "header",    # header | base (f67r1 and f67r2 one page)
    "ros": "off",        # off | on : include fRos-style pages
    "minwords": "40",
    "qfilter": "T",      # $Q value excluded
    "minrun": "3",       # window length
    "codes": "drop",    # @NNN; : split | drop (drop the whole chunk) | join (code removed, letters joined)
    "tilde": "join",    # <~> : split | join (removed like any other tag)
    "raw": "0",          # 1 : tests on the chunk before bracket resolution (all three)
    "rawq": "0",         # 1 : only the ? test is made before bracket resolution
    "rawc": "0",         # 1 : only the @ code test
    "rawa": "0",         # 1 : only the apostrophe test
    "apos": "drop",     # ' : split | join | drop (drop the whole chunk)
}


def set_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(
            ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass


HDR = re.compile(r"^<(f[^>.,]+)>\s*<!(.*)>\s*$")
LOC = re.compile(r"^<(f[^>.,]+)\.(\d+)[^,>]*,([^>]*)>\s*(.*)$")
COMMENT = re.compile(r"<!.*?>")
TAG = re.compile(r"<[^>]*>")
BRACKET = re.compile(r"\[([^\[\]]*)\]")
BRACE = re.compile(r"\{([^{}]*)\}")
WORD = re.compile(r"[a-z]+")


def resolve(text, tog):
    idx = int(tog["bracket"])
    while True:
        new = BRACKET.sub(lambda m: m.group(1).split(":")[min(idx, len(m.group(1).split(":")) - 1)], text)
        if new == text:
            break
        text = new
    if tog["brace"] == "drop":
        text = BRACE.sub("", text)
    elif tog["brace"] != "dropchunk":
        text = text.replace("{", "").replace("}", "")
    return text


def keep_chunk(chunk, tog, out):
    """Apply drop tests on chunk; return the chunk to tokenize or None."""
    if "?" in chunk:
        mode = tog["qmark"]
        if mode == "drop":
            return None
        if mode == "barrier":
            out.append(None)
            return None
    if tog["codes"] == "drop" and "@" in chunk:
        return None
    if tog["brace"] == "dropchunk" and ("{" in chunk or "}" in chunk):
        return None
    if "'" in chunk:
        if tog["apos"] == "drop":
            return None
    return chunk


def words_of(text, tog):
    text = COMMENT.sub("", text)
    text = text.replace("<->", "." if tog["gap"] == "split" else "")
    text = text.replace("<~>", "." if tog["tilde"] == "split" else "")
    text = TAG.sub("", text)
    out = []
    if tog["raw"] == "1":
        parts = re.split(r"[.,]", text)
        for chunk in parts:
            if not chunk.strip():
                continue
            chunk = keep_chunk(chunk, tog, out)
            if chunk is None:
                continue
            chunk = resolve(chunk, tog)
            chunk = chunk.replace("{", "").replace("}", "")
            if tog["codes"] == "join":
                chunk = re.sub(r"@\d+;", "", chunk)
            if tog["apos"] == "join":
                chunk = chunk.replace("'", "")
            out.extend(WORD.findall(chunk))
        return out
    pre = []
    for chunk in re.split(r"[.,]", text):
        if not chunk.strip():
            continue
        if tog["rawq"] == "1" and "?" in chunk and tog["qmark"] == "drop":
            continue
        if tog["rawc"] == "1" and "@" in chunk and tog["codes"] == "drop":
            continue
        if tog["rawa"] == "1" and "'" in chunk and tog["apos"] == "drop":
            continue
        pre.append(chunk)
    for chunk in pre:
        chunk = resolve(chunk, tog)
        chunk = keep_chunk(chunk, tog, out)
        if chunk is None:
            continue
        chunk = chunk.replace("{", "").replace("}", "")
        if tog["codes"] == "join":
            chunk = re.sub(r"@\d+;", "", chunk)
        if tog["apos"] == "join":
            chunk = chunk.replace("'", "")
        out.extend(WORD.findall(chunk))
    return out


def parse(path, tog):
    pages = {}
    order = []
    cur = None
    anomalies = []
    with open(path, encoding="utf-8", newline="") as fh:
        for ln, raw in enumerate(fh, 1):
            line = raw.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            m = HDR.match(line)
            if m:
                tags = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
                cur = {"name": m.group(1), "L": tags.get("L"), "Q": tags.get("Q"),
                       "lines": [], "line": ln}
                pages[m.group(1)] = cur
                order.append(m.group(1))
                continue
            m = LOC.match(line)
            if m:
                if cur is None or m.group(1) != cur["name"]:
                    anomalies.append((ln, "locus page differs from header"))
                    continue
                kind = m.group(3)
                if len(kind) >= 2 and kind[1] == "P":
                    cur["lines"].append((int(m.group(2)), ln, words_of(m.group(4), tog)))
                continue
            if line.startswith("<f"):
                anomalies.append((ln, "unparsed"))
    return pages, order, anomalies


def pid(name, tog):
    if tog["page"] == "base":
        return re.sub(r"(?<=[rv])\d+$", "", name)
    return name


def select(pages, order, tog):
    sel = {c: [] for c in CELLS}
    for name in order:
        p = pages[name]
        if p["L"] not in CELLS or p["Q"] == tog["qfilter"]:
            continue
        if tog["ros"] == "off" and not re.fullmatch(r"f\d+[rv]\d*", name):
            continue
        n = sum(len([w for w in ws if w]) for _, _, ws in p["lines"])
        if n >= int(tog["minwords"]):
            sel[p["L"]].append(name)
    return sel


def slots_of(pages, names, tog):
    k = int(tog["minrun"])
    out = []
    nwords = 0
    for name in names:
        for loc, ln, ws in pages[name]["lines"]:
            nwords += len([w for w in ws if w])
            for i in range(len(ws) - k + 1):
                win = ws[i:i + k]
                if all(win):
                    out.append((pid(name, tog), loc, tuple(win), ln))
    return out, nwords


def repeated(slots):
    pg = defaultdict(set)
    for p, loc, tri, ln in slots:
        pg[tri].add(p)
    return [s for s in slots if len(pg[s[2]]) >= 2]


def shared(a, b):
    """a, b: repeated slot lists (page, locus, triple, line)."""
    ka = Counter((p, loc, t) for p, loc, t, _ in a)
    kb = Counter((p, loc, t) for p, loc, t, _ in b)
    ta = Counter(t for _, _, t, _ in a)
    tb = Counter(t for _, _, t, _ in b)
    strings = [t for t in ta if t in tb]
    copies = sum(min(ta[t], tb[t]) for t in strings)
    common = {k: min(ka[k], kb[k]) for k in ka if k in kb}
    same_key = sum(common.values())
    pages_of = defaultdict(set)
    for (p, loc, t), n in common.items():
        pages_of[t].add(p)
    partner = sum(n for (p, loc, t), n in common.items() if len(pages_of[t]) >= 2)
    strict_string_only = copies
    return {"strings": len(strings), "copies": copies, "same_key": same_key,
            "partner": partner, "common": common, "string_list": strings,
            "dup_keys": sorted(k for k, n in common.items() if n > 1)}


def analyze(dl, tog=None):
    tog = dict(DEFAULTS, **(tog or {}))
    res = {}
    for reading, fname in READINGS:
        pages, order, anomalies = parse(os.path.join(dl, "ivtff", fname), tog)
        sel = select(pages, order, tog)
        res[reading] = {"anomalies": anomalies, "cells": {}}
        for cell in CELLS:
            slots, nwords = slots_of(pages, sel[cell], tog)
            rep = repeated(slots)
            strings = Counter(t for _, _, t, _ in rep)
            res[reading]["cells"][cell] = {
                "pages": len(sel[cell]), "words": nwords, "slots": len(slots),
                "X": len(rep), "rep": rep, "distinct": len(strings),
                "page_names": sel[cell]}
    for cell in CELLS:
        res[cell] = shared(res["ZL3b"]["cells"][cell]["rep"], res["IT2a"]["cells"][cell]["rep"])
        sh = res[cell]
        zs = set(sh["string_list"])
        for reading in ("ZL3b", "IT2a"):
            rep = res[reading]["cells"][cell]["rep"]
            sh["occ_" + reading] = sum(1 for _, _, t, _ in rep if t in zs)
    res["tog"] = tog
    return res


def table(res):
    rows = [("reading", "cell", "metric", "value")]
    for reading, _ in READINGS:
        for cell in CELLS:
            c = res[reading]["cells"][cell]
            for m in ("pages", "words", "slots", "X", "distinct"):
                rows.append((reading, cell, m, c[m]))
    for cell in CELLS:
        s = res[cell]
        for m in ("strings", "copies", "same_key", "partner", "occ_ZL3b", "occ_IT2a"):
            rows.append(("both", cell, m, s[m]))
        rows.append(("both", cell, "dup_keys", len(s["dup_keys"])))
        for reading in ("ZL3b", "IT2a"):
            x = res[reading]["cells"][cell]["X"]
            rows.append((reading, cell, "share_pct", "%.1f" % (100.0 * s["partner"] / x)))
    return rows


def write(res, out):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "counts.csv"), "w", newline="\n", encoding="utf-8") as fh:
        for r in table(res):
            fh.write(",".join(str(x) for x in r) + "\n")
    for reading, _ in READINGS:
        for cell in CELLS:
            rep = res[reading]["cells"][cell]["rep"]
            with open(os.path.join(out, "keys_%s_%s.csv" % (reading, cell)), "w",
                      newline="\n", encoding="utf-8") as fh:
                fh.write("page,locus,line,triple\n")
                for p, loc, t, ln in sorted(rep, key=lambda s: (s[0], s[1], s[3], s[2])):
                    fh.write("%s,%d,%d,%s\n" % (p, loc, ln, " ".join(t)))


def main(argv):
    set_priority()
    args = argv[1:]
    tog = {}
    while "--set" in args:
        i = args.index("--set")
        k, v = args[i + 1].split("=", 1)
        tog[k] = v
        del args[i:i + 2]
    dl, out = args[0], args[1]
    res = analyze(dl, tog)
    write(res, out)
    for r in table(res):
        print(*r)


if __name__ == "__main__":
    main(sys.argv)
