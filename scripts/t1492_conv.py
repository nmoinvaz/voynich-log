"""T1492 recount of T279 under the reviewed code's conventions (own code, standard library).
Usage: t1492_conv.py DL TIMM OUTDIR [reps=N]"""
import sys, os, re, json, random, statistics, html, unicodedata
from collections import Counter
from itertools import accumulate
from operator import itemgetter

TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
GROUPS = (("glyph", ("glyph ",)), ("start", ("starts with ", "start ")), ("end", ("ends with ", "ending ")), ("word", ("word ",)))

def voy_pages(path):
    lang, pages, last = {}, {'A': [], 'B': []}, None
    for raw in open(path, encoding='utf-8'):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        w = [tuple(TOK.findall(x)) for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if not w or lang.get(m[1]) not in pages:
            continue
        L = lang[m[1]]
        if last != (L, m[1]):
            pages[L].append([]); last = (L, m[1])
        pages[L][-1].extend(w)
    return pages

def pliny(path, books=range(20, 28)):
    s = open(path, encoding='utf-8').read(); out = []
    parts = re.split(r'<div type="textpart" subtype="book" n="(\d+)">', s)
    for n, body in zip(parts[1::2], parts[2::2]):
        if int(n) in books:
            t = re.sub(r"<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>", " ", body, flags=re.S)
            t = re.sub(r"<[^>]+>", " ", t)
            out += re.findall(r"[a-z]+", html.unescape(t).lower().replace("j", "i").replace("v", "u"))
    return out

def bible(path, cap=60000):
    raw = open(path, encoding='utf-8').read(); words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        cur = []
        for ch in unicodedata.normalize('NFC', html.unescape(seg).lower()):
            if unicodedata.category(ch)[0] in "LM":
                cur.append(ch)
            elif cur:
                words.append(''.join(cur)); cur = []
        if cur:
            words.append(''.join(cur))
        if len(words) >= cap:
            break
    return words

def timm(path):
    return [tuple(TOK.findall(''.join(TOK.findall(w)))) for l in open(path) if not l.startswith('#') for w in l.split()]

def cut(stream, sizes):
    out, i = [], 0
    for n in sizes:
        out.append(stream[i:i + n]); i += n
    return out

def sj(x): return ''.join(x)

def feature_vectors(words):
    """words: list of sequences. Returns ordered (name, per-word value list)."""
    mc = lambda c, k: [x for x, _ in sorted(c.items(), key=lambda kv: -kv[1])[:k]]
    g = Counter(x for w in words for x in w); f1 = Counter(w[0] for w in words); fl = Counter(w[-1] for w in words)
    st = Counter(tuple(w[:2]) for w in words if len(w) >= 2); en = Counter(tuple(w[-2:]) for w in words if len(w) >= 2)
    tw = Counter(tuple(w) for w in words)
    F = []
    for x in mc(g, 14): F.append(('glyph %s' % sj(x), [sum(c == x for c in w) / len(w) for w in words]))
    for x in mc(f1, 8): F.append(('starts with %s' % sj(x), [float(w[0] == x) for w in words]))
    for x in mc(fl, 6): F.append(('ends with %s' % sj(x), [float(w[-1] == x) for w in words]))
    for x in mc(st, 8): F.append(('start %s-' % sj(x), [float(tuple(w[:2]) == x) for w in words]))
    for x in mc(en, 8): F.append(('ending -%s' % sj(x), [float(tuple(w[-2:]) == x) for w in words]))
    for x in mc(tw, 10): F.append(('word %s' % sj(x), [float(tuple(w) == x) for w in words]))
    F.append(('word length', [float(len(w)) for w in words]))
    return F

def disp_fast(v, bounds, mean):
    acc = [0.0] + list(accumulate(v))
    return sum((b - a) * ((acc[b] - acc[a]) / (b - a) - mean) ** 2 for a, b in bounds)

def run_text(pages, seeds, nperm=20):
    pages = [list(p) for p in pages if len(p) >= 30]
    words = [w for p in pages for w in p]; N = len(words)
    bounds, i = [], 0
    for p in pages:
        bounds.append((i, i + len(p))); i += len(p)
    F = feature_vectors(words)
    means = [sum(v) / N for _, v in F]
    obs = [disp_fast(v, bounds, m) for (_, v), m in zip(F, means)]
    reps = []
    for sd in seeds:
        rnd = random.Random(sd); acc = [0.0] * len(F)
        for _ in range(nperm):
            idx = list(range(N)); rnd.shuffle(idx); g = itemgetter(*idx)
            for j, (_, v) in enumerate(F):
                acc[j] += disp_fast(g(v), bounds, means[j])
        reps.append({n: o / (a / nperm) for (n, _), o, a in zip(F, obs, acc)})
    return len(pages), N, reps

def summarize(o):
    v = sorted(o.values()); q = statistics.quantiles(v, n=4); rank = sorted(o, key=o.get, reverse=True)
    gm = {}
    for g, pre in GROUPS:
        xs = [o[k] for k in o if any(k.startswith(p) for p in pre)]; gm[g] = statistics.median(xs) if xs else None
    return dict(n=len(v), median=statistics.median(o.values()), q1=q[0], q3=q[2], gt2=100 * sum(x > 2 for x in v) / len(v),
                gt4=100 * sum(x > 4 for x in v) / len(v), top=[(k, o[k]) for k in rank[:5]], **{'g_' + k: x for k, x in gm.items()})

def main(dl, tm_path, out, reps=20):
    vp = voy_pages(os.path.join(dl, 'ivtff/ZL3b-n.txt'))
    VA = [p for p in vp['A'] if len(p) >= 30]; VB = [p for p in vp['B'] if len(p) >= 30]
    sA = [len(p) for p in VA]; sB = [len(p) for p in VB]
    tm = timm(tm_path); pl = pliny(os.path.join(dl, 'pliny/phi0978.phi001.perseus-lat2.xml')); lb = bible(os.path.join(dl, 'bible/Latin.xml'))
    texts = [('Voynich A', VA), ('Voynich B', VB), ('Timm, A page sizes', cut(tm, sA)), ('Timm, B page sizes', cut(tm, sB)),
             ('Pliny 20-27, B page sizes', cut(pl, sB)), ('Latin Bible, B page sizes', cut(lb, sB))]
    seeds = [1] + list(range(2, 2 + reps - 1))
    res = {'meta': dict(timm_words=len(tm), pliny_words=len(pl), bible_words=len(lb), seeds=seeds)}
    for name, pages in texts:
        npg, N, rr = run_text(pages, seeds)
        res[name] = dict(pages=npg, words=N, nonempty=sum(1 for p in pages if p), stats=[summarize(o) for o in rr],
                         feats_seed1=rr[0], rank_counts=None)
        top5 = Counter(k for o in rr for k in sorted(o, key=o.get, reverse=True)[:5]); res[name]['rank_counts'] = dict(sorted(top5.items()))
        print(name, npg, N, flush=True)
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(os.path.join(out, 'conv.json'), 'w'), indent=1, sort_keys=True)
    return res

if __name__ == '__main__':
    opts = dict(a.split('=') for a in sys.argv[4:])
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(opts.get('reps', 20)))
