"""T923 recount of T904's label closing flip. Standalone: stdlib only.
usage: t923_recount.py DATA_IVTFF_DIR OUT_DIR [passname]
conv dict holds the unstated-step choices; pass A is blind, pass B is edited after reading the reviewed code."""
import re, sys, os, random, json, math
from collections import Counter, defaultdict

UNITS3 = ('cth', 'ckh', 'cph', 'cfh')
UNITS2 = ('ch', 'sh')
CLOSERS = set('ynrlmsg')
HDR = re.compile(r'^<(f[0-9A-Za-z]+)>\s+<!(.*)>')
LOC = re.compile(r'^<(f[0-9A-Za-z]+)\.(\d+)([a-z]*),([@+=*&~!/]?)([A-Z])([0-9a-z]?)>\s*(.*)$')

A = dict(markers='@+=*&~', minunits=2, runtypes='PRC', tilde='break', suffix=True, hdr='self',
         native_draw=False, seed=0)
B = dict(A, tilde='join', suffix=False, hdr='zlregex', native_draw=True, seed=409)
ZLHDR = re.compile(r'^<(f\d+[rv]\d?)>\s*<!(.*)>')


def units(w):
    out, i = [], 0
    while i < len(w):
        if w[i:i+3] in UNITS3: out.append(w[i:i+3]); i += 3
        elif w[i:i+2] in UNITS2: out.append(w[i:i+2]); i += 2
        else: out.append(w[i]); i += 1
    return out


def clean(text, conv=A):
    t = re.sub(r'<!.*?>', '', text)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = t.replace('<->', '.')
    if conv['tilde'] == 'break': t = t.replace('<~>', '.')
    t = re.sub(r'<[^>]*>', '', t)
    t = t.replace('{', '').replace('}', '')
    t = t.strip()
    return [p for p in re.split(r'[.,]', t) if p]


def load(path, conv=A):
    pages, lines = {}, []
    for ln in open(path, encoding='latin-1'):
        ln = ln.rstrip('\n')
        m = HDR.match(ln)
        if m:
            pages[m.group(1)] = dict(re.findall(r'\$(\w)=(\w)', m.group(2)))
            continue
        m = LOC.match(ln)
        if m:
            pg, num, suf, mk, ty, sub, txt = m.groups()
            if suf and not conv['suffix']: continue
            lines.append((pg, int(num), suf, mk, ty, sub, txt))
    return pages, lines


def words(text, allow_q, conv=A):
    """returns list of (token, valid). valid tokens are [a-z]+ or [a-z?]+ with min units"""
    res = []
    pat = re.compile(r'[a-z?]+' if allow_q else r'[a-z]+')
    for p in clean(text, conv):
        res.append((p, bool(pat.fullmatch(p))))
    return res


def is_closer(us):
    return len(us[-1]) == 1 and us[-1] in CLOSERS


def sample(path, restored, conv=A):
    pages, lines = load(path, conv)
    if conv['hdr'] == 'zlregex':
        pages = {}
        for ln in open(os.path.join(os.path.dirname(path), 'ZL3b-n.txt'), encoding='utf-8'):
            h = ZLHDR.match(ln)
            if h: pages[h.group(1)] = dict(re.findall(r'\$(\w)=(\w+)', h.group(2)))
    lab, run = [], []
    for pg, num, suf, mk, ty, sub, txt in lines:
        if mk and mk not in conv['markers']:
            continue
        if ty == 'L':
            ws = words(txt, restored, conv)
            for tok, ok in ws:
                if not ok: continue
                us = units(tok)
                if len(us) < conv['minunits']: continue
                lab.append((pg, tok, us))
        elif ty in conv['runtypes']:
            for tok, ok in words(txt, False, conv):
                if not ok: continue
                us = units(tok)
                if len(us) < conv['minunits']: continue
                run.append((pg, tok, us))
    return pages, lab, run


def strata(pages, run):
    c = Counter(pages.get(p, {}).get('I', '?') for p, _, _ in run)
    return c


def key_of(pages, pg, bigtypes):
    t = pages.get(pg, {}).get('I', '?')
    return ('I', t) if t in bigtypes else ('L', pages.get(pg, {}).get('L', '?'))


def analyze(path, restored, conv=A, ndraw=2000, seeds=(0,), shared=None):
    pages, lab, run = sample(path, restored, conv)
    rc = strata(pages, run)
    big = {t for t, n in rc.items() if n >= 300}
    pool = defaultdict(list)
    for pg, tok, us in run:
        pool[key_of(pages, pg, big)].append(1 if is_closer(us) else 0)
    # run words keyed: type pool only for big types; language pool from all words of that language
    langpool = defaultdict(list)
    for pg, tok, us in run:
        langpool[pages.get(pg, {}).get('L', '?')].append(1 if is_closer(us) else 0)
    lk = []
    for pg, tok, us in lab:
        k = key_of(pages, pg, big)
        lk.append(k)
    def poolfor(k):
        return pool[k] if k[0] == 'I' else langpool[k[1]]
    nlab = len(lab)
    close = sum(1 for _, _, us in lab if is_closer(us))
    exact = sum(sum(poolfor(k)) / len(poolfor(k)) for k in lk) / nlab
    unk_first = sum(1 for _, _, us in lab if us[0] == '?')
    unk_last = sum(1 for _, _, us in lab if us[-1] == '?')
    out = dict(n=nlab, close=close, share=close / nlab, exact=exact, unk_first=unk_first,
               unk_last=unk_last, nrun=len(run), big=sorted(big), runtypes=dict(rc))
    ivs = []
    for sd in (seeds if not conv['native_draw'] else [conv['seed']]):
        rng = shared if shared is not None else random.Random(sd)
        draws = []
        P = [poolfor(k) for k in lk]
        for _ in range(ndraw):
            s = 0
            for p in P:
                s += p[rng.randrange(len(p))]
            draws.append(s / nlab)
        if shared is not None:
            for p in P:
                for _ in range(20): rng.randrange(len(p))
            for p in P:
                for _ in range(20): rng.randrange(len(p))
        draws.sort()
        lo = draws[int(0.005 * ndraw)]; hi = draws[int(0.995 * ndraw) - 1]
        ivs.append((lo, hi, sum(draws) / ndraw))
    out['ivs'] = ivs
    return out, lab, run


if __name__ == '__main__':
    d, o = sys.argv[1], sys.argv[2]
    os.makedirs(o, exist_ok=True)
    conv = B if (len(sys.argv) > 3 and sys.argv[3] == 'B') else A
    shared = {False: random.Random(409), True: random.Random(409)}
    for name, f in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
        for restored in (False, True):
            r, lab, run = analyze(os.path.join(d, f), restored, conv, seeds=range(3),
                                  shared=shared[restored] if conv['native_draw'] else None)
            print(name, 'restored' if restored else 'native', json.dumps(
                {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k != 'ivs'}),
                [tuple(round(x, 4) for x in iv) for iv in r['ivs']])
