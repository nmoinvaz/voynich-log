"""Recount T817 from its rule and plans.

usage: t1062_recount.py DL OUTDIR [--seeds N] [--draws N] [--set key=value]
"""
import argparse
import ctypes
import math
import os
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from operator import mul, sub

SEED = 1062
DEFAULTS = {
    "alt": "first",  # first | last
    "apos": "drop",  # drop | keep
    "bench": "all",  # all | chsh | none
    "code": "unit",  # unit | chars
    "comma": "space",  # space | join (IT2a and T806 readings)
    "tilde": "gap",  # gap | space
    "edgegap": "no",  # does a gap at a line's end bar the word beside it
    "emptied": "unread",  # unread | vanish: a word with nothing left once marks are dropped
    "space": "sep",  # sep | drop: whitespace inside the text
    "unread": "keep",  # keep | remove
    "parfirst": "tag",  # tag | firstline
    "cell": "page-first-par",  # page-first-par | page-first | page
    "pos": "file",  # file | page | none
    "posfrom": "eligible",  # eligible | all words
    "pages": "all",  # all | rv
}

PAGE = re.compile(r"^<(f\w+)>\s*(?:<!(.*)>)?")
LOCUS = re.compile(r"^<(f\w+)\.(\w+),(.)(.)[^>]*>\s*(.*)$")


def units(word, opt):
    pats = []
    if opt["code"] == "unit":
        pats.append(r"@\d+;")
    if opt["bench"] == "all":
        pats += ["cth", "ckh", "cph", "cfh"]
    if opt["bench"] != "none":
        pats += ["ch", "sh"]
    pats.append(".")
    return re.findall("|".join(pats), word)


