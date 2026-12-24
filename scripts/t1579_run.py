"""T1579 independent recount of T762: T413d, T418a, T418b, T418f under the logged and the written head reader.
Usage: python3 -I -B scripts/t1579_run.py DL OUT [HASHSEED-label]
Standard library only. One process."""
import math
import random
import re
import sys
from collections import OrderedDict

sys.path.insert(0, 'scripts')
import t1579_lib as T

DL, OUT = sys.argv[1], sys.argv[2]
K = ('p', 'f', 'cph', 'cfh')
CONV = dict(brace='keep', comma_splits=True, gap='split')
NMIN = 10  # a section is tested from this many pages (unstated)
MC = 40000  # my null draws for Voynich rows (target ran fewer)
BOOT = 5000
rows = []  # (key, value) machine-readable


def put(key, val):
    rows.append((key, val))


def records(pages, reader):
    out = []
    for p in pages:
        if p['name'] == 'fRos':
            continue
        m = re.match(r'^f(\d+)([rv])(\d*)$', p['name'])
        paras = T.paragraphs(p, reader, CONV['brace'], CONV['comma_splits'], False, CONV['gap'])
        out.append(dict(name=p['name'], L=p['f'].get('L'), I=p['f'].get('I'), F=p['f'].get('F'),
                        leaf=int(m.group(1)) if m else None, side=m.group(2) if m else None, paras=paras))
    return out


def lv(line, meas):
    if meas == 'm1':
        return T.share(line, K)
    return T.mlen(line)


def mean(x):
    return sum(x) / len(x)


def page_set(recs, lang, meas):
    """T413d page set: first paragraph 2+ lines, at least one later paragraph of 2+ lines"""
    out = []
    for r in recs:
        if r['L'] != lang or not r['paras'] or len(r['paras'][0]) < 2:
            continue
        later = [q for q in r['paras'][1:] if len(q) >= 2]
        if not later:
            continue
        h = lv(r['paras'][0][0], meas)
        l = [lv(q[0], meas) for q in later]
        if h is None or any(x is None for x in l):
            continue
        body = [lv(x, meas) for q in [r['paras'][0]] + later for x in q[1:]]
        out.append(dict(rec=r, h=h, l=l, body=[b for b in body if b is not None]))
    return out


def d_stats(ps):
    n = len(ps)
    D = mean([p['h'] - mean(p['l']) for p in ps])
    allv = [[p['h']] + p['l'] for p in ps]
    nm = 0.0
    var = 0.0
    for v in allv:
        k = len(v)
        s = sum(v)
        t = [x - (s - x) / (k - 1) for x in v]
        m = sum(t) / k
        nm += m
        var += sum((x - m) ** 2 for x in t) / k
    nm /= n
    return dict(n=n, head=mean([p['h'] for p in ps]), later=mean([x for p in ps for x in p['l']]),
                body=mean([x for p in ps for x in p['body']]), D=D, nm=nm, sd=math.sqrt(var) / n, allv=allv)


def null_p(allv, Dobs, draws, rnd):
    up = lo = 0
    n = len(allv)
    pre = [(v, sum(v), len(v)) for v in allv]
    for _ in range(draws):
        t = 0.0
        for v, s, k in pre:
            x = v[rnd.randrange(k)]
            t += x - (s - x) / (k - 1)
        d = t / n
        if d >= Dobs - 1e-12:
            up += 1
        if d <= Dobs + 1e-12:
            lo += 1
    return (up + 1) / (draws + 1), (lo + 1) / (draws + 1)


def clt_p(st):
    z = (st['D'] - st['nm']) / st['sd'] if st['sd'] > 0 else 0.0
    return 0.5 * math.erfc(z / math.sqrt(2))


def fmt(x, d=3):
    return ('%+.*f' if False else '%.*f') % (d, x)


# ---------------- Latin source and pours
def latin_words():
    txt = open('%s/bible/Latin.xml' % DL, encoding='utf-8', errors='replace').read()
    segs = re.findall(r'<seg[^>]*>(.*?)</seg>', txt, re.S)
    w = []
    for s in segs:
        w += re.findall(r'[a-z]+', s.lower())
    return w


