"""T891 exploratory: J definitions on the real order only (post hoc, after the primary S missed)."""
import sys, json
V = sys.argv[1] if len(sys.argv) > 1 else ''
sys.argv = ['x', None, None, '0', V]
sys.path.insert(0, '/home/sprite/w494/scripts')
import t891_recount as R
from collections import Counter

TARGET = {'ZL': .05680786663474567, 'IT': .04796914801641428}
TA = {'ZL': (.047719718425853645, .05835268497319106), 'IT': (.04543911051570254, .04836706373700092)}


def S_of(S, touch, Jfun, langs='AB'):
    Tt = Dd = 0; out = {}
    for lang in langs:
        tp = [(a, b) for a, b in touch if S[a]['lang'] == lang]
        J = Jfun(S, tp, lang)
        pc = Counter()
        for a, b in tp:
            u, v = S[a]['word'], S[b]['word']
            if u != v: pc[(u, v)] += 1
        T = D = 0
        for (u, v) in {(min(a, b), max(a, b)) for a, b in pc}:
            k = pc.get((u, v), 0); n = k + pc.get((v, u), 0)
            if n < 2: continue
            gu, gv = R.GL.findall(u), R.GL.findall(v)
            x = J(gu[-1], gv[0]); y = J(gv[-1], gu[0])
            p = x / (x + y)
            T += (k - n * p) ** 2 - n * p * (1 - p); D += n * (n - 1) / 4
        out[lang] = T / D; Tt += T; Dd += D
    return Tt / Dd, out


def J_pairs(S, tp, lang):  # primary
    O = Counter((R.GL.findall(S[a]['word'])[-1], R.GL.findall(S[b]['word'])[0]) for a, b in tp)
    Rr = Counter(); C = Counter()
    for (x, y), c in O.items(): Rr[x] += c; C[y] += c
    N = len(tp)
    return lambda x, y: (O[(x, y)] + .5) / (Rr[x] * C[y] / N + .5)


def J_slots(S, tp, lang):  # marginals over all readable slots of the language
    O = Counter((R.GL.findall(S[a]['word'])[-1], R.GL.findall(S[b]['word'])[0]) for a, b in tp)
    Rr = Counter(); C = Counter(); N = 0
    for s in S:
        if s['lang'] == lang and not s['unread']:
            Rr[s['last']] += 1; C[s['first']] += 1; N += 1
    M = len(tp)
    return lambda x, y: (O[(x, y)] + .5) / (M * Rr[x] * C[y] / N / N + .5)


def J_plain(S, tp, lang):  # no smoothing .5 on expected
    O = Counter((R.GL.findall(S[a]['word'])[-1], R.GL.findall(S[b]['word'])[0]) for a, b in tp)
    Rr = Counter(); C = Counter()
    for (x, y), c in O.items(): Rr[x] += c; C[y] += c
    N = len(tp)
    return lambda x, y: (O[(x, y)] + .5) / (Rr[x] * C[y] / N + .5) if True else 0


def J_diffpairs(S, tp, lang):  # touching pairs restricted to different words
    tp2 = [(a, b) for a, b in tp if S[a]['word'] != S[b]['word']]
    return J_pairs(S, tp2, lang)


def J_all_lang(S, tp, lang):  # one J over both languages
    return J_pairs(S, [(a, b) for a, b in TP_ALL], lang)


for name, fn in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
    pages = R.load(f'/home/sprite/w494/dl/ivtff/{fn}')
    S, touch, plac, _ = R.build(pages)
    TP_ALL = touch
    print(name, 'target', TARGET[name], TA[name])
    print('   npairs/adj', len(touch))
    for jn, jf in (('pairs', J_pairs), ('slots', J_slots), ('diffwords', J_diffpairs), ('bothlangs', J_all_lang)):
        print('  ', jn, S_of(S, touch, jf))
