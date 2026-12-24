"""T1742: part 2 of T153 (Dioscorides control gate and Voynich herbal title rows), exploratory.
usage: t1742_part2.py IVTFF_DIR DL_DIR LOADER OUT_TXT"""
import math
import os
import re
import sys
import unicodedata
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1742_reviewed as R


def fisher_greater(a, b, c, d):
    """P(X >= a) for the 2x2 table [[a, b], [c, d]] with fixed margins."""
    r1, c1, n = a + b, a + c, a + b + c + d
    tot = math.comb(n, c1)
    return sum(math.comb(r1, x) * math.comb(n - r1, c1 - x) for x in range(a, min(r1, c1) + 1)) / tot


def dioscorides(dl):
    raw = open(os.path.join(dl, 'dioscorides/dioscorides.xml'), encoding='utf-8').read()
    chs = re.split(r'<div type="textpart" subtype="chapter" n="[^"]*">', raw)[2:]
    out = []
    for ch in chs:
        t = re.sub(r"<[^>]*>", " ", ch)
        t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if not unicodedata.combining(c))
        ws = re.findall(r"[α-ως]+", t)
        if len(ws) > 5:
            out.append(ws)
    return out


def row(name, toks):
    cut = sorted(t[3] for t in toks)[int(.95 * len(toks))]
    cnt = Counter(t[0] for t in toks)
    rows = []
    for title in (True, False):
        sel = [t for t in toks if t[1] == title]
        rows.append((sum(t[3] >= cut for t in sel), len(sel), sum(cnt[t[0]] == 1 for t in sel)))
    (ot, nt, ht), (oo, no, ho) = rows
    p = fisher_greater(ot, nt - ot, oo, no - oo)
    return ('| %s | %s | %.1f%% | %.1f%% | %.1f%% | %.1f%% | %.2g |' %
            (name, format(nt, ','), 100 * ot / nt, 100 * oo / no, 100 * ht / nt, 100 * ho / no, p)), p


def main():
    ivtff, dl, lig, out = sys.argv[1:5]
    chs = dioscorides(dl)
    words = [w for c in chs for w in c]
    big, un = Counter(), Counter()
    for w in words:
        g = ("^",) + tuple(w) + ("$",)
        big.update(zip(g, g[1:]))
    for (a, b), n in big.items():
        un[a] += n
    V = len({x for w in words for x in w}) + 2

    def s(w):
        g = ("^",) + tuple(w) + ("$",)
        return sum(-math.log2((big[(a, b)] + .5) / (un[a] + .5 * V)) for a, b in zip(g, g[1:])) / (len(g) - 1)
    dt = [(w, i == 0, set(), s(w)) for c in chs for i, w in enumerate(c)]
    lines = ['| Text | Title words | Odd at title | Odd elsewhere | Hapax at title | Hapax elsewhere | p (odd enriched) |',
             '|---|---:|---:|---:|---:|---:|---:|']
    r, pc = row('Dioscorides (control)', dt)
    lines.append(r)
    toks = R.compute(ivtff, lig, 'bound')
    clean = [t for t in toks if not t[4]]
    for L in ('A', 'B', None):
        sel = [t for t in clean if t[7].get('I') == 'H' and (L is None or t[2] == L)]
        r, _ = row('Voynich Herbal%s, clean words' % ('' if L is None else ' ' + L),
                   [(t[0], t[5] == 0 and t[6] == 0, t[4], t[3]) for t in sel])
        lines.append(r)
    lines.append('\nControl %s.' % ('passes' if pc < .01 else 'FAILS: abstain on part 2'))
    open(out, 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


main()
