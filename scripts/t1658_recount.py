#!/usr/bin/env python3
"""Stdlib recount of T1652: the sh-then-q link with the place on the line held in fifths."""
import argparse, bisect, ctypes, json, math, os, random, re
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import accumulate
from statistics import NormalDist

PERMS, COPIES, P_PLANT = 10000, 20, 0.08
# Blind pass: twin=one forecast=blind space=split
OPTIONS = {
    'locus': '@+',          # position markers kept for P loci
    'lt_tilde': 'break',    # <~>: break | join
    'twin': 'initial',      # initial | one | all: which ch is written sh
    'forecast': 'excess',   # excess: planted gap over the copy's null mean | blind: the whole added gap
    'space': 'drop',        # white space inside the text: drop | split
    'pages': 'all',         # all | rv: f<n>r and f<n>v pages only
    'bingap': 'strat',      # by-bin table: strat | unstrat
    'midmin': 30,
    'minwords': 4,
}


def low_priority():
    if os.name == 'nt':
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def clean(text, o, table=None):
    text = text.replace('<->', '.')
    text = text.replace('<~>', '.' if o['lt_tilde'] == 'break' else '')
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^:\]]*)(:[^\]]*)*\]', r'\1', text)
    text = re.sub(r'[{}]', '', text)
    if o['space'] == 'drop':
        text = re.sub(r'\s+', '', text)
    words = [w for w in re.split(r'[.,\s]+', text) if w]
    words = [(w, ''.join(table.get(u, '?') for u in re.findall(r'@\d{3};|.', w))) if table else (w, w)
             for w in words]
    return [eva.replace("'", '') for w, eva in words if '?' not in w + eva and '!' not in w]


def load(path, o, table=None):
    """Kept lines as (file line number, page, language, words)."""
    lines, lang = [], {}
    locus = re.compile(r'^<(f[^.,>]+)\.[^,>]+,([^A-Za-z0-9])([A-Za-z])[^>]*>\s*(.*)$')
    with open(path, encoding='utf-8', errors='replace') as fh:
        for no, raw in enumerate(fh, 1):
            raw = raw.rstrip('\r\n')
            head = re.match(r'^<(f[^.,>]+)>(.*)$', raw)
            if head:
                m = re.search(r'\$L=(\w)', head.group(2))
                lang[head.group(1)] = m.group(1) if m else '-'
                continue
            m = locus.match(raw)
            if not m or m.group(2) not in o['locus'] or m.group(3) != 'P':
                continue
            if o['pages'] == 'rv' and not re.fullmatch(r'f\d+[rv]\d?', m.group(1)):
                continue
            words = clean(m.group(4), o, table)
            if len(words) >= o['minwords']:
                lines.append((no, m.group(1), lang.get(m.group(1), '-'), words))
    return lines


def variants(word, o):
    if 'ch' not in word:
        return []
    if o['twin'] == 'initial':
        return ['sh' + word[2:]] if word.startswith('ch') else []
    if o['twin'] == 'all':
        return [word.replace('ch', 'sh')]
    return [word[:m.start()] + 'sh' + word[m.end():] for m in re.finditer('ch', word)]


def twins(lines, o):
    mid = Counter(w for _, _, _, words in lines for w in words[1:-1])
    out = []
    for ch in sorted(mid):
        if mid[ch] >= o['midmin']:
            for sh in variants(ch, o):
                if mid[sh] >= o['midmin']:
                    out.append((ch, sh, mid[ch], mid[sh]))
    return out


