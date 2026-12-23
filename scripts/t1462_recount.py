"""T1462: independent recount of T418e and T422a. Usage: t1462_recount.py DL OUT.json [key=value ...]"""
import json, math, random, re, sys
from collections import defaultdict
from pathlib import Path

DS = (-3, -2, 0, 2, 3)
C = dict(braces='delete', space=0, perms=1000, ctl_runs=10, ctl_perms=100, plant_seeds=20, seed=1462)
BENCH = (('cth', 'T'), ('ckh', 'K'), ('cph', 'P'), ('cfh', 'F'), ('ch', 'C'), ('sh', 'S'))


def units(w):
    w = re.sub(r'@(\d+);', lambda m: chr(0xE000 + int(m.group(1))), w).lower().replace("'", '')
    for a, b in BENCH:
        w = w.replace(a, b)
    return w


def load(path, braces):
    pages, page, open_para, para = [], None, False, 0
    for raw in path.read_text(encoding='latin-1').splitlines():
        head = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if head:
            v = dict(re.findall(r'\$(\w)=(\w)', head.group(2)))
            page = dict(name=head.group(1), L=v.get('L'), Q=v.get('Q'), lines=[])
            pages.append(page)
            open_para = False
            continue
        m = re.match(r'<f\w+\.\w+,.(\w)\w*(?:;\w)?>\s+(.*)', raw)
        if not m or m.group(1) != 'P':
            continue
        t = m.group(2)
        if '<%>' in t or not open_para:
            para += 1
        open_para = '<$>' not in t
        gap = '<->' in t
        t = re.sub(r'<!.*?>', '', t)
        t = re.sub(r'<.*?>', '.', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'\{[^}]*\}', '', t) if braces == 'delete' else t.replace('{', '').replace('}', '')
        words = [u for u in (units(w) for w in re.split(r'[.,\s]+', t)) if u]
        page['lines'].append(dict(w=words, gap=gap, para=para))
    return [p for p in pages if p['L'] in ('A', 'B') and p['lines']]


def upper_index(lines, i, rel):
    if rel == 'above':
        k = i - 1
    elif rel == 'two_up':
        k = i - 2
    else:
        k = i - 3 if i >= 3 else i + 3
    if not 0 <= k < len(lines) or lines[k]['gap'] or lines[i]['gap']:
        return None
    if rel != 'other' and lines[k]['para'] != lines[i]['para']:
        return None
    return k


def cover(lower, wi, upper):
    off = sum(len(w) + C['space'] for w in lower[:wi]) + len(lower[wi]) - 1
    s = 0
    for j, w in enumerate(upper):
        if s <= off < s + len(w):
            return j
        s += len(w) + C['space']
    return None