def pour(recs, words, rnd, lang=None):
    """same pages and line word counts, words from a Latin stream starting at a random offset"""
    pos = rnd.randrange(len(words))
    out = []
    for r in recs:
        if lang and r['L'] != lang:
            out.append(r)
            continue
        paras = []
        for q in r['paras']:
            nq = []
            for line in q:
                nq.append([words[(pos + i) % len(words)] for i in range(len(line))])
                pos += len(line)
            paras.append(nq)
        r2 = dict(r)
        r2['paras'] = paras
        out.append(r2)
    return out


def bank(words):
    pf = [w for w in words if w[0] in 'pf']
    long_ = [w for w in words if len(w) >= 9]
    return pf, long_


# ---------------- T413d
def t413d(recs, tag, lines):
    res = {}
    for lang in 'AB':
        for meas in ('m1', 'm2'):
            ps = page_set(recs, lang, meas)
            st = d_stats(ps)
            rnd = random.Random(1579)
            pu, pl = null_p(st['allv'], st['D'], MC, rnd)
            res[lang, meas] = (st, pu, pl)
        s1, pu1, pl1 = res[lang, 'm1']
        s2, pu2, pl2 = res[lang, 'm2']
        lines.append('| %s | %s | %d | %.3f / %.3f / %.3f | %+.3f (%+.3f) | %.4f / %.4f | %.3f / %.3f / %.3f | %+.3f (%+.3f) | %.4f / %.4f |' % (
            tag, lang, s1['n'], s1['head'], s1['later'], s1['body'], s1['D'], s1['nm'], pu1, pl1,
            s2['head'], s2['later'], s2['body'], s2['D'], s2['nm'], pu2, pl2))
        for meas, (s, pu, pl) in (('m1', res[lang, 'm1']), ('m2', res[lang, 'm2'])):
            for k in ('n', 'head', 'later', 'body', 'D', 'nm'):
                put('t413d.%s.%s.%s.%s' % (tag, lang, meas, k), s[k])
            put('t413d.%s.%s.%s.pup' % (tag, lang, meas), pu)
            put('t413d.%s.%s.%s.plo' % (tag, lang, meas), pl)
            put('t413d.%s.%s.%s.pclt' % (tag, lang, meas), clt_p(s))
    return res


TABH = '| Text | Layout | Pages | m1 head / later / body | D m1 (null) | p up / lo | m2 head / later / body | D m2 (null) | p up / lo |\n|---|---|---:|---|---|---|---|---|---|'


# ---------------- T418a / T418f leaves
def side_vals(recs, lang, kind, meas='m1'):
    """per (leaf, side): mean over its panels of the page head share (kind 'head') or of later heads mean (kind 'later')"""
    S = {}
    for r in recs:
        if r['L'] != lang or r['leaf'] is None or not r['paras']:
            continue
        if kind == 'head':
            if len(r['paras'][0]) < 2:
                continue
            v = lv(r['paras'][0][0], meas)
        else:
            if len(r['paras'][0]) < 2:
                continue
            ls = [lv(q[0], meas) for q in r['paras'][1:] if len(q) >= 2]
            ls = [x for x in ls if x is not None]
            if not ls:
                continue
            v = mean(ls)
        if v is None:
            continue
        S.setdefault((r['leaf'], r['side']), []).append((v, r['F']))
    return {k: (mean([x[0] for x in v]), v[0][1]) for k, v in S.items()}


def leaf_diffs(S):
    leaves = sorted({k[0] for k in S if (k[0], 'r') in S and (k[0], 'v') in S})
    return leaves, [S[(l, 'r')][0] - S[(l, 'v')][0] for l in leaves]


def flip_p(d, draws, rnd):
    obs = mean(d)
    hit = 0
    n = len(d)
    for _ in range(draws):
        s = 0.0
        for x in d:
            s += x if rnd.random() < 0.5 else -x
        if s / n >= obs - 1e-12:
            hit += 1
    return (hit + 1) / (draws + 1)


def boot_ci(d, draws, rnd):
    n = len(d)
    m = sorted(mean([d[rnd.randrange(n)] for _ in range(n)]) for _ in range(draws))
    return m[int(0.025 * draws)], m[int(0.975 * draws) - 1]


def pct(x):
    return x