def tokens(lines, pairs):
    """Every twin token that has a next word on its line."""
    of = {}
    for t, (ch, sh, _, _) in enumerate(pairs):
        assert ch not in of and sh not in of, 'a type sits in two pairs'
        of[ch], of[sh] = (t, 0), (t, 1)
    out = []
    for no, page, lang, words in lines:
        n = len(words)
        for i in range(n - 1):
            if words[i] in of:
                t, sh = of[words[i]]
                out.append({'line': no, 'page': page, 'lang': lang, 'i': i, 't': t, 'sh': sh,
                            'bin': min(4, 5 * i // (n - 1)), 'nbin': min(4, 5 * (i + 1) // (n - 1)),
                            'q': int(words[i + 1].startswith('q'))})
    return out


def tabulate(toks, labels, qs):
    """cells[stratum][twin] = [tokens, sh tokens, q-next, q-next after sh], counted strata only."""
    cells = defaultdict(lambda: defaultdict(lambda: [0, 0, 0, 0]))
    for tk, sh, q in zip(toks, labels, qs):
        c = cells[(tk['bin'], tk['nbin'])][tk['t']]
        c[0] += 1
        c[1] += sh
        c[2] += q
        c[3] += sh and q
    return {s: d for s, d in sorted(cells.items())
            if 0 < sum(c[1] for c in d.values()) < sum(c[0] for c in d.values())}


def observed(cells):
    strata = {s: [sum(c[i] for c in d.values()) for i in range(4)] for s, d in cells.items()}
    N = sum(v[0] for v in strata.values())
    M = sum(v[1] for v in strata.values())
    Q = sum(v[2] for v in strata.values())
    A = sum(v[3] for v in strata.values())
    strat = sum(n * (Fraction(a, m) - Fraction(q - a, n - m)) for n, m, q, a in strata.values()) / N
    unstrat = Fraction(A, M) - Fraction(Q - A, N - M)
    return strata, {'N': N, 'sh': M, 'ch': N - M, 'q_sh': A, 'q_ch': Q - A,
                    'strata': len(strata), 'strat': strat, 'unstrat': unstrat}


def exact_null(cells, strata, N):
    """Mean and variance of the stratified gap, and of the unstratified one, under the label shuffle."""
    M = sum(v[1] for v in strata.values())
    Q = sum(v[2] for v in strata.values())
    mean = var = ea_all = var_a = 0.0
    for s, d in cells.items():
        n_s, m_s, q_s, _ = strata[s]
        ea = sum(Fraction(m * q, n) for n, m, q, _ in d.values())
        va = sum(Fraction(m * q * (n - q) * (n - m), n * n * (n - 1)) if n > 1 else 0
                 for n, m, q, _ in d.values())
        w = Fraction(n_s * n_s, m_s * (n_s - m_s) * N)
        mean += float(w * ea - Fraction(n_s * q_s, (n_s - m_s) * N))
        var += float(w * w * va)
        ea_all += float(ea)
        var_a += float(va)
    u = Fraction(1, M) + Fraction(1, N - M)
    return mean, math.sqrt(var), ea_all * float(u) - Q / (N - M), math.sqrt(var_a) * float(u)


def permute(cells, strata, seed, perms=PERMS):
    """Count shuffled stratified gaps at or above the observed one, in exact integers."""
    rng = random.Random(seed)
    N = sum(v[0] for v in strata.values())
    L = math.lcm(*(m * (n - m) for n, m, _, _ in strata.values()))
    obs = base = 0
    offset = 0
    draws = []  # (weight, low, cumulative ways, total)
    for s, d in cells.items():
        n_s, m_s, q_s, a_s = strata[s]
        w = n_s * n_s * (L // (m_s * (n_s - m_s)))
        obs += w * a_s
        offset += n_s * q_s * m_s * (L // (m_s * (n_s - m_s)))
        for t in sorted(d):
            n, m, q, _ = d[t]
            lo, hi = max(0, m - (n - q)), min(m, q)
            if lo == hi:
                base += w * lo
                continue
            cum = list(accumulate(math.comb(q, x) * math.comb(n - q, m - x) for x in range(lo, hi + 1)))
            draws.append((w, lo, cum, cum[-1]))
    ge = total = 0
    rand = rng.randrange
    for _ in range(perms):
        g = base
        for w, lo, cum, tot in draws:
            g += w * (lo + bisect.bisect_right(cum, rand(tot)))
        total += g
        ge += g >= obs
    mean = float(Fraction(total - perms * offset, perms * L * N))
    return ge, mean


def pts(x):
    return float(x) * 100


def score(toks, seed='', perms=PERMS):
    cells = tabulate(toks, [t['sh'] for t in toks], [t['q'] for t in toks])
    strata, o = observed(cells)
    mean, sd, umean, _ = exact_null(cells, strata, o['N'])
    out = {k: o[k] for k in ('N', 'sh', 'ch', 'q_sh', 'q_ch', 'strata')}
    out.update(strat=pts(o['strat']), unstrat=pts(o['unstrat']),
               share=float(o['strat'] / o['unstrat']) if o['unstrat'] > 0 else None,
               null_mean_exact=pts(mean), null_sd_exact=pts(sd), unstrat_null_mean_exact=pts(umean))
    out['positive'] = sum(Fraction(a, m) > Fraction(q - a, n - m) for n, m, q, a in strata.values())
    if seed:
        ge, m = permute(cells, strata, seed, perms)
        out.update(hits=ge, perms=perms, p=(1 + ge) / (perms + 1), null_mean_drawn=pts(m))
    return out


def forecast(toks, how):
    cells = tabulate(toks, [t['sh'] for t in toks], [t['q'] for t in toks])
    strata, o = observed(cells)
    _, sd, _, _ = exact_null(cells, strata, o['N'])
    N = o['N']
    added = sum(P_PLANT * (n - q) for n, _, q, _ in strata.values()) / N
    need = NormalDist().inv_cdf(.99) * sd
    var = sum(n * n * P_PLANT * (1 - q / n) * (1 - P_PLANT * (1 - q / n)) / m
              for n, m, q, _ in strata.values()) / N ** 2
    if how == 'excess':
        # A planted q raises its stratum's gap by 1/sh, of which (n - a)/n of its twin cell is above the
        # copy's own null mean.
        mean = var_copy = var_null = 0.0
        for s, d in cells.items():
            n_s, m_s, _, _ = strata[s]
            coef = n_s / N * (1 / m_s + 1 / (n_s - m_s))
            for n, a, k, _ in d.values():
                if n < 2:
                    continue
                ch = (n - a) / n
                fresh = a - a * k / n
                k2 = k + P_PLANT * fresh
                var_h = a * (n - a) * k * (n - k) / (n * n * (n - 1))
                mean += coef * P_PLANT * fresh * ch
                var_copy += coef ** 2 * ((1 - P_PLANT * ch) ** 2 * var_h + ch ** 2 * P_PLANT * (1 - P_PLANT) * fresh)
                var_null += coef ** 2 * a * (n - a) * k2 * (n - k2) / (n * n * (n - 1))
        need = NormalDist().inv_cdf(.99) * math.sqrt(var_null)
        return {'added_gap': mean * 100, 'needed_gap': need * 100,
                'share': NormalDist().cdf((mean - need) / math.sqrt(var_copy))}
    return {'added_gap': added * 100, 'needed_gap': need * 100,
            'share': NormalDist().cdf((added - need) / math.sqrt(sd * sd + var))}


def planted(toks):
    by_cell = defaultdict(list)
    for j, t in enumerate(toks):
        by_cell[(t['t'], t['bin'], t['nbin'])].append(j)
    copies = []
    for k in range(COPIES):
        rng = random.Random(f'1652:planted:{k}')
        labels = [t['sh'] for t in toks]
        for key in sorted(by_cell):
            lab = [toks[j]['sh'] for j in by_cell[key]]
            rng.shuffle(lab)
            for j, v in zip(by_cell[key], lab):
                labels[j] = v
        qs = [t['q'] for t in toks]
        for j, sh in enumerate(labels):
            if sh and rng.random() < P_PLANT:
                qs[j] = 1
        cells = tabulate(toks, labels, qs)
        strata, o = observed(cells)
        ge, _ = permute(cells, strata, f'1652:null:{k}')
        copies.append({'k': k, 'strat': pts(o['strat']), 'hits': ge, 'p': (1 + ge) / (PERMS + 1)})
    return copies


def run(path, o, full=True, table=None):
    lines = load(path, o, table)
    pairs = twins(lines, o)
    toks = tokens(lines, pairs)
    res = {'lines': len(lines), 'pairs': len(pairs), 'twin_list': [list(p) for p in pairs],
           'tokens_with_next': len(toks),
           'all': score(toks, '1652' if full else '', PERMS),
           'forecast': forecast(toks, o['forecast']),
           # place ignored: one cell, so labels move within twin only
           'flat': score([dict(t, bin=0, nbin=0) for t in toks], '1652' if full else '')}
    res['lang'] = {L: score([t for t in toks if t['lang'] == L], '1652' if full else '')
                   for L in sorted({t['lang'] for t in toks})}
    res['by_bin'] = {key: [score([t for t in toks if t[key] == b])[o['bingap']]
                           if len({t['sh'] for t in toks if t[key] == b}) == 2 else None
                           for b in range(5)] for key in ('bin', 'nbin')}
    if full:
        res['planted'] = planted(toks)
        res['planted_pass'] = sum(c['p'] < .01 for c in res['planted'])
        res['planted_mean_gap'] = sum(c['strat'] for c in res['planted']) / COPIES
    return res, lines, toks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dl')
    ap.add_argument('out')
    ap.add_argument('--set', action='append', default=[])
    a = ap.parse_args()
    low_priority()
    o = dict(OPTIONS)
    for kv in a.set:
        k, v = kv.split('=', 1)
        o[k] = type(o[k])(v)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, 'results', 't442', 't442b_tables.json'), encoding='utf-8') as fh:
        gc = json.load(fh)['GC']
    res, _, _ = run(os.path.join(a.dl, 'ivtff', 'IT2a-n.txt'), o)
    res['options'] = o
    res['gc2a'], _, _ = run(os.path.join(a.dl, 'ivtff', 'GC2a-n.txt'), o, table=gc)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'recount.json'), 'w', newline='\n') as fh:
        json.dump(res, fh, indent=1, sort_keys=True)
        fh.write('\n')
    for name, r in (('IT2a', res), ('GC2a', res['gc2a'])):
        print(name, r['lines'], r['pairs'], r['all'], r['forecast'], r['planted_pass'], r['planted_mean_gap'])
        print(' flat', r['flat'])
        for L, v in r['lang'].items():
            print(' lang', L, v)


if __name__ == '__main__':
    main()