def clean(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", "|").replace("<~>", "|" if opt["tilde"] == "gap" else ".")
    text = re.sub(r"<[^>]*>", "", text)
    pick = 0 if opt["alt"] == "first" else -1
    text = re.sub(r"\[([^\]]*)\]", lambda m: m.group(1).split(":")[pick] or "'", text)
    if opt["space"] == "drop":
        return re.sub(r"\s", "", text)
    return text.strip()


def split_line(text, join, opt):
    """Words, the separator before each word, and whether a gap ends the line."""
    if join:
        text = text.replace(",", "")
    words, seps, pending = [], [], ""
    drop = r"[{}']" if opt["apos"] == "drop" else r"[{}]"
    for part in re.split(r"([.,|\s]+)", text):
        if not part:
            continue
        if re.match(r"[.,|\s]", part):
            pending += part
            continue
        part = re.sub(drop, "", part)
        if not part:
            if opt["emptied"] == "vanish":
                continue
            part = "?"
        if opt["unread"] == "remove" and "?" in part:
            continue
        words.append(part)
        seps.append("|" if "|" in pending else "." if "." in pending else "," if pending else "")
        pending = ""
    return words, seps, "|" in pending


def read(path, opt, join=False):
    """Currier B paragraph lines."""
    join = join or opt["comma"] == "join"
    lang, lines, seen = {}, [], set()
    with open(path, encoding="latin-1") as fh:
        for number, raw in enumerate(fh, 1):
            raw = raw.rstrip("\r\n")
            if raw.startswith("#"):
                continue
            m = LOCUS.match(raw)
            if not m:
                m = PAGE.match(raw)
                if m:
                    found = re.search(r"\$L=(\w)", m.group(2) or "")
                    lang[m.group(1)] = found.group(1) if found else None
                continue
            page, locus, _, kind, text = m.groups()
            if kind != "P" or lang.get(page) != "B":
                continue
            if opt["pages"] == "rv" and not re.match(r"f\d+[rv]\d?$", page):
                continue
            first = "<%>" in text if opt["parfirst"] == "tag" else page not in seen
            seen.add(page)
            words, seps, endgap = split_line(clean(text, opt), join, opt)
            lines.append({"page": page, "locus": locus, "file_line": number, "par": first,
                          "words": words, "seps": seps, "endgap": endgap})
    return lines


class Table:
    """Eligible words and the pairs among them."""

    def __init__(self, lines, opt, certain_only):
        self.opt = opt
        self.x, self.page, self.pos, self.cell, self.line = [], [], [], [], []
        self.pairs = {k: ([], []) for k in (1, 2, 3)}
        self.all_pos = []
        self.separators = Counter()
        cell_of = {}
        for number, ln in enumerate(lines):
            words, seps = ln["words"], ln["seps"]
            n = len(words)
            self.separators.update(seps[1:])
            index = {}
            for i, word in enumerate(words):
                cut = units(word, opt)
                self.all_pos.append((ln["page"], i, len(cut), "?" in word))
                if i < 2 or i > n - 2 or "?" in word:
                    continue
                before, after = seps[i], seps[i + 1]
                if opt["edgegap"] == "no":
                    before = before if i else ""
                    after = after if i < n - 1 else ""
                if before == "|" or after == "|":
                    continue
                index[i] = len(self.x)
                key = (ln["page"],)
                if opt["cell"] != "page":
                    key += (cut[0],)
                if opt["cell"] == "page-first-par":
                    key += (ln["par"],)
                self.cell.append(cell_of.setdefault(key, len(cell_of)))
                self.x.append(len(cut))
                self.page.append(ln["page"])
                self.pos.append(i)
                self.line.append(number)
            for k in (1, 2, 3):
                for i, a in index.items():
                    if i + k not in index:
                        continue
                    between = seps[i + 1:i + k + 1]
                    if "|" in between or (certain_only and "," in between):
                        continue
                    self.pairs[k][0].append(a)
                    self.pairs[k][1].append(index[i + k])
        self.prepare()

    def prepare(self):
        totals = defaultdict(list)
        for page, value in zip(self.page, self.x):
            totals[page].append(value)
        mean = {p: sum(v) / len(v) for p, v in totals.items()}
        self.y = [x - mean[p] for x, p in zip(self.x, self.page)]
        if self.opt["pos"] == "page":
            keys = list(zip(self.page, self.pos))
        elif self.opt["pos"] == "none":
            keys = [None] * len(self.x)
        else:
            keys = self.pos
        ids = {}
        self.pid = [ids.setdefault(k, len(ids)) for k in keys]
        self.pn = [0] * len(ids)
        for p in self.pid:
            self.pn[p] += 1
        self.members = defaultdict(list)
        for i, c in enumerate(self.cell):
            self.members[c].append(i)
        # Position means over all written words, unmoved by the null.
        self.fixed_pos = None
        if self.opt["posfrom"] == "all":
            acc = defaultdict(list)
            for page, i, length, unread in self.all_pos:
                if not unread and page in mean:
                    acc[i].append(length - mean[page])
            self.fixed_pos = {p: sum(v) / len(v) for p, v in acc.items()}

    def residuals(self, y):
        if self.opt["pos"] == "none":
            return y
        if self.fixed_pos is not None:
            return [v - self.fixed_pos[p] for v, p in zip(y, self.pos)]
        sums = [0.0] * len(self.pn)
        for p, v in zip(self.pid, y):
            sums[p] += v
        means = [s / n for s, n in zip(sums, self.pn)]
        return list(map(sub, y, map(means.__getitem__, self.pid)))

    def products(self, r):
        get = r.__getitem__
        return [sum(map(mul, map(get, a), map(get, b))) / len(a) if a else 0.0
                for a, b in (self.pairs[k] for k in (1, 2, 3))]

    def exact_null(self):
        """Expected mean product k apart over all exchanges, without drawing."""
        mu, g = {}, {}
        for c, idx in self.members.items():
            vals = [self.y[i] for i in idx]
            n = len(vals)
            mu[c] = math.fsum(vals) / n
            g[c] = math.fsum((v - mu[c]) ** 2 for v in vals) / n / (n - 1) if n > 1 else 0.0
        count = Counter(zip(self.cell, self.pid))
        by_pos = defaultdict(list)
        for (c, p), m in count.items():
            by_pos[p].append((c, m))
        e_sum = [0.0] * len(self.pn)
        for c, p in zip(self.cell, self.pid):
            e_sum[p] += mu[c]
        mean_r = [mu[c] - e_sum[p] / self.pn[p] for c, p in zip(self.cell, self.pid)]
        cache = {}

        def pos_cov(p, q):
            if (p, q) not in cache:
                total = math.fsum(-g[c] * m * count.get((c, q), 0) for c, m in by_pos[p])
                if p == q:
                    total += math.fsum(g[c] * len(self.members[c]) * m for c, m in by_pos[p])
                cache[p, q] = total
            return cache[p, q]

        def one_pos(i, q):
            c = self.cell[i]
            hit = len(self.members[c]) if self.pid[i] == q else 0
            return g[c] * (hit - count.get((c, q), 0))

        out = []
        for k in (1, 2, 3):
            terms = []
            for i, j in zip(*self.pairs[k]):
                p, q = self.pid[i], self.pid[j]
                cov = -g[self.cell[i]] if self.cell[i] == self.cell[j] else 0.0
                cov += pos_cov(p, q) / (self.pn[p] * self.pn[q])
                cov -= one_pos(i, q) / self.pn[q] + one_pos(j, p) / self.pn[p]
                terms.append(mean_r[i] * mean_r[j] + cov)
            out.append(math.fsum(terms) / len(terms))
        return out


def draw_all(tables, seed, draws):
    """Mean products per draw for tables that share words and cells."""
    base = tables[0]
    rng = random.Random(seed)
    groups = [idx for idx in base.members.values() if len(idx) > 1]
    y = list(base.y)
    out = [[] for _ in tables]
    for _ in range(draws):
        for idx in groups:
            values = [y[i] for i in idx]
            rng.shuffle(values)
            for i, v in zip(idx, values):
                y[i] = v
        r = base.residuals(y)
        for store, table in zip(out, tables):
            store.append(table.products(r))
    return out


def d_of(e):
    return e[0] - (e[1] + e[2]) / 2


def score(table, null):
    r = table.residuals(table.y)
    var = math.fsum(v * v for v in r) / len(r)
    obs = table.products(r)
    mean = [math.fsum(row[k] for row in null) / len(null) for k in range(3)]
    e = [(obs[k] - mean[k]) / var for k in range(3)]
    d_draws = [d_of(row) / var for row in null]
    d_obs = d_of(obs) / var
    exact = [(obs[k] - m) / var for k, m in enumerate(table.exact_null())]
    return {
        "eligible": len(table.x), "pairs1": len(table.pairs[1][0]),
        "pairs2": len(table.pairs[2][0]), "pairs3": len(table.pairs[3][0]),
        "E1": e[0], "E2": e[1], "E3": e[2], "D": d_of(e),
        "p": (1 + sum(v >= d_obs for v in d_draws)) / (1 + len(d_draws)),
        "exact_E1": exact[0], "exact_E2": exact[1], "exact_E3": exact[2], "exact_D": d_of(exact),
        "D_margin": d_obs - max(d_draws),
        "se_E1": statistics.stdev(row[0] / var for row in null) / math.sqrt(len(null)),
        "se_D": statistics.stdev(d_draws) / math.sqrt(len(null)),
    }


def readings(dl, opt):
    zl = read(os.path.join(dl, "ZL3b-n.txt"), opt)
    joined = read(os.path.join(dl, "ZL3b-n.txt"), opt, join=True)
    it = read(os.path.join(dl, "IT2a-n.txt"), opt)
    return [
        [("zl_certain", Table(zl, opt, True)), ("zl_all", Table(zl, opt, False))],
        [("zl_joined", Table(joined, opt, False))],
        [("it2a_all", Table(it, opt, False))],
    ]


def run(dl, opt, seed, draws):
    out = {}
    for group in readings(dl, opt):
        tables = [t for _, t in group]
        for (name, table), null in zip(group, draw_all(tables, seed, draws)):
            out[name] = score(table, null)
            out[name]["certain_seps"] = table.separators["."]
            out[name]["doubtful_seps"] = table.separators[","]
            out[name]["gap_seps"] = table.separators["|"]
    return out


COUNTS = ["eligible", "pairs1", "pairs2", "pairs3", "certain_seps", "doubtful_seps", "gap_seps"]
VALUES = ["E1", "E2", "E3", "D", "p", "exact_E1", "exact_E2", "exact_E3", "exact_D", "D_margin",
          "se_E1", "se_D"]


def below_normal():
    if os.name == "nt":
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
        if not k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000):
            sys.exit("could not lower priority")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("outdir")
    ap.add_argument("--seeds", type=int, default=0, help="further seeds after 1062")
    ap.add_argument("--draws", type=int, default=999)
    ap.add_argument("--set", action="append", default=[])
    args = ap.parse_args()
    below_normal()
    opt = dict(DEFAULTS)
    for item in args.set:
        key, value = item.split("=")
        if key not in opt:
            sys.exit(f"unknown key {key}")
        opt[key] = value
    os.makedirs(args.outdir, exist_ok=True)
    names = ["zl_certain", "zl_joined", "it2a_all", "zl_all"]
    result = run(args.dl, opt, SEED, args.draws)
    with open(os.path.join(args.outdir, "cells.csv"), "w", newline="\n") as fh:
        fh.write("reading," + ",".join(COUNTS + VALUES) + "\n")
        for name in names:
            row = result[name]
            fh.write(",".join([name] + [str(row[c]) for c in COUNTS]
                              + [f"{row[v]:.6f}" for v in VALUES]) + "\n")
    if args.seeds:
        with open(os.path.join(args.outdir, "seeds.csv"), "w", newline="\n") as fh:
            fh.write("seed,reading,E1,D,p\n")
            for seed in range(SEED + 1, SEED + 1 + args.seeds):
                more = run(args.dl, opt, seed, args.draws)
                for name in names:
                    row = more[name]
                    fh.write(f"{seed},{name},{row['E1']:.6f},{row['D']:.6f},{row['p']:.6f}\n")
                fh.flush()


if __name__ == "__main__":
    main()