def slots(pages, layout, rel):
    out = []
    for pi, p in enumerate(pages):
        if p['L'] != layout:
            continue
        ls = p['lines']
        for i, ln in enumerate(ls):
            k = upper_index(ls, i, rel)
            if k is None:
                continue
            n = len(ln['w'])
            for wi in range(1, n - 1):
                j = cover(ln['w'], wi, ls[k]['w'])
                if j is not None:
                    out.append(dict(pi=pi, li=i, wi=wi, k=k, j=j, w=ln['w'][wi], up=ls[k]['w'], Q=p['Q'],
                                    key=(pi, 5 * wi // n, i % 2)))
    return out


NEAR = {}


def near(a, b):
    r = NEAR.get((a, b))
    if r is None:
        if a == b:
            r = True
        elif abs(len(a) - len(b)) > 1:
            r = False
        else:
            i = 0
            while i < min(len(a), len(b)) and a[i] == b[i]:
                i += 1
            if len(a) == len(b):
                r = a[i + 1:] == b[i + 1:]
            elif len(a) > len(b):
                r = a[i + 1:] == b[i:]
            else:
                r = a[i:] == b[i + 1:]
        NEAR[a, b] = r
    return r


def keep(kind, w, u):
    if w == u:
        return False
    if kind == 'e':  # T418e
        return w[0] != u[0]
    if kind == 'f1':
        return w[0] != u[0] and not near(w, u)
    return w[0] == u[0] and not near(w, u)  # same first unit


def permutations(sl, n, rng):
    groups = defaultdict(list)
    for x, s in enumerate(sl):
        groups[s['key']].append(x)
    words = [s['w'] for s in sl]
    for _ in range(n):
        out = words[:]
        for g in groups.values():
            vals = [words[x] for x in g]
            rng.shuffle(vals)
            for x, v in zip(g, vals):
                out[x] = v
        yield out


def mean(v):
    return sum(v) / len(v)


def sd(v):
    m = mean(v)
    return math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1))


def lor(t):
    a, b, c, d = (x + 0.5 for x in t)
    return math.log(a * d / (b * c))


def stats(obs, null):
    """O/E, z and their SEs from an observed rate and null rates."""
    n, m, s = len(null), mean(null), sd(null)
    oe, z = obs / m, (obs - m) / s
    return dict(oe=oe, z=z, se_oe=oe * s / (m * math.sqrt(n)), se_z=math.sqrt((1 + z * z / 2) / n))


def evaluate(sl, specs, nperm, rng):
    """specs: name -> (kind, d, quire set or None, measure)."""
    pre = {}
    for name, (kind, d, quires, meas) in specs.items():
        pre[name] = [(x, s['up'][s['j'] + d]) for x, s in enumerate(sl)
                     if 1 <= s['j'] + d <= len(s['up']) - 2 and (quires is None or s['Q'] in quires)]

    def rates(words):
        out = {}
        for name, (kind, d, quires, meas) in specs.items():
            n = hit = 0
            tab = [0, 0, 0, 0]
            for x, u in pre[name]:
                w = words[x]
                if kind == 'joint':
                    if w == u or near(w, u):
                        continue
                    tab[(0 if w[0] == u[0] else 2) + (0 if w[-1] == u[-1] else 1)] += 1
                    continue
                if keep(kind, w, u):
                    n += 1
                    hit += (w[-1] == u[-1]) if meas == 'last' else (len(w) == len(u))
            out[name] = lor(tab) if kind == 'joint' else (hit / n if n else 0.0, n)
        return out

    obs = rates([s['w'] for s in sl])
    null = [rates(w) for w in permutations(sl, nperm, rng)]
    return obs, null


def summarize(obs, null, name):
    r = stats(obs[name][0], [x[name][0] for x in null])
    r['n'] = obs[name][1]
    return r


def peak(obs, null, names):
    """names: d -> spec name."""
    n = len(null)
    m = {d: mean([x[k][0] for x in null]) for d, k in names.items()}
    oe = {d: obs[k][0] / m[d] for d, k in names.items()}
    others = [d for d in names if d != 0]
    pk = oe[0] - mean([oe[d] for d in others])
    null_pk = [x[names[0]][0] / m[0] - mean([x[names[d]][0] / m[d] for d in others]) for x in null]
    infl = [-oe[0] * (x[names[0]][0] / m[0] - 1) + mean([oe[d] * (x[names[d]][0] / m[d] - 1) for d in others])
            for x in null]
    s = sd(null_pk)
    z = pk / s
    return dict(peak=pk, zpeak=z, se_peak=sd(infl) / math.sqrt(n), se_zpeak=math.sqrt((1 + z * z / 2) / n))


def rel_row(pages, layout, rel, nperm, rng):
    sl = slots(pages, layout, rel)
    obs, null = evaluate(sl, dict(last=('e', 0, None, 'last'), length=('e', 0, None, 'len')), nperm, rng)
    a, b = summarize(obs, null, 'last'), summarize(obs, null, 'length')
    return dict(pairs=a['n'], oe=a['oe'], z=a['z'], se_oe=a['se_oe'], se_z=a['se_z'],
                loe=b['oe'], lz=b['z'], se_loe=b['se_oe'], se_lz=b['se_z'])


def bible(dl, name):
    text = (dl / 'bible' / f'{name}.xml').read_text(encoding='utf-8')
    out = []
    for seg in re.findall(r'<seg[^>]*>(.*?)</seg>', text, re.S):
        for w in seg.lower().split():
            w = ''.join(c for c in w if c.isalpha())
            if w:
                out.append(w)
    return out


def pour(pages, layout, words):
    out, at = [], 0
    for p in pages:
        if p['L'] != layout:
            continue
        lines = []
        for ln in p['lines']:
            n = len(ln['w'])
            lines.append(dict(ln, w=words[at:at + n]))
            at += n
        out.append(dict(p, lines=lines))
    return out


def plant_latin(pages, layout, words, rng):
    by_end = defaultdict(list)
    for w in words:
        by_end[w[-1]].append(w)
    out = [dict(p, lines=[dict(l, w=l['w'][:]) for l in p['lines']]) for p in pages]
    for s in slots(out, layout, 'above'):
        u = out[s['pi']]['lines'][s['k']]['w'][s['j']]
        if 1 <= s['j'] <= len(s['up']) - 2 and rng.random() < 0.02:
            out[s['pi']]['lines'][s['li']]['w'][s['wi']] = rng.choice(by_end[u[-1]])
    return out


def t418e(dl, pages, out):
    lat, ger = bible(dl, 'Latin'), bible(dl, 'German')
    zl = pages['ZL']
    for layout in 'AB':
        for name, words in (('Latin', lat), ('German', ger)):
            rng = random.Random(f'{C["seed"]} {name} {layout}')
            out[f'e|{name}|{layout}|above'] = rel_row(pour(zl, layout, words), layout, 'above', C['perms'], rng)
        base = pour(zl, layout, lat)
        rng = random.Random(f'{C["seed"]} plant {layout}')
        row = rel_row(plant_latin(base, layout, lat, rng), layout, 'above', C['perms'], rng)
        reps = [rel_row(plant_latin(base, layout, lat, random.Random(f'{C["seed"]} p{r} {layout}')), layout,
                        'above', 200, random.Random(r)) for r in range(C['plant_seeds'])]
        for f in ('oe', 'z', 'loe', 'lz'):
            row['se_' + f] = math.hypot(row['se_' + f], sd([x[f] for x in reps]))
        out[f'e|plant|{layout}|above'] = row
    for t in ('ZL', 'IT2a'):
        for layout in 'AB':
            for rel in ('above', 'two_up', 'other'):
                rng = random.Random(f'{C["seed"]} {t} {layout} {rel}')
                out[f'e|{t}|{layout}|{rel}'] = rel_row(pages[t], layout, rel, C['perms'], rng)


def halves(pages, layout):
    q = []
    for p in pages:
        if p['L'] == layout and p['Q'] not in q:
            q.append(p['Q'])
    return {'all': None, 'h1': set(q[0::2]), 'h2': set(q[1::2])}


def t422a_voynich(pages, out):
    for t in ('ZL', 'IT2a'):
        for layout in 'AB':
            sl = slots(pages[t], layout, 'above')
            hv = halves(pages[t], layout)
            specs = {}
            for h, q in hv.items():
                for d in DS:
                    specs[f'{h} {d}'] = ('f1', d, q, 'last')
                specs[f'{h} e'] = ('e', 0, q, 'last')
                for d in DS:
                    specs[f'{h} s{d}'] = ('same', d, q, 'last')
                specs[f'{h} j'] = ('joint', 0, q, 'last')
            obs, null = evaluate(sl, specs, C['perms'], random.Random(f'{C["seed"]} a {t} {layout}'))
            for h in hv:
                row = peak(obs, null, {d: f'{h} {d}' for d in DS})
                row['n'] = obs[f'{h} 0'][1]
                for d in DS:
                    r = summarize(obs, null, f'{h} {d}')
                    row[f'oe{d}'], row[f'se_oe{d}'] = r['oe'], r['se_oe']
                e = summarize(obs, null, f'{h} e')
                row.update(eoe=e['oe'], ez=e['z'], se_eoe=e['se_oe'], se_ez=e['se_z'])
                s = summarize(obs, null, f'{h} s0')
                sp = peak(obs, null, {d: f'{h} s{d}' for d in DS})
                row.update(sn=s['n'], soe=s['oe'], se_soe=s['se_oe'], speak=sp['peak'], szpeak=sp['zpeak'],
                           se_speak=sp['se_peak'], se_szpeak=sp['se_zpeak'])
                v = [x[f'{h} j'] for x in null]
                diff = obs[f'{h} j'] - mean(v)
                z = diff / sd(v)
                row.update(dlor=diff, zlor=z, se_dlor=sd(v) / math.sqrt(len(v)),
                           se_zlor=math.sqrt((1 + z * z / 2) / len(v)))
                out[f'a|{t}|{layout}|{h}'] = row


def shuffled(pages, layout, rng):
    out = []
    for p in pages:
        if p['L'] != layout:
            continue
        pool = [w for l in p['lines'] for w in l['w'][1:-1]]
        rng.shuffle(pool)
        it = iter(pool)
        lines = [dict(l, w=[w if x in (0, len(l['w']) - 1) else next(it) for x, w in enumerate(l['w'])])
                 for l in p['lines']]
        out.append(dict(p, lines=lines))
    return out


def plant_echo(pages, layout, q, mix, rng):
    out = [dict(p, lines=[dict(l, w=l['w'][:]) for l in p['lines']]) for p in pages]
    pools = []
    for p in out:
        d = defaultdict(list)
        for l in p['lines']:
            for w in l['w']:
                d[len(w), w[-1]].append(w)
        pools.append(d)
    for s in slots(out, layout, 'above'):
        lines = out[s['pi']]['lines']
        up = lines[s['k']]['w']
        if not 1 <= s['j'] <= len(up) - 2 or rng.random() >= q:
            continue
        u = up[s['j']]
        end = rng.choice(up[1:-1])[-1] if mix else u[-1]
        w = lines[s['li']]['w'][s['wi']]
        cand = [c for c in pools[s['pi']][len(w), end] if c[0] != u[0] and not near(c, u)]
        if cand:
            lines[s['li']]['w'][s['wi']] = rng.choice(cand)
    return out


def shares(pages, layout):
    n = hit = 0
    mix = 0.0
    for s in slots(pages, layout, 'above'):
        up, j, w = s['up'], s['j'], s['w']
        if not 1 <= j <= len(up) - 2 or not keep('f1', w, up[j]):
            continue
        n += 1
        hit += w[-1] == up[j][-1]
        mix += mean([v[-1] == up[j][-1] for v in up[1:-1]])
    return hit / n, mix / n


def t422a_controls(pages, out):
    for layout in 'AB':
        runs = defaultdict(list)
        for r in range(C['ctl_runs']):
            rng = random.Random(f'{C["seed"]} ctl {layout} {r}')
            base = shuffled(pages['ZL'], layout, rng)
            p0, m = shares(base, layout)
            for kind in ('negative', 'glance', 'mix'):
                q = 0.0 if kind == 'negative' else 0.05 * p0 / ((1.0 if kind == 'glance' else m) - p0)
                text = base if kind == 'negative' else plant_echo(base, layout, q, kind == 'mix', rng)
                sl = slots(text, layout, 'above')
                specs = {f'{d}': ('f1', d, None, 'last') for d in DS}
                obs, null = evaluate(sl, specs, C['ctl_perms'], rng)
                pk = peak(obs, null, {d: f'{d}' for d in DS})
                oe0 = summarize(obs, null, '0')['oe'] - 1
                runs[kind].append((q, oe0, pk['peak'], pk['peak'] >= 0.025 and pk['zpeak'] >= 3))
        for kind, v in runs.items():
            row = dict(positive=sum(x[3] for x in v))
            for x, f in enumerate(('q', 'oe0', 'peak')):
                col = [y[x] for y in v]
                row[f], row['se_' + f] = mean(col), sd(col) / math.sqrt(len(col))
            out[f'c|{kind}|{layout}'] = row


def main():
    dl, dest = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    for a in sys.argv[3:]:
        k, v = a.split('=')
        C[k] = type(C[k])(v)
    pages = {t: load(dl / 'ivtff' / f, C['braces']) for t, f in (('ZL', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt'))}
    out = dict(config=dict(C))
    t418e(dl, pages, out)
    print('t418e done', flush=True)
    t422a_controls(pages, out)
    print('controls done', flush=True)
    t422a_voynich(pages, out)
    out['halves'] = {l: {h: sorted(q) for h, q in halves(pages['ZL'], l).items() if q} for l in 'AB'}
    dest.write_text(json.dumps(out, indent=1, sort_keys=True) + '\n')


main()
