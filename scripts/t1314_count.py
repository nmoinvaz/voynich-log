"""Independent recount of T225's core-pair information grid."""
import argparse
import csv
import hashlib
import math
import os
import random
import re
from collections import Counter

SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
CELLS = [(a, b) for a in range(3) for b in range(3)]
BASE = dict(loci="P", comma="split", glyphs="units", near=1, unread="break", gap="split",
            shuffle="pairs", folios="all")
VARIANTS = {
    "primary": {},
    "all_loci": dict(loci="all"),
    "comma_joins": dict(comma="join"),
    "raw_eva": dict(glyphs="eva"),
    "near_identical": dict(near=0),
    "near_two": dict(near=2),
    "unread_kept": dict(unread="keep"),
    "unread_dropped": dict(unread="drop"),
    "gap_joins": dict(gap="join"),
    "shuffle_page": dict(shuffle="page"),
    "shuffle_line": dict(shuffle="line"),
}
UNIT = re.compile("cth|ckh|cph|cfh|ch|sh|.")


def read_pages(path, opt):
    """Return {section: [page, ...]}, a page being a list of lines of words (None = unreadable)."""
    with open(path, "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise SystemExit("unexpected data file")
    sections = {"A": [], "B": []}
    page = None
    for line in raw.decode("ascii", "strict").splitlines():
        if line.startswith("#"):
            continue
        head = re.match(r"<(f[^.>]+)>\s*(.*)", line)
        if head:
            lang = re.search(r"\$L=(\w)", head[2])
            if opt["folios"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", head[1]):
                lang = None
            page = [] if lang else None
            if lang:
                sections[lang[1]].append(page)
            continue
        locus = re.match(r"<f[^.>]+\.\w+,.(\w\w)[^>]*>\s*(.*)", line)
        if not locus:
            if line.strip():
                raise SystemExit("unparsed line: " + line)
            continue
        if page is None or (opt["loci"] == "P" and locus[1][0] != "P"):
            continue
        text = locus[2].replace("<->", "." if opt["gap"] == "split" else "")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = text.replace("{", "").replace("}", "").strip()
        text = text.replace(",", "." if opt["comma"] == "split" else "")
        words = [w for w in text.split(".") if w]
        if opt["unread"] != "keep":
            words = [w if re.fullmatch("[a-z]+", w) else None for w in words]
        if opt["unread"] == "drop":
            words = [w for w in words if w]
        page.append(words)
    return sections


def glyphs(word, opt):
    return tuple(UNIT.findall(word)) if opt["glyphs"] == "units" else tuple(word)


def within(x, y, k):
    """True if the edit distance of x and y is at most k."""
    if abs(len(x) - len(y)) > k:
        return False
    row = list(range(len(y) + 1))
    for i, gx in enumerate(x, 1):
        prev, row[0] = row[0], i
        for j, gy in enumerate(y, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (gx != gy))
    return row[-1] <= k


class Text:
    """Words of one section as ids, with each cell's core id per word."""

    def __init__(self, pages, opt):
        self.ids = {}
        self.pages = [[[None if w is None else self.ids.setdefault(glyphs(w, opt), len(self.ids))
                        for w in line] for line in page] for page in pages]
        self.words = list(self.ids)
        self.cores = []
        for a, b in CELLS:
            seen = {}
            self.cores.append([seen.setdefault(w[a:max(a, len(w) - b)], len(seen))
                               for w in self.words])
        self.k = opt["near"]
        self.memo = {}

    def pairs(self, pages):
        first, second = [], []
        memo, words = self.memo, self.words
        for page in pages:
            for line in page:
                for u, v in zip(line, line[1:]):
                    if u is None or v is None:
                        continue
                    near = memo.get((u, v))
                    if near is None:
                        near = memo[u, v] = within(words[u], words[v], self.k)
                    if not near:
                        first.append(u)
                        second.append(v)
        return first, second


def entropy(values):
    n = len(values)
    return math.log2(n) - sum(c * math.log2(c) for c in Counter(values).values()) / n


def shuffled(pages, scope, rng):
    out = []
    for page in pages:
        if scope == "line":
            new = [rng.sample(line, len(line)) for line in page]
        else:
            flat = [w for line in page for w in line]
            rng.shuffle(flat)
            it = iter(flat)
            new = [[next(it) for _ in line] for line in page]
        out.append(new)
    return out


def run(pages, opt, draws, seed):
    """Return (pair count, [(MI, null mean, null sd, excess, null draws)] per cell)."""
    text = Text(pages, opt)
    rng = random.Random(seed)
    first, second = text.pairs(text.pages)
    n = len(first)
    size = len(text.words)
    xs = [[core[u] * size for u in first] for core in text.cores]
    ys = [[core[v] for v in second] for core in text.cores]
    mis = [entropy(x) + entropy(y) - entropy([i + j for i, j in zip(x, y)])
           for x, y in zip(xs, ys)]
    null = [[] for _ in CELLS]
    if opt["shuffle"] == "pairs":
        fixed = [entropy(x) + entropy(y) for x, y in zip(xs, ys)]
        order = list(range(n))
        for _ in range(draws):
            rng.shuffle(order)
            for c, (x, y) in enumerate(zip(xs, ys)):
                null[c].append(fixed[c] - entropy([i + y[j] for i, j in zip(x, order)]))
    else:
        for _ in range(draws):
            f, s = text.pairs(shuffled(text.pages, opt["shuffle"], rng))
            for c, core in enumerate(text.cores):
                x = [core[u] * size for u in f]
                y = [core[v] for v in s]
                null[c].append(entropy(x) + entropy(y) - entropy([i + j for i, j in zip(x, y)]))
    out = []
    for mi, d in zip(mis, null):
        mean = math.fsum(d) / len(d)
        sd = math.sqrt(math.fsum((v - mean) ** 2 for v in d) / (len(d) - 1))
        out.append((mi, mean, sd, mi - mean, d))
    return n, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--data", default=os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt"))
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--draws", type=int, help="override every variant's draw count")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "counts.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("variant section a b pairs mi null_mean null_sd excess".split())
        for name, change in VARIANTS.items():
            if args.only and name not in args.only:
                continue
            opt = dict(BASE, **change)
            sections = read_pages(args.data, opt)
            draws = args.draws or (1000 if name == "primary" else 200)
            for sec in "AB":
                n, res = run(sections[sec], opt, draws, 1314)
                for (a, b), (mi, mean, sd, excess, _) in zip(CELLS, res):
                    w.writerow([name, sec, a, b, n, f"{mi:.6f}", f"{mean:.6f}", f"{sd:.6f}",
                                f"{excess:.6f}"])
                f.flush()


if __name__ == "__main__":
    main()
