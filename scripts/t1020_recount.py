"""T1020: independent recount of T921's burst statistic. Standard library only.
usage: python3 -I -B t1020_recount.py DL_DIR OUT_DIR [conv_name ...]
"""
import csv, os, random, re, sys

PRIMARY = dict(loci='P', order='file', alt=0, apos='drop', at='keep', comma='sep', gap='sep',
               qmark='keep', rankbase='retained', ties='first', ddof=0, filt='none')
VARIANTS = {
    'P': {},
    'loci_all': dict(loci='all'),
    'order_sort': dict(order='sort'),
    'alt_b': dict(alt=1),
    'apos_keep': dict(apos='keep'),
    'at_drop': dict(at='drop'),
    'comma_join': dict(comma='join'),
    'gap_join': dict(gap='join'),
    'qmark_drop': dict(qmark='drop'),
    'rank_all': dict(rankbase='all'),
    'ties_alpha': dict(ties='alpha'),
    'ddof1': dict(ddof=1),
}
# the reviewed code's convention is added in CONVENTIONS after the recount (see README)
CONVENTIONS = {
    # T921's convention as read from scripts/t865_alternation.py parse() after the primary recount:
    # P loci, page keys in string order, first alternative, apostrophe kept then the whole word dropped
    # unless it is [a-z]+, <-> and <~> and comma are separators, sample variance with a matching null.
    'T865': dict(order='lex', filt='az', apos='keep', ddof=1),
    'T865_fileorder': dict(order='file', filt='az', apos='keep', ddof=1),
}

CELLS = [('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')]
WIN = 100
COMMON = (0, 20)
RARE = (100, 300)

TAG = re.compile(r'^<(f[0-9]+[rv][0-9]*)\.([0-9]+[a-z]?)[^>]*,(.)(.)[^>]*>\s*(.*)$')
PAGE = re.compile(r'^<(f[0-9]+[rv][0-9]*)>\s*<!(.*)>\s*$')
OTHER = re.compile(r'<(?!->|~>)[^>]*>')
ALT = re.compile(r'\[([^\]:]*):([^\]]*)\]')


def tokenize(text, c):
    t = OTHER.sub('', text)
    t = ALT.sub(lambda m: m.group(1 + c['alt']), t)
    t = t.replace('{', '').replace('}', '')
    if c['apos'] == 'drop':
        t = t.replace("'", '')
    if c['at'] == 'drop':
        t = re.sub(r'@[0-9]+;', '', t)
    t = t.replace(',', '.' if c['comma'] == 'sep' else '')
    t = t.replace('<->', '.' if c['gap'] == 'sep' else '').replace('<~>', '.' if c['gap'] == 'sep' else '')
    out = []
    for w in re.split(r'[.\s]+', t):
        if not w:
            continue
        if c['qmark'] == 'drop' and '?' in w:
            continue
        if c['filt'] == 'az' and not re.fullmatch(r'[a-z]+', w):
            continue
        out.append(w)
    return out


def read_cell(path, c):
    pages = []  # (name, lang, [(lineno, words)])
    cur = None
    with open(path, encoding='latin-1') as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip('\n')
            if line.startswith('#'):
                continue
            m = PAGE.match(line)
            if m:
                lm = re.search(r'\$L=(\S)', m.group(2))
                cur = [m.group(1), lm.group(1) if lm else None, []]
                pages.append(cur)
                continue
            m = TAG.match(line)
            if m and cur is not None:
                if c['loci'] == 'P' and m.group(4) != 'P':
                    continue
                cur[2].append((ln, tokenize(m.group(5), c)))
    if c['order'] == 'lex':
        pages = sorted(pages, key=lambda p: p[0])
    elif c['order'] == 'sort':
        def key(p):
            mm = re.match(r'f(\d+)([rv])(\d*)', p[0])
            return (int(mm.group(1)), mm.group(2), int(mm.group(3) or 0))
        pages = sorted(pages, key=key)
    streams = {'A': [], 'B': []}
    for name, lang, lines in pages:
        if lang in streams:
            for ln, ws in lines:
                streams[lang].extend(ws)
    return streams


