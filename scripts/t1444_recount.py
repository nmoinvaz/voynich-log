"""T1444: independent recount of T671's Voynich row. Standard library only.

usage: python3 -I -B t1444_recount.py IVTFF_DIR OUT_DIR [--draws N] [--set key=value]
"""
import argparse
import hashlib
import json
import operator
import random
import re
import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations
from pathlib import Path

LAGS = range(1, 11)
SIZE = 12000

# Defaults are the reviewed code's conventions; each alternative is run once beside them.
DEFAULT = {
    "loci": "P",          # P | all
    "pages": "rv",        # rv | all: rv leaves out pages such as fRos
    "comma": "split",     # split | join
    "tilde": "join",      # join | break: what <~> does to the words around it
    "braces": "delete",   # delete | keep
    "unreadable": "drop", # drop | keep
    "minpage": "12",      # pages with fewer tokens are left out of the rhythm test
    "t1": "full",         # full | first 12,000 tokens
    "t2": "first",
    "t3": "full",
    "pairs": "page",      # page | stream
    "overlap": "jaccard", # jaccard | smaller
}
OTHERS = {"loci": "all", "pages": "all", "comma": "join", "tilde": "break", "braces": "keep",
          "unreadable": "keep", "minpage": "0", "t1": "first", "t2": "full", "t3": "first",
          "pairs": "stream", "overlap": "smaller"}

RV = re.compile(r"f[0-9]+[rv][0-9]?")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.([0-9a-z]+),[@+*=&~/!]([A-Z])[0-9a-z]>\s*(.*)$")


def below_normal():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def words_of(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".")
    if opt["tilde"] == "break":
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if opt["braces"] == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    if opt["comma"] == "join":
        text = text.replace(",", "")
    found = [w for w in re.split(r"[.,\s]+", text) if w]
    if opt["unreadable"] == "drop":
        found = [w for w in found if re.fullmatch(r"[a-z]+", w)]
    return found


def read_lines(path, opt):
    """[(page, locus, [words])] in file order, lines without words left out."""
    lines = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LOCUS.match(raw)
        if not m:
            continue
        page, locus, kind, text = m.groups()
        if opt["loci"] == "P" and kind != "P":
            continue
        if opt["pages"] == "rv" and not RV.fullmatch(page):
            continue
        found = words_of(text, opt)
        if found:
            lines.append((page, locus, found))
    return lines


def take(lines, how):
    """Cut the token stream to the sample, splitting the last line if needed."""
    if how == "full":
        return lines
    out, left = [], SIZE
    for page, locus, words in lines:
        if left <= 0:
            break
        out.append((page, locus, words[:left]))
        left -= len(words[:left])
    return out


def by_page(lines):
    pages = []
    last = None
    for page, _, words in lines:
        if page != last:
            pages.append([])
            last = page
        pages[-1].extend(words)
    return pages


def observed(pages, k, opt):
    if opt["pairs"] == "stream":
        s = [w for p in pages for w in p]
        return sum(map(operator.eq, s, s[k:])), max(len(s) - k, 0)
    hits = sum(sum(map(operator.eq, p, p[k:])) for p in pages)
    return hits, sum(max(len(p) - k, 0) for p in pages)


def exact_expected(pages, k, opt):
    """Expected number of equal pairs at lag k with words shuffled inside each page."""
    counts = [Counter(p) for p in pages]
    same = [Fraction(sum(c * (c - 1) for c in cnt.values()), len(p) * (len(p) - 1))
            if len(p) > 1 else Fraction(0) for p, cnt in zip(pages, counts)]
    if opt["pairs"] == "page":
        return sum((len(p) - k) * same[i] for i, p in enumerate(pages) if len(p) > k)
    owner = [i for i, p in enumerate(pages) for _ in p]
    total = Fraction(0)
    for (a, b), n in Counter(zip(owner, owner[k:])).items():
        if a == b:
            total += n * same[a]
        else:
            hit = sum(c * counts[b][w] for w, c in counts[a].items())
            total += n * Fraction(hit, len(pages[a]) * len(pages[b]))
    return total


def drawn(pages, draws, opt):
    ids = {}
    base = [[ids.setdefault(w, len(ids)) for w in p] for p in pages]
    rng = random.Random("t1444")
    out = {k: [] for k in LAGS}
    for _ in range(draws):
        shuffled = []
        for p in base:
            q = p[:]
            rng.shuffle(q)
            shuffled.append(q)
        for k in LAGS:
            out[k].append(observed(shuffled, k, opt)[0])
    return out


