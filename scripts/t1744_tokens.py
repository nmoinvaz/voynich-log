"""T1744: IT2a twin tokens with consensus flags."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1744_load as L  # noqa: E402
import t1744_align as A  # noqa: E402
from t1744_stat import fifth_of  # noqa: E402


def twin_maps(pairs_path):
    e, i = L.parse_pairs(pairs_path)
    tw = {}
    for cls, lst in (('e', e), ('i', i)):
        for a, b in lst:
            tw[a] = (cls, a, 1)
            tw[b] = (cls, a, 0)
    return tw


def witness_words(path, gc, hi, bang):
    lines, _ = L.read_ivtff(path)
    d = {}
    for p, n, l, t, x in lines:
        if t.startswith('P') and (p, n) not in d:
            d[(p, n)] = L.words_of(x, 'keep', gc, hi, bang)
    return d


def build(dl, pairs_path, gc_path, fifth='A', brace='keep'):
    gc = L.load_gc_table(gc_path)
    tw = twin_maps(pairs_path)
    it, lang = L.read_ivtff(os.path.join(dl, 'ivtff', 'IT2a-n.txt'))
    Z = witness_words(os.path.join(dl, 'ivtff', 'ZL3b-n.txt'), None, '#', False)
    G = witness_words(os.path.join(dl, 'ivtff', 'GC2a-n.txt'), gc, '?', True)
    tokens = []
    stats = {'lines': 0, 'absent_Z': 0, 'absent_G': 0, 'diff_Z': 0, 'diff_G': 0,
             'agree_Z': 0, 'agree_G': 0}
    for p, n, l, t, x in it:
        if not (t.startswith('P') and l in '@+'):
            continue
        w = L.words_of(x, brace)
        rd = [k for k, v in enumerate(w) if '?' not in v]
        if len(rd) < 4:
            continue
        stats['lines'] += 1
        zw, gw = Z.get((p, n)), G.get((p, n))
        if zw is None:
            stats['absent_Z'] += 1
        elif len(zw) != len(w):
            stats['diff_Z'] += 1
        if gw is None:
            stats['absent_G'] += 1
        elif len(gw) != len(w):
            stats['diff_G'] += 1
        az = A.align(w, zw) if zw is not None else None
        ag = A.align(w, gw) if gw is not None else None
        same = zw is not None and gw is not None and len(zw) == len(w) == len(gw)
        for pos in range(1, len(rd) - 1):
            idx = rd[pos]
            if w[idx] not in tw:
                continue
            cls, twin, lg = tw[w[idx]]
            okz = az is not None and az[idx] is not None and A.matches(w[idx], zw[az[idx]])
            okg = ag is not None and ag[idx] is not None and A.matches(w[idx], gw[ag[idx]])
            stats['agree_Z'] += okz
            stats['agree_G'] += okg
            tokens.append({'page': p, 'lang': lang.get(p, '?'), 'cls': cls, 'twin': twin,
                           'long': lg, 'fifth': fifth_of(pos, len(rd), fifth, len(w), idx),
                           'cons': okz and okg, 'same': same, 'line': (p, n)})
    return tokens, stats
