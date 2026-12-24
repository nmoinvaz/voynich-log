"""T1579 recount of T413d (page head against later paragraph heads), Voynich rows. Standard library only."""
import random, sys
sys.path.insert(0, 'scripts')
import t1579_lib as T


def page_sets(pages, reader, lang, conv):
    out = []
    for p in pages:
        if p['name'] == 'fRos' or p['f'].get('L') != lang:
            continue
        paras = T.paragraphs(p, reader, conv.get('brace', 'keep'), conv.get('comma', True), conv.get('lead', False), conv.get('gap', 'split'))
        if not paras or len(paras[0]) < 2:
            continue
        later = [q for q in paras[1:] if len(q) >= 2]
        if not later:
            continue
        out.append((p['name'], paras[0], later, paras))
    return out


def val(lines, kinds, measure):
    """lines: list of word lists -> share of units (pooled over the lines) or mean word length"""
    words = [w for l in lines for w in l]
    return T.share(words, kinds) if measure == 'm1' else T.mlen(words)


def stats(pgs, measure, conv):
    kinds = conv.get('kinds', ('p', 'f'))
    heads, laters, body, pages_vals = [], [], [], []
    for name, first, later, paras in pgs:
        # per-page: head line value, mean of later head line values
        hv = val([first[0]], kinds, measure)
        lv = [val([q[0]], kinds, measure) for q in later]
        if hv is None or any(x is None for x in lv):
            hv = hv  # kept: empty lines are skipped below
        lv = [x for x in lv if x is not None]
        if hv is None or not lv:
            continue
        heads.append(hv); laters += lv
        pages_vals.append((hv, lv, [val([q[0]], kinds, measure) for q in [first] + later]))
        for q in [first] + later:
            body += q[1:]
    return heads, laters, body, pages_vals


def summarize(pgs, measure, conv):
    kinds = conv.get('kinds', ('p', 'f'))
    heads, laters, body, pv = stats(pgs, measure, conv)
    n = len(pv)
    D = sum(h - sum(l) / len(l) for h, l, _ in pv) / n
    # exact null mean: random paragraph among the page's qualifying paragraphs plays the head
    nm = 0.0
    for h, l, allv in pv:
        vals = [h] + l
        k = len(vals)
        s = sum(vals)
        nm += sum(v - (s - v) / (k - 1) for v in vals) / k
    nm /= n
    return dict(n=n, head=sum(heads) / n, later=sum(laters) / len(laters), body=val(body, kinds, measure),
                D=D, nullmean=nm, pv=pv)


def null_p(pv, Dobs, draws, seed):
    rnd = random.Random(seed)
    up = lo = 0
    n = len(pv)
    pre = []
    for h, l, allv in pv:
        vals = [h] + l
        pre.append((vals, sum(vals), len(vals)))
    for _ in range(draws):
        tot = 0.0
        for vals, s, k in pre:
            v = vals[rnd.randrange(k)]
            tot += v - (s - v) / (k - 1)
        d = tot / n
        if d >= Dobs - 1e-12:
            up += 1
        if d <= Dobs + 1e-12:
            lo += 1
    return (up + 1) / (draws + 1), (lo + 1) / (draws + 1), up, lo


if __name__ == '__main__':
    root = sys.argv[1]
    conv = {}
    for fn, tag in [('ZL3b-n', 'ZL'), ('IT2a-n', 'IT2a')]:
        pages = T.load('%s/ivtff/%s.txt' % (root, fn))
        for reader in ('logged', 'written'):
            for lang in 'AB':
                pgs = page_sets(pages, reader, lang, conv)
                for m in ('m1', 'm2'):
                    s = summarize(pgs, m, conv)
                    pu, pl, hu, hl = null_p(s['pv'], s['D'], 20000, 1)
                    print(tag, reader, lang, m, 'pages', s['n'], 'head/later/body %.3f/%.3f/%.3f' % (s['head'], s['later'], s['body']),
                          'D %+.4f (null %+.4f)' % (s['D'], s['nullmean']), 'p %.4f/%.4f' % (pu, pl))
