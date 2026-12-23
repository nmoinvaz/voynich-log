"""T1627 unstated steps: change one reviewed-code convention at a time and list the printed values that move.
Usage, from the repository root: t1627_variants.py"""
import csv, random, re
from collections import Counter

from t1627_blind import RATES, GLYPH, one_edit, order_ranks, pearson, edge_mi
from t1627_check import voynich, chunks, shuffled, lag

BASE = dict(pages="300", pairs="page", partial=True, glyph="units", edit="letters", cells="observed",
            ties="order", seeds=0, rholines="file", lagunit="page", cap=None, braces=False)


def units_of(w, cfg):
    return GLYPH.findall(w) if cfg["glyph"] == "units" else list(w)


def mi_excess(pages, cfg):
    def mi(ps):
        seqs = [[w for l in p for w in l] for p in ps] if cfg["pairs"] == "page" else [l for p in ps for l in p]
        pairs = [(a, b) for s in seqs for a, b in zip(s, s[1:])]
        if cfg["glyph"] == "letters":
            pairs = [(a[-1], b[0]) for a, b in pairs]
        return edge_mi([[list(p)] for p in pairs])
    null = []
    for s in range(cfg["seeds"], cfg["seeds"] + 5):
        rng = random.Random(s)
        sh = []
        for p in pages:
            words = [w for l in p for w in l]
            it = iter(rng.sample(words, len(words)))
            sh.append([[next(it) for _ in l] for l in p])
        null.append(mi(sh))
    return mi(pages) - sum(null) / 5


def share(pages, cfg):
    hit = n = 0
    for p in pages:
        seq = [tuple(GLYPH.findall(w)) if cfg["edit"] == "units" else w for w in p]
        for i, w in enumerate(seq):
            n += 1
            hit += any(one_edit(v, w) for v in seq[max(0, i - 10):i])
    return hit / n


def reuse(pages, cfg):
    null = [share(shuffled(pages, s), cfg) for s in range(cfg["seeds"], cfg["seeds"] + 5)]
    return 100 * (share(pages, cfg) - sum(null) / 5)


def mean_ranks(v):
    order = sorted(range(len(v)), key=v.__getitem__)
    r, i = [0.0] * len(v), 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            r[k] = (i + j) / 2
        i = j + 1
    return r


def rho(lines, cfg):
    across, within = Counter(), Counter()
    for line in lines:
        g = [units_of(w, cfg) for w in line]
        across.update((a[-1], b[0]) for a, b in zip(g, g[1:]))
        for u in g:
            within.update(zip(u, u[1:]))
    al, ar, wl, wr = Counter(), Counter(), Counter(), Counter()
    for (a, b), c in across.items():
        al[a] += c
        ar[b] += c
    for (a, b), c in within.items():
        wl[a] += c
        wr[b] += c
    an, wn = sum(across.values()), sum(within.values())
    cells = list(across) if cfg["cells"] == "observed" else [(a, b) for a in al for b in ar]
    x, y = [], []
    for a, b in cells:
        e = al[a] * ar[b] / an
        if e >= 20 and wl[a] and wr[b]:
            x.append(across[a, b] / e)
            y.append(within[a, b] / (wl[a] * wr[b] / wn))
    rank = order_ranks if cfg["ties"] == "order" else mean_ranks
    return pearson(rank(x), rank(y))