def leaf_row(S):
    leaves, d = leaf_diffs(S)
    return dict(n=len(leaves), rec=mean([S[(l, 'r')][0] for l in leaves]), ver=mean([S[(l, 'v')][0] for l in leaves]),
                dbar=mean(d), d=d, leaves=leaves)


def t418a(recs, tag, lines, kind='head', name='t418a'):
    for lang in 'AB':
        S = side_vals(recs, lang, kind)
        r = leaf_row(S)
        rnd = random.Random(7)
        p = flip_p(r['d'], 200000, rnd)
        reps = [boot_ci(r['d'], BOOT, random.Random(100 + i)) for i in range(20)]
        lo = mean([x[0] for x in reps])
        hi = mean([x[1] for x in reps])
        sdlo = math.sqrt(sum((x[0] - lo) ** 2 for x in reps) / 19)
        sdhi = math.sqrt(sum((x[1] - hi) ** 2 for x in reps) / 19)
        lines.append('| %s | %s | %d | %.3f | %.3f | %+.4f | %+.4f to %+.4f | %.4f |' % (
            tag, lang, r['n'], r['rec'], r['ver'], r['dbar'], lo, hi, p))
        for k, v in (('n', r['n']), ('rec', r['rec']), ('ver', r['ver']), ('dbar', r['dbar']), ('p', p),
                     ('cilo', lo), ('cihi', hi), ('cilo_sd', sdlo), ('cihi_sd', sdhi)):
            put('%s.%s.%s.%s' % (name, tag, lang, k), v)
        if kind == 'head':
            for half, letters in (('outer', 'abcdef'), ('inner', 'uvwxyz')):
                rs = [S[(l, 'r')][0] for l in r['leaves'] if S[(l, 'r')][1] and S[(l, 'r')][1].lower() in letters]
                vs = [S[(l, 'v')][0] for l in r['leaves'] if S[(l, 'v')][1] and S[(l, 'v')][1].lower() in letters]
                put('%s.%s.%s.half_%s.rec' % (name, tag, lang, half), mean(rs) if rs else float('nan'))
                put('%s.%s.%s.half_%s.recn' % (name, tag, lang, half), len(rs))
                put('%s.%s.%s.half_%s.ver' % (name, tag, lang, half), mean(vs) if vs else float('nan'))
                put('%s.%s.%s.half_%s.vern' % (name, tag, lang, half), len(vs))


# ---------------- T418b
def t418b(recs, tag, lines):
    for lang in 'AB':
        ps = page_set(recs, lang, 'm1')
        secs = OrderedDict()
        for p in ps:
            secs.setdefault(p['rec']['I'], []).append(p)
        tested = [s for s in secs if len(secs[s]) >= NMIN]
        for s in sorted(secs):
            st = d_stats(secs[s])
            rnd = random.Random(1579)
            pu, pl = null_p(st['allv'], st['D'], MC, rnd)
            Ds = [p['h'] - mean(p['l']) for p in secs[s]]
            reps = [boot_ci(Ds, BOOT, random.Random(300 + i)) for i in range(10)]
            lo = mean([x[0] for x in reps]); hi = mean([x[1] for x in reps])
            lines.append('| %s | %s | %s%s | %d | %.3f / %.3f | %+.4f | %+.4f to %+.4f | %.4f |' % (
                tag, lang, s, '' if s in tested else ' (not tested)', st['n'], st['head'], st['later'], st['D'], lo, hi, pu))
            for k, v in (('n', st['n']), ('head', st['head']), ('later', st['later']), ('D', st['D']), ('p', pu),
                         ('cilo', lo), ('cihi', hi), ('tested', 1 if s in tested else 0)):
                put('t418b.%s.%s.%s.%s' % (tag, lang, s, k), v)
        allp = [p for s in tested for p in secs[s]]
        Dall = mean([p['h'] - mean(p['l']) for p in allp])
        Q = sum(len(secs[s]) * (mean([p['h'] - mean(p['l']) for p in secs[s]]) - Dall) ** 2 for s in tested)
        rnd = random.Random(55)
        dlist = [p['h'] - mean(p['l']) for p in allp]
        sizes = [len(secs[s]) for s in tested]
        draws = 20000
        hit = 0
        for _ in range(draws):
            rnd.shuffle(dlist)
            i = 0
            q = 0.0
            for sz in sizes:
                q += sz * (mean(dlist[i:i + sz]) - Dall) ** 2
                i += sz
            if q >= Q - 1e-15:
                hit += 1
        ph = (hit + 1) / (draws + 1)
        lines.append('| %s | %s | heterogeneity Q %.5f | p %.4f |' % (tag, lang, Q, ph))
        put('t418b.%s.%s.Q' % (tag, lang), Q)
        put('t418b.%s.%s.Qp' % (tag, lang), ph)


