"""Recount of T104's Voynich line-edge shares. Usage: t1435_recount.py IVTFF_DIR OUTDIR"""
import csv
import ctypes
import hashlib
import math
import os
import re
import sys
from collections import Counter

if os.name == "nt":
    k32 = ctypes.windll.kernel32
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)

BLIND = {
    "pages": "all",        # all | rv (only f<n>r/v)
    "loci": "P",           # P | all
    "comma": "split",      # split | join
    "drawing": "split",    # <-> split | join
    "tilde": "split",      # <~> split | join
    "alt": "first",        # first | second
    "braces": "keep",      # keep | delete
    "badword": "drop",     # drop | strip | dropline
    "glyphs": "compound",  # compound | chsh | letter
    "minwords": 2,         # 1 | 2 | 3
    "single": "first",     # class of a one-word line: first | last
    "classes": "three",    # three | edge (edge against the rest)
}
# blind choices replaced by t101_104.py's where the report and task row are silent
CODE = dict(BLIND, pages="rv", minwords=3, tilde="join")
NAMED = {"blind": BLIND, "committed": CODE, "logged": dict(CODE, braces="delete")}

HEADER = re.compile(r"<(f[^.>,]+)>\s*<!(.*)>")
LOCUS = re.compile(r"<(f[^.>,]+)\.[^,>]+,[@+*=&~/!](.)[^>]*>\s*(.*)")
GLYPHS = {
    "compound": re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]"),
    "chsh": re.compile(r"ch|sh|[a-z]"),
    "letter": re.compile(r"[a-z]"),
}


def words_of(text, opt):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", "." if opt["drawing"] == "split" else "")
    text = text.replace("<~>", "." if opt["tilde"] == "split" else "")
    text = re.sub(r"<[^>]*>", "", text)
    pick = 1 if opt["alt"] == "first" else 2
    text = re.sub(r"\[([^\]:]*):([^\]]*)\]", lambda m: m.group(pick).split(":")[0], text)
    if opt["braces"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    if opt["comma"] == "join":
        text = text.replace(",", "")
    return [w for w in re.split(r"[.,\s]+", text) if w]


def read_lines(path, opt):
    """[(language, page, [word, ...], file line number)] with words already filtered."""
    lang, out = {}, []
    with open(path, encoding="utf-8", errors="strict") as fh:
        for number, raw in enumerate(fh, 1):
            raw = raw.rstrip("\r\n")
            head = HEADER.match(raw)
            if head:
                found = re.search(r"\$L=(\w)", head.group(2))
                lang[head.group(1)] = found.group(1) if found else None
                continue
            m = LOCUS.match(raw)
            if not m:
                continue
            page, kind, text = m.groups()
            if opt["loci"] == "P" and kind != "P":
                continue
            if opt["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            if lang.get(page) not in ("A", "B"):
                continue
            words = words_of(text, opt)
            good = [w for w in words if re.fullmatch(r"[a-z]+", w)]
            if opt["badword"] == "strip":
                good = [s for s in (re.sub(r"@\d+;|[^a-z]", "", w) for w in words) if s]
            elif opt["badword"] == "dropline" and len(good) != len(words):
                continue
            if len(good) >= opt["minwords"]:
                out.append((lang[page], page, good, number))
    return out


def entropy(counts):
    n = sum(counts.values())
    return -math.fsum(c / n * math.log2(c / n) for c in counts.values() if c)


def share(pairs):
    """I(position; symbol) / H(symbol) and its parts."""
    sym = Counter(s for _, s in pairs)
    pos = Counter(p for p, _ in pairs)
    h = entropy(sym)
    mi = h + entropy(pos) - entropy(Counter(pairs))
    return mi / h, mi, h


def measure(lines, language, opt):
    pattern = GLYPHS[opt["glyphs"]]
    first, last = [], []
    n_lines = 0
    for lg, _, words, _ in lines:
        if lg != language:
            continue
        n_lines += 1
        for i, w in enumerate(words):
            is_first = i == 0 and (len(words) > 1 or opt["single"] == "first")
            is_last = i == len(words) - 1 and not is_first
            g = pattern.findall(w)
            if opt["classes"] == "three":
                cls_first = cls_last = "F" if is_first else "L" if is_last else "M"
            else:
                cls_first = "F" if is_first else "rest"
                cls_last = "L" if is_last else "rest"
            first.append((cls_first, g[0]))
            last.append((cls_last, g[-1]))
    return n_lines, len(first), share(first), share(last), Counter(first), Counter(last)


def variants(base):
    yield "base", dict(base)
    choices = {
        "pages": ["all", "rv"], "loci": ["P", "all"], "comma": ["split", "join"],
        "drawing": ["split", "join"], "tilde": ["split", "join"], "alt": ["first", "second"],
        "braces": ["keep", "delete"], "badword": ["drop", "strip", "dropline"],
        "glyphs": ["compound", "chsh", "letter"], "minwords": [1, 2, 3],
        "single": ["first", "last"], "classes": ["three", "edge"],
    }
    for key, values in choices.items():
        for v in values:
            if v != base[key]:
                yield f"{key}={v}", dict(base, **{key: v})


def run(data, out, base):
    path = os.path.join(data, "ZL3b-n.txt")
    os.makedirs(out, exist_ok=True)
    rows = []
    for name, opt in variants(base):
        lines = read_lines(path, opt)
        for language in "AB":
            n, words, f, l, cf, cl = measure(lines, language, opt)
            rows.append([name, language, n, words,
                         f"{100 * f[0]:.6f}", f"{100 * l[0]:.6f}",
                         f"{f[1]:.9f}", f"{f[2]:.9f}", f"{l[1]:.9f}", f"{l[2]:.9f}"])
            if name == "base":
                with open(os.path.join(out, f"cells_{language}.csv"), "w", newline="\n") as fh:
                    w = csv.writer(fh, lineterminator="\n")
                    w.writerow(["edge", "position", "symbol", "count"])
                    for edge, cells in (("first", cf), ("last", cl)):
                        for (p, s), c in sorted(cells.items()):
                            w.writerow([edge, p, s, c])
    with open(os.path.join(out, "counts.csv"), "w", newline="\n") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["reading", "language", "lines", "words", "first_pct", "last_pct",
                    "first_mi", "first_h", "last_mi", "last_h"])
        w.writerows(rows)
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    with open(os.path.join(out, "inputs.csv"), "w", newline="\n") as fh:
        fh.write(f"file,sha256\nZL3b-n.txt,{digest}\n")
    return rows


def main(argv):
    """argv: IVTFF_DIR OUTDIR [blind|committed|logged] [key=value ...]"""
    items = argv[2:]
    base = dict(NAMED[items.pop(0) if items and "=" not in items[0] else "blind"])
    for item in items:
        key, value = item.split("=")
        base[key] = int(value) if key == "minwords" else value
    run(argv[0], argv[1], base)
    for row in csv.reader(open(os.path.join(argv[1], "counts.csv"))):
        print(",".join(row[:6]))


if __name__ == "__main__":
    main(sys.argv[1:])