def lag_lines(lines, k):
    """pairs inside a line, expectation from 300-word pages"""
    flat = [w for l in lines for w in l]
    pages = chunks(flat)
    obs = exp = 0.0
    pos = 0
    where = [i // 300 for i in range(len(flat))]
    ps = []
    for p in pages:
        c = Counter(p)
        ps.append(sum(v * (v - 1) for v in c.values()) / (len(p) * (len(p) - 1)) if len(p) > 1 else 0)
    for line in lines:
        for i in range(len(line) - k):
            obs += line[i] == line[i + k]
            exp += ps[where[pos + i]]
        pos += len(line)
    return obs / exp


def paginate(lines, cfg):
    """lines: [(page name, words)] -> list of pages, each a list of lines"""
    if cfg["pages"] == "manuscript":
        out = {}
        for name, words in lines:
            out.setdefault(name, []).append(words)
        return list(out.values())
    out, page, room = [], [], 300
    for _, words in lines:
        while words:
            part, words = words[:room], words[room:]
            page.append(part)
            room -= len(part)
            if not room:
                out.append(page)
                page, room = [], 300
    if page and cfg["partial"]:
        out.append(page)
    return out


def values(cfg):
    out = {}
    texts = {}
    for rate in RATES:
        ls = [l.split() for l in open(f"results/naibbe/sr_{rate}.txt", encoding="utf-8") if l.split()]
        texts[rate] = [(None, l) for l in ls]
    old = voynich(cfg["braces"])
    for L in "AB":
        texts[L] = [(p, ws) for p, g, ws in old if g == L]
    lag1 = []
    for key, lines in texts.items():
        natural = key in "AB" and len(key) == 1
        local = dict(cfg, pages="300") if not natural else cfg
        pages = paginate(lines, local)
        flatpages = [[w for l in p for w in l] for p in pages]
        words = [w for _, l in lines for w in l]
        rl = [l for _, l in lines]
        if not natural and cfg["rholines"] == "8":
            rl = [words[i:i + 8] for i in range(0, len(words), 8)]
        out[f"edge {key}"] = (mi_excess(pages, cfg), 3)
        out[f"rho {key}"] = (rho(rl, cfg), 2)
        out[f"reuse {key}"] = (reuse(flatpages, cfg), 1)
        keys = ["".join(GLYPH.findall(w)) for w in words]
        cap = 20000 if natural else cfg["cap"]
        for k in (1, 2):
            if cfg["lagunit"] == "page":
                out[f"lag{k} {key}"] = (lag(keys[:cap], k), 2)
            else:
                out[f"lag{k} {key}"] = (lag_lines(rl, k), 2)
    l1 = [out.pop(f"lag1 {r}")[0] for r in RATES]
    out["lag1 min"], out["lag1 max"] = (min(l1), 2), (max(l1), 2)
    for k in ("lag2 0.02", "lag2 0.05", "lag2 A", "lag2 B"):
        del out[k]
    return out


STEPS = [
    ("Naibbe pages", "300-word pseudo-pages; the last short page is kept for edge and reuse", "partial", False,
     "last short page dropped"),
    ("Edge pairs", "adjacent words inside a pseudo-page, across line breaks", "pairs", "line", "inside lines only"),
    ("Voynich pages", "traits() cuts 300-word pseudo-pages for the Voynich too (T054 and F064 use manuscript pages)",
     "pages", "manuscript", "manuscript pages"),
    ("Glyph for edge and rho", "units cth ckh cph cfh ch sh", "glyph", "letters", "EVA letters"),
    ("Edit distance unit", "EVA letters", "edit", "units", "glyph units"),
    ("Rho cells", "only pairs seen across a space, expectation >= 20", "cells", "all", "unseen pairs too"),
    ("Rho ties", "ranked by order of first appearance", "ties", "mean", "mean ranks"),
    ("Shuffle seeds", "Random(0) to Random(4)", "seeds", 1000, "Random(1000) to Random(1004)"),
    ("Naibbe lines for rho", "the file's own lines", "rholines", "8", "8-word lines"),
    ("Lag pairs (no committed script prints T069 lags)", "repeat_screen.ratios: pairs inside full 300-word pages",
     "lagunit", "line", "pairs inside lines"),
    ("Lag word cap (same)", "all 33,288 words; the eight-measure routine would take 20,000", "cap", 20000,
     "first 20,000 words"),
    ("Voynich braces", "letters inside {...} deleted (loader before T796)", "braces", True, "braces kept"),
]


def main():
    base = values(BASE)
    with open("results/t1627/unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "code_convention", "alternative", "printed_values_that_change"])
        for step, conv, key, alt, label in STEPS:
            new = values(dict(BASE, **{key: alt}))
            moved = []
            for name, (v, d) in base.items():
                a, b = f"{v:.{d}f}", f"{new[name][0]:.{d}f}"
                a, b = ("0.00" if a == "-0.00" else a), ("0.00" if b == "-0.00" else b)
                if a != b:
                    moved.append(f"{name} {a}->{b}")
            w.writerow([step, conv, label, "; ".join(moved) or "none"])


if __name__ == "__main__":
    main()
