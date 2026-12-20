"""Fold test, fixed before any result was seen (2026-12-17).

Fold a unit in half and compare the two positions that touch. Four folds:
  F1 word   glyph k from the start vs glyph k from the end of the same word (length >= 4)
  F2 line   word i from the start vs word i from the end of the same line (exact word match)
  F3 line   glyph p from the start vs glyph p from the end of the same line (spaces removed)
  F4 page   line j from the top vs line j from the bottom of the same page (Jaccard of word sets)
Two nulls per fold:
  distance  pairs in the same unit, same distance apart, not placed as mirror images
  position  same positions (k from start, k from end) but taken from two different units
            of the same page (F1: two words of the same length; F4: the next page)
Decision: a fold shows a pattern when the 1st percentile of a page bootstrap
(1000 resamples) of mirror - max(distance null, position null) is above 0.
The positive control (Latin with 15% planted mirrors) must pass and plain Latin must not,
otherwise the fold is reported as uninformative. Units of independence are pages.
"""
import random
import re
import sys
from collections import defaultdict

R = sys.argv[1].rstrip("/") + "/"
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def voynich():
    pages = defaultdict(list)
    for raw in open(R + "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?(P\w?)>\s*(.*)", raw)
        if not m:
            continue
        s = m[3]
        s = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", s)       # first reading of alternatives
        s = s.replace("<->", ".")
        s = re.sub(r"<[^>]*>|\{[^}]*\}", "", s).replace(",", ".")
        words = []
        for w in s.split("."):
            if not w:
                continue
            words.append(TOK.findall(w) if re.fullmatch(r"[a-z]+", w) else None)
        if words:
            pages[m[1]].append(words)
    return list(pages.values())


def latin():
    pages = defaultdict(list)
    for i, raw in enumerate(open(R + "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8")):
        if i == 0:
            continue
        f = raw.rstrip("\n").split("\t")
        t = f[-1].lower().replace("v", "u").replace("j", "i")
        words = [list(w) for w in re.sub(r"[^a-z ]", " ", t).split()]
        if words:
            pages[f[0]].append(words)
    return list(pages.values())


def plant(pages, seed, rate=0.15):
    """Positive control: copy positions onto their mirror image in 15% of units."""
    rng = random.Random(seed)
    out = []
    for page in pages:
        page = [[list(w) for w in line] for line in page]
        for line in page:
            for w in line:                                    # F1
                if len(w) >= 4 and rng.random() < rate:
                    k = rng.randrange(len(w) // 2); w[len(w) - 1 - k] = w[k]
            if len(line) >= 3 and rng.random() < rate:        # F2
                i = rng.randrange(len(line) // 2); line[len(line) - 1 - i] = list(line[i])
            g = [(a, b) for a, w in enumerate(line) for b in range(len(w))]
            if len(g) >= 4 and rng.random() < rate:           # F3
                p = rng.randrange(len(g) // 2); (a, b), (c, d) = g[p], g[len(g) - 1 - p]
                line[c][d] = line[a][b]
        if len(page) >= 3 and rng.random() < rate:            # F4
            j = rng.randrange(len(page) // 2)
            if page[j]:
                page[len(page) - 1 - j].append(list(rng.choice(page[j])))
        out.append(page)
    return out


def tally(units, sim, same_len=False, others=None):
    """Return (mirror, distance-null, position-null) sums and counts for one page."""
    acc = [[0.0, 0] for _ in range(3)]
    others = units if others is None else others
    for u in units:
        n = len(u)
        for k in range(n // 2):
            j = n - 1 - k; d = j - k
            if d < 1:
                continue
            s = sim(u[k], u[j])
            if s is not None:
                acc[0][0] += s; acc[0][1] += 1
            for a in range(n - d):                            # same unit, same distance, not mirror
                if a != k and a + d != j:
                    s = sim(u[a], u[a + d])
                    if s is not None:
                        acc[1][0] += s; acc[1][1] += 1
            for v in others:                                  # same positions, another unit
                if v is not u and len(v) > k and (not same_len or len(v) == n):
                    s = sim(u[k], v[len(v) - 1 - k])
                    if s is not None:
                        acc[2][0] += s; acc[2][1] += 1
    return acc


def eq(a, b):
    return None if a is None or b is None else float(a == b)


def jaccard(a, b):
    a = {tuple(w) for w in a if w}; b = {tuple(w) for w in b if w}
    return len(a & b) / len(a | b) if a | b else None


def folds(page, following):
    words = [w for line in page for w in line if w]
    yield "F1 word", tally(words, eq, same_len=True)
    yield "F2 line, words", tally(page, eq)
    lines = [[g for w in line if w for g in w] for line in page]
    yield "F3 line, glyphs", tally(lines, eq)
    yield "F4 page, lines", tally([page], jaccard, others=[following])


def per_page(pages):
    out = defaultdict(list)
    for i, page in enumerate(pages):
        for name, acc in folds(page, pages[(i + 1) % len(pages)]):
            out[name].append(acc)
    return out


def score(accs):
    tot = [[sum(a[i][0] for a in accs), sum(a[i][1] for a in accs)] for i in range(3)]
    m, d, p = (s / c if c else float("nan") for s, c in tot)
    return m, d, p, m - max(x for x in (d, p) if x == x)


def judge(accs, seed=7, reps=1000):
    rng = random.Random(seed)
    m, d, p, diff = score(accs)
    boot = sorted(score([accs[rng.randrange(len(accs))] for _ in accs])[3] for _ in range(reps))
    return m, d, p, diff, boot[reps // 100], sum(a[0][1] for a in accs)


if __name__ == "__main__":
    texts = {"Voynich (ZL, paragraph text)": voynich(), "Latin (Macer, plain)": latin()}
    texts["Latin + 15% planted mirrors"] = plant(texts["Latin (Macer, plain)"], 1)
    print("| Fold | Text | Mirror pairs | Mirror | Distance null | Position null | Mirror - max null | 1st pct | Pattern |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---|")
    tallies = {text: per_page(pages) for text, pages in texts.items()}
    for name in ("F1 word", "F2 line, words", "F3 line, glyphs", "F4 page, lines"):
        for text in texts:
            m, d, p, diff, lo, n = judge(tallies[text][name])
            print(f"| {name} | {text} | {n} | {m:.4f} | {d:.4f} | {p:.4f} | {diff:+.4f} | {lo:+.4f} | {'yes' if lo > 0 else 'no'} |", flush=True)