def band_stats(words, c):
    W = len(words) // WIN
    ws = words[:W * WIN]
    N = len(ws)
    base = ws if c['rankbase'] == 'retained' else words
    cnt, first = {}, {}
    for i, w in enumerate(base):
        cnt[w] = cnt.get(w, 0) + 1
        first.setdefault(w, i)
    if c['ties'] == 'first':
        ranked = sorted(cnt, key=lambda w: (-cnt[w], first[w]))
    else:
        ranked = sorted(cnt, key=lambda w: (-cnt[w], w))
    tot = {}
    for w in ws:
        tot[w] = tot.get(w, 0) + 1

    def band(lo, hi):
        types = ranked[lo:hi]
        obs, nul = [], []
        for t in types:
            counts = [0] * W
            for i, w in enumerate(ws):
                pass
            obs.append(t)
        return types
    # window counts for banded types only
    bands = {'common': ranked[COMMON[0]:COMMON[1]], 'rare': ranked[RARE[0]:RARE[1]]}
    need = set(bands['common']) | set(bands['rare'])
    wc = {t: [0] * W for t in need}
    for i, w in enumerate(ws):
        if w in need:
            wc[w][i // WIN] += 1
    res = dict(W=W, N=N, types=len(cnt), types_retained=len(tot))
    for name, types in bands.items():
        fo, fn = [], []
        for t in types:
            k = wc[t]
            n = sum(k)
            mean = n / W
            if n == 0:
                continue
            var = sum((x - mean) ** 2 for x in k) / (W - c['ddof'])
            p = n / N
            fn.append((1 - p) * (N - WIN) / (N - 1) * (W / (W - 1) if c['ddof'] else 1.0))
            fo.append(var / mean)
        res[name + '_n'] = len(fo)
        res[name + '_obs'] = sum(fo) / len(fo)
        res[name + '_null'] = sum(fn) / len(fn)
        res[name + '_X'] = res[name + '_obs'] / res[name + '_null'] - 1
        cs = [cnt[t] for t in types]
        res[name + '_cnt_lo'] = cs[-1]
        res[name + '_cnt_hi'] = cs[0]
        res[name + '_tied_at_edge'] = sum(1 for t in cnt if cnt[t] == cs[-1])
    res['S'] = res['rare_X'] - res['common_X']
    return res, ws


def shuffle_check(ws, c, n=200, seed='t1020'):
    """Monte Carlo mean Fano of the two bands vs exact null (information only)."""
    rng = random.Random(seed)
    res, _ = band_stats(ws, c)
    W = res['W']
    cnt = {}
    for w in ws:
        cnt[w] = cnt.get(w, 0) + 1
    ranked = sorted(cnt, key=lambda w: (-cnt[w], ws.index(w)))
    out = {}
    for name, (lo, hi) in (('common', COMMON), ('rare', RARE)):
        out[name] = 0.0
    bands = {'common': ranked[COMMON[0]:COMMON[1]], 'rare': ranked[RARE[0]:RARE[1]]}
    need = {t: k for k, ts in bands.items() for t in ts}
    acc = {'common': 0.0, 'rare': 0.0}
    w2 = list(ws)
    for _ in range(n):
        rng.shuffle(w2)
        wc = {t: [0] * W for t in need}
        for i, w in enumerate(w2):
            if w in wc:
                wc[w][i // WIN] += 1
        for k, ts in bands.items():
            f = 0.0
            for t in ts:
                x = wc[t]
                m = sum(x) / W
                f += (sum((v - m) ** 2 for v in x) / W) / m
            acc[k] += f / len(ts)
    return {k: v / n for k, v in acc.items()}, res


def fmt(x):
    return '%.6f' % x


def main():
    dl, out = sys.argv[1], sys.argv[2]
    names = sys.argv[3:] or list(VARIANTS) + list(CONVENTIONS)
    os.makedirs(out, exist_ok=True)
    allv = dict(VARIANTS)
    allv.update(CONVENTIONS)
    rows = []
    for name in names:
        conv = dict(PRIMARY)
        conv.update(allv[name])
        for label, fn in CELLS:
            streams = read_cell(os.path.join(dl, 'ivtff', fn), conv)
            for lang in ('B', 'A'):
                r, _ = band_stats(streams[lang], conv)
                rows.append(dict(conv=name, cell=label + '-' + lang, **r))
    keys = ['conv', 'cell', 'W', 'N', 'types', 'types_retained', 'common_n', 'common_obs', 'common_null', 'common_X',
            'common_cnt_lo', 'common_cnt_hi', 'rare_n', 'rare_obs', 'rare_null', 'rare_X', 'rare_cnt_lo',
            'rare_cnt_hi', 'rare_tied_at_edge', 'S']
    with open(os.path.join(out, 'grid.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(keys)
        for r in rows:
            w.writerow([r[k] if isinstance(r[k], (int, str)) else fmt(r[k]) for k in keys])


if __name__ == '__main__':
    main()