# ---------------- head counts
def head_counts(pages, tag, lines):
    cnt = {}
    for p in pages:
        if p['name'] == 'fRos':
            continue
        L = p['f'].get('L')
        for l in p['lines']:
            if len(l['loc']) > 1 and l['loc'][1] == 'P' and '<%>' in l['raw']:
                h, w = T.clean(l['raw'], **{'brace': 'keep', 'comma_splits': True, 'gap': 'split'})
                cnt.setdefault(L, [0, 0, 0])[0] += 1
                if w and T.CODE.search(w[0]):
                    cnt[L][1] += 1
                if w and T.dropped_logged(w[0]):
                    cnt[L][2] += 1
    for L in sorted(cnt, key=str):
        lines.append('| %s | %s | %d | %d | %d |' % (tag, L, *cnt[L]))
        for i, k in enumerate(('heads', 'code', 'any3')):
            put('heads.%s.%s.%s' % (tag, L, k), cnt[L][i])
    tot = [sum(cnt[L][i] for L in ('A', 'B')) for i in range(3)]
    lines.append('| %s | A+B | %d | %d | %d |' % (tag, *tot))
    for i, k in enumerate(('heads', 'code', 'any3')):
        put('heads.%s.AB.%s' % (tag, k), tot[i])


def main():
    zl = T.load('%s/ivtff/ZL3b-n.txt' % DL)
    it = T.load('%s/ivtff/IT2a-n.txt' % DL)
    md = ['# T1579 counts (run script output)\n']
    ln = ['| File | Layout | Heads | Rare-glyph code first word | Code, ? or apostrophe first word |', '|---|---|---:|---:|---:|']
    head_counts(zl, 'ZL', ln)
    head_counts(it, 'IT2a', ln)
    md += ['## Head counts', ''] + ln + ['']
    R = {}
    for reader in ('logged', 'written'):
        for tag, pages in (('ZL', zl), ('IT2a', it)):
            R[reader, tag] = records(pages, reader)
    for reader in ('logged', 'written'):
        ln = [TABH]
        for tag in ('ZL', 'IT2a'):
            t413d(R[reader, tag], '%s.%s' % (reader, tag), ln)
        md += ['## T413d, %s reader' % reader, ''] + ln + ['']
    for reader in ('logged', 'written'):
        ln = ['| Text | Layout | Leaves | Recto | Verso | dbar | 95% CI | p |', '|---|---|---:|---:|---:|---:|---|---:|']
        for tag in ('ZL', 'IT2a'):
            t418a(R[reader, tag], '%s.%s' % (reader, tag), ln)
        md += ['## T418a, %s reader' % reader, ''] + ln + ['']
    for reader in ('logged', 'written'):
        ln = ['| Text | Layout | Section | Pages | head / later | D | 95% CI | p |', '|---|---|---|---:|---|---:|---|---:|']
        for tag in ('ZL', 'IT2a'):
            t418b(R[reader, tag], '%s.%s' % (reader, tag), ln)
        md += ['## T418b, %s reader' % reader, ''] + ln + ['']
    for reader in ('logged', 'written'):
        ln = ['| Text | Layout | Leaves | Recto later | Verso later | dbar | 95% CI | p |', '|---|---|---:|---:|---:|---:|---|---:|']
        for tag in ('ZL', 'IT2a'):
            t418a(R[reader, tag], '%s.%s' % (reader, tag), ln, kind='later', name='t418f')
        md += ['## T418f, %s reader' % reader, ''] + ln + ['']
    open('%s/counts.md' % OUT, 'w').write('\n'.join(md) + '\n')
    with open('%s/values.csv' % OUT, 'w') as fh:
        fh.write('key,value\n')
        for k, v in rows:
            fh.write('%s,%s\n' % (k, repr(v) if isinstance(v, float) else v))


if __name__ == '__main__':
    main()
