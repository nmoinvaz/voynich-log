"""T1466 pass 2: independent recount of T422d (F481), conventions taken from the reviewed code after pass-1 counts were frozen.
Standard library only; own implementation.
usage: python3 -I -B t1466_recount2.py <dl dir> <out dir>"""
import collections, html, random, re, statistics, sys, unicodedata
dl, outdir = sys.argv[1], sys.argv[2]
TOK = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
PF = {'p', 'f', 'cph', 'cfh'}
NBOOT, NPOUR, QI, QC = 2000, 10, .4, .15
SEED = 14660

def lines(path):
    """(lang, page, words, para_start, para_end); words kept only if [a-z]+ after markup removal."""
    lang, out = {}, []
    for raw in open(path, encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s.*\$L=([AB])', raw)
        if h:
            lang[h[1]] = h[2]; continue
        m = re.match(r'<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)', raw)
        if not m: continue
        t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', m[4]).replace('<->', '.GAP.')
        start, end = '<%>' in t or m[3] == '@', '<$>' in t
        t = re.sub(r'\{([^}]*)\}', r'\1', re.sub(r'<[^>]*>', '', t)).replace(',', '.')
        ws = [TOK.findall(x) for x in t.split('.') if re.fullmatch(r'[a-z]+', x)]
        if ws and lang.get(m[1]): out.append((lang[m[1]], m[1], ws, start, end))
    return out

def headers(path):
    out = {}
    for raw in open(path, encoding='utf-8'):
        h = re.match(r'<(f\d+[rv]\d?)>\s*<!(.*)>', raw)
        if h: out[h[1]] = dict(re.findall(r'\$(\w)=(\w+)', h[2]))
    return out

def paragraphs(L):
    paras, cur = [], []
    for i, l in enumerate(L):
        if cur and (l[3] or L[cur[-1]][1] != l[1]):
            paras.append(cur); cur = []
        cur.append(i)
        if l[4]:
            paras.append(cur); cur = []
    if cur: paras.append(cur)
    return paras

def head_index(L):
    out, first = collections.defaultdict(list), {}
    for p in paragraphs(L):
        pg = L[p[0]][1]; first.setdefault(pg, p)
        if len(p) >= 2: out[pg].append(p[0])
    return {pg: v for pg, v in out.items() if len(v) >= 2 and len(first[pg]) >= 2}

init = lambda ws: float(any(g in PF for g in ws[0]))
count = lambda ws: float(sum(g in PF for w in ws[1:] for g in w))
glyphs = lambda ws: float(sum(len(w) for w in ws))
def rest_share(ws):
    n = sum(len(w) for w in ws[1:])
    return sum(g in PF for w in ws[1:] for g in w) / n if n else 0.0

def groups(L, HI, sec, f):
    O = {pg: (f(L[v[0]][2]), [f(L[i][2]) for i in v[1:]]) for pg, v in HI.items() if sec.get(pg) in ('H', 'B')}
    R = {pg: (f(L[v[0]][2]), [f(L[i][2]) for i in v[1:]]) for pg, v in HI.items() if sec.get(pg) == 'S'}
    return O, R

def stats(O, R):
    op = statistics.mean(a for a, _ in O.values()); ol = statistics.mean(x for _, b in O.values() for x in b)
    rp = statistics.mean(a for a, _ in R.values()); rl = statistics.mean(x for _, b in R.values() for x in b)
    gap = op - ol
    return dict(op=op, ol=ol, rp=rp, rl=rl, gap=gap, lam=(rl - ol) / gap if gap else float('nan'))

def boot(O, R, r):
    ok, rk = sorted(O), sorted(R); g, lam = [], []
    for _ in range(NBOOT):
        s = stats({i: O[k] for i, k in enumerate(r.choice(ok) for _ in ok)}, {i: R[k] for i, k in enumerate(r.choice(rk) for _ in rk)})
        g.append(s['gap']); lam.append(s['lam'] if s['gap'] else 0.0)
    g.sort(); lam.sort()
    return (g[int(.025 * NBOOT)], g[int(.975 * NBOOT) - 1]), (lam[int(.025 * NBOOT)], lam[int(.975 * NBOOT) - 1])

def reading(L, HI, sec, r):
    out = {}
    for nm, f in (('init', init), ('count', count)):
        O, R = groups(L, HI, sec, f); s = stats(O, R); gci, lci = boot(O, R, r)
        out[nm] = dict(s, gci=gci, lci=lci, usable=gci[0] > 0, nO=len(O), nR=len(R))
    use = [x for x in out.values() if x['usable']]
    if not use: v = 'none usable'
    elif any(x['lci'][0] > .5 for x in use) and not any(x['lci'][1] < .5 for x in use): v = 'entry'
    elif all(x['lci'][1] < .5 for x in use): v = 'ordinary'
    else: v = 'undecided'
    return v, out

def bible_words(path):
    raw = open(path, encoding='utf-8').read(); out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        out += re.findall(r'[^\W\d_]+', html.unescape(seg).lower())
    def clean(text):
        t = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
        t = ''.join({'æ': 'ae', 'œ': 'oe', 'ð': 'd', 'þ': 'th', 'ł': 'l', 'ß': 'ss', 'ø': 'o'}.get(c, c) for c in t.lower())
        return ''.join(c for c in t if c.isalpha()).replace('w', 'uu').replace('j', 'i').replace('k', 'c')
    return [w for w in (clean(x) for x in out) if w]

def pour(L, words):
    it = iter(words)
    return [(l[0], l[1], [tuple(next(it)) for _ in l[2]], l[3], l[4]) for l in L]

def plant(L, HI, sec, latp, latpf, mode, r):
    tgt = set()
    for pg, v in HI.items():
        if sec.get(pg) not in ('H', 'B', 'S'): continue
        tgt.add(v[0])
        if mode == 'entry' and sec.get(pg) == 'S': tgt.update(v[1:])
    out = []
    for i, l in enumerate(L):
        ws = l[2]
        if i in tgt:
            ws = [r.choice(latp) if r.random() < QI else ws[0]] + [r.choice(latpf) if r.random() < QC else w for w in ws[1:]]
        out.append((l[0], l[1], ws, l[3], l[4]))
    return out

def cells(out):
    f = lambda x: f"{x['op']:.3f} / {x['ol']:.3f} / {x['rp']:.3f} / {x['rl']:.3f}"
    return f

def row(name, v, out):
    cs = []
    for nm in ('init', 'count'):
        x = out[nm]
        cs.append(f"{x['op']:.3f} / {x['ol']:.3f} / {x['rp']:.3f} / {x['rl']:.3f} | {x['gap']:+.3f} ({x['gci'][0]:+.3f} to {x['gci'][1]:+.3f}) | "
                  f"{x['lam']:.2f} ({x['lci'][0]:.2f} to {x['lci'][1]:.2f}){'' if x['usable'] else ' (not usable)'}")
    return f"| {name} | {out['init']['nO']} / {out['init']['nR']} | " + ' | '.join(cs) + f' | {v} |'

if __name__ == '__main__':
    sec = {pg: h.get('I') for pg, h in headers(dl + '/ivtff/ZL3b-n.txt').items()}
    lat = bible_words(dl + '/bible/Latin.xml')
    latp = sorted({tuple(w) for w in lat if w[0] in ('p', 'f')}); latpf = sorted({tuple(w) for w in lat if 'p' in w or 'f' in w})
    ZL = lines(dl + '/ivtff/ZL3b-n.txt'); IT = lines(dl + '/ivtff/IT2a-n.txt')
    hdr = ['| Text | Pages O / R | init: O page / O later / R page / R later | init gap (CI) | init lambda (CI) | count: O page / O later / R page / R later | count gap (CI) | count lambda (CI) | Reading |', '|---|---|---|---|---|---|---|---|---|']
    md = ['## T1466 recount of T422d (own implementation)\n', '### Controls (Latin in the ZL lines)\n'] + hdr
    off = len(lat) // NPOUR; tally = collections.Counter(); ctl_rows = {}
    for mode in ('none', 'entry', 'page-only'):
        for k in range(NPOUR):
            P = [l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == 'B']; HI = head_index(P)
            if mode != 'none': P = plant(P, HI, sec, latp, latpf, mode, random.Random(SEED + k))
            v, out = reading(P, HI, sec, random.Random(SEED + 7 * k)); tally[(mode, v)] += 1
            ctl_rows[(mode, k)] = (v, out)
            if k < 2: md.append(row(f'Latin, {mode} plant, pour {k + 1}', v, out))
    ctl = tally[('entry', 'entry')] >= 8 and tally[('page-only', 'ordinary')] >= 8 and tally[('page-only', 'entry')] <= 1 and tally[('none', 'entry')] <= 1
    md += ['', 'Readings out of 10: ' + ', '.join(f'{m} plant -> {v} {c}' for (m, v), c in sorted(tally.items())),
           f"\nControls: {'pass' if ctl else 'FAIL'}\n", '### Voynich\n'] + hdr
    V = {}
    for name, L in (('ZL', ZL), ('IT2a', IT)):
        LL = [l for l in L if l[0] == 'B']; HI = head_index(LL)
        v, out = reading(LL, HI, sec, random.Random(SEED + 99)); V[name] = (v, out)
        md.append(row(f'Voynich {name}', v, out))
    md += ['', 'Descriptive:', '', '| Text | Length: O page / O later / R page / R later | Rest-of-line share |', '|---|---|---|']
    for name, L in (('ZL', ZL), ('IT2a', IT)):
        LL = [l for l in L if l[0] == 'B']; HI = head_index(LL); c = []
        for f in (glyphs, rest_share):
            s = stats(*groups(LL, HI, sec, f))
            c.append(f"{s['op']:.1f} / {s['ol']:.1f} / {s['rp']:.1f} / {s['rl']:.1f}" if f is glyphs else f"{s['op']:.3f} / {s['ol']:.3f} / {s['rp']:.3f} / {s['rl']:.3f}")
        md.append(f'| Voynich {name} | {c[0]} | {c[1]} |')
    md += ['', f'- Readings: ZL {V["ZL"][0]}, IT2a {V["IT2a"][0]}.']
    # spread of interval ends over 20 resampling seeds, Voynich
    md += ['', '### Resampling spread (20 seeds, 2000 draws each): mean and SD of each interval end', '', '| Text | Measure | gap lo | gap hi | lambda lo | lambda hi |', '|---|---|---|---|---|---|']
    for name, L in (('ZL', ZL), ('IT2a', IT)):
        LL = [l for l in L if l[0] == 'B']; HI = head_index(LL)
        for nm, f in (('init', init), ('count', count)):
            O, R = groups(LL, HI, sec, f); acc = [[], [], [], []]
            for s in range(20):
                gci, lci = boot(O, R, random.Random(SEED + 1000 + s))
                for a, x in zip(acc, (gci[0], gci[1], lci[0], lci[1])): a.append(x)
            md.append(f'| {name} | {nm} | ' + ' | '.join(f'{statistics.mean(a):.3f} ± {statistics.stdev(a):.3f}' for a in acc) + ' |')
    md += ['', '### Resampling spread, no-plant pours 1 and 2 (20 seeds): mean ± SD of each interval end', '', '| Pour | Measure | gap lo | gap hi | lambda lo | lambda hi |', '|---|---|---|---|---|---|']
    for k in range(2):
        P0 = [l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == 'B']; HI = head_index(P0)
        for nm, f in (('init', init), ('count', count)):
            O, R = groups(P0, HI, sec, f); acc = [[], [], [], []]
            for s in range(20):
                gci, lci = boot(O, R, random.Random(SEED + 2000 + s))
                for a, x in zip(acc, (gci[0], gci[1], lci[0], lci[1])): a.append(x)
            md.append(f'| none {k + 1} | {nm} | ' + ' | '.join(f'{statistics.mean(a):.3f} ± {statistics.stdev(a):.3f}' for a in acc) + ' |')
    # planted-cell spread, pours 1-2: SD of cells over 20 plant seeds
    md += ['', '### Planted-row cells: mean ± SD over 20 plant seeds (pours 1 and 2)', '', '| Mode | Pour | init O page | init R page | init R later | count O page | count R page | count R later |', '|---|---|---|---|---|---|---|---|']
    for mode in ('entry', 'page-only'):
        for k in range(2):
            P0 = [l for l in pour(ZL, lat[k * off:] + lat[:k * off]) if l[0] == 'B']; HI = head_index(P0); vals = collections.defaultdict(list)
            for s in range(20):
                P = plant(P0, HI, sec, latp, latpf, mode, random.Random(SEED + 5000 + s))
                for nm, f in (('init', init), ('count', count)):
                    st = stats(*groups(P, HI, sec, f))
                    for key in ('op', 'rp', 'rl'): vals[(nm, key)].append(st[key])
            md.append(f'| {mode} | {k + 1} | ' + ' | '.join(f'{statistics.mean(vals[(nm, key)]):.3f} ± {statistics.stdev(vals[(nm, key)]):.3f}' for nm in ('init', 'count') for key in ('op', 'rp', 'rl')) + ' |')
    md += ['', '### All pours (reading per pour)', '', '| Mode | ' + ' | '.join(str(k + 1) for k in range(NPOUR)) + ' |', '|---|' + '---|' * NPOUR]
    for mode in ('none', 'entry', 'page-only'):
        md.append(f'| {mode} | ' + ' | '.join(ctl_rows[(mode, k)][0] for k in range(NPOUR)) + ' |')
    import json
    json.dump({'V': {n: {m: {k: (list(x) if isinstance(x, tuple) else x) for k, x in o.items()} for m, o in out.items()} for n, (v, out) in V.items()},
               'tally': {f'{m}|{v}': c for (m, v), c in sorted(tally.items())}}, open(outdir + '/recount2.json', 'w'), indent=1, sort_keys=True)
    open(outdir + '/recount2.md', 'w').write('\n'.join(md) + '\n'); print('\n'.join(md))