def rhythm(lines, draws, opt):
    pages = [p for p in by_page(lines) if len(p) >= int(opt["minpage"])]
    null = drawn(pages, draws, opt) if draws else None
    rows = {}
    for k in LAGS:
        hits, pairs = observed(pages, k, opt)
        exp = exact_expected(pages, k, opt)
        row = {"hits": hits, "pairs": pairs,
               "exact_expected": float(exp),
               "exact_ratio": float(hits / exp),
               "exact_fraction": "%d/%d" % (hits / exp).as_integer_ratio()}
        if draws:
            mean = sum(null[k]) / draws
            var = sum((x - mean) ** 2 for x in null[k]) / (draws - 1)
            row["mean_drawn"] = mean
            row["ratio"] = hits / mean
            row["se"] = hits / mean ** 2 * (var / draws) ** 0.5
        else:
            row["ratio"] = row["exact_ratio"]
            row["se"] = 0.0
        rows[k] = row
    return rows


def reuse(lines):
    c = Counter(w for _, _, words in lines for w in words)
    total = sum(c.values())
    often = [n for n in c.values() if n >= 5]
    return {"tokens": total, "types": len(often), "covered": sum(often),
            "share": 100 * sum(often) / total}


def mean(pairs):
    by_size = Counter()
    for hit, size in pairs:
        by_size[size] += hit
    return sum(Fraction(h, s) for s, h in by_size.items()) / len(pairs)


def drift(lines, opt):
    pages = {}
    for page, _, words in lines:
        pages.setdefault(page, []).append(set(words))
    near, far = [], []
    for sets in pages.values():
        for i, j in combinations(range(len(sets)), 2):
            gap = j - i
            if gap != 1 and gap < 6:
                continue
            a, b = sets[i], sets[j]
            size = len(a | b) if opt["overlap"] == "jaccard" else min(len(a), len(b))
            (near if gap == 1 else far).append((len(a & b), size))
    near_mean, far_mean = mean(near), mean(far)
    return {"near_pairs": len(near), "far_pairs": len(far), "near": float(near_mean),
            "far": float(far_mean), "ratio": float(near_mean / far_mean),
            "ratio_fraction": "%d/%d" % (near_mean / far_mean).as_integer_ratio()}


def measure(path, opt, draws):
    everything = read_lines(path, opt)
    cut = {t: take(everything, opt[t]) for t in ("t1", "t2", "t3")}
    t1_pages = by_page(cut["t1"])
    return {"options": opt, "draws": draws,
            "all_tokens": sum(len(w) for _, _, w in everything),
            "pages": len(t1_pages),
            "t1_pages_used": sum(len(p) >= int(opt["minpage"]) for p in t1_pages),
            "t2_last_locus": "%s.%s" % cut["t2"][-1][:2],
            "T1": rhythm(cut["t1"], draws, opt), "T2": reuse(cut["t2"]),
            "T3": drift(cut["t3"], opt)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--draws", type=int, default=2000)
    ap.add_argument("--set", action="append", default=[])
    args = ap.parse_args()
    below_normal()

    base = dict(DEFAULT)
    for item in args.set:
        key, value = item.split("=")
        assert key in base, key
        base[key] = value

    path = args.ivtff / "ZL3b-n.txt"
    result = {"data": path.name,
              "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
              "judged": measure(path, base, args.draws), "variants": {}}
    for key, value in OTHERS.items():
        if base[key] != value:
            result["variants"][f"{key}={value}"] = measure(path, dict(base, **{key: value}), 0)

    args.out.mkdir(parents=True, exist_ok=True)
    text = json.dumps(result, indent=1) + "\n"
    (args.out / "recount.json").write_text(text, encoding="utf-8", newline="\n")

    for name, r in [("judged", result["judged"])] + list(result["variants"].items()):
        lags = " ".join("%.3f" % r["T1"][k]["ratio"] for k in LAGS)
        print("%-18s tok %6d types %4d share %.2f ovl %.3f | %s"
              % (name, r["T2"]["tokens"], r["T2"]["types"], r["T2"]["share"],
                 r["T3"]["ratio"], lags))


if __name__ == "__main__":
    main()
