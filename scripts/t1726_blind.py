"""T1726 stage A: blind stream-rho recount. Usage: t1726_blind.py DL TIMM OUTDIR"""
import sys, re, random, math
from collections import Counter

DL, TIMM, OUT = sys.argv[1:4]

def rank_first(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    for k, i in enumerate(order):
        r[i] = k + 1.0
    return r

def rank_avg(v):
    order = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    k = 0
    while k < len(order):
        j = k
        while j + 1 < len(order) and v[order[j + 1]] == v[order[k]]:
            j += 1
        for t in range(k, j + 1):
            r[order[t]] = (k + j) / 2 + 1.0
        k = j + 1
    return r

def pearson(a, b):
    if not a:
        return float('nan')
    n = len(a); ma = sum(a) / n; mb = sum(b) / n
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    saa = sum((x - ma) ** 2 for x in a); sbb = sum((y - mb) ** 2 for y in b)
    if saa == 0 or sbb == 0:
        return float('nan')
    return sab / math.sqrt(saa * sbb)

def spearman(a, b, avg):
    f = rank_avg if avg else rank_first
    return pearson(f(a), f(b))

def stream(lines, mode):
    """lines: list of lists of units (strings). returns dict of results."""
    A = Counter(); W = Counter(); units = 0
    for ln in lines:
        units += len(ln)
        for u in ln:
            for x, y in zip(u, u[1:]):
                W[(x, y)] += 1
        for u, v in zip(ln, ln[1:]):
            A[(u[-1], v[0])] += 1
    def marg(T):
        rt = Counter(); ct = Counter()
        for (x, y), c in T.items():
            rt[x] += c; ct[y] += c
        return rt, ct, sum(T.values())
    ra, ca, ta = marg(A); rw, cw, tw = marg(W)
    cells = []
    for key in sorted(A):
        x, y = key
        ea = ra[x] * ca[y] / ta
        ew = rw[x] * cw[y] / tw if tw else 0
        if mode == 'primary':
            if ea < 20 or A[key] == 0 or ew <= 0:
                continue
        else:
            if ea < 20 or ew < 20:
                continue
        cells.append((A[key] / ea, W[key] / ew))
    # cells with no across pair are absent from A; mode 'alt' also only has A keys: add W-only keys
    if mode == 'alt':
        for key in sorted(set(W) - set(A)):
            x, y = key
            ea = ra[x] * ca[y] / ta if ta else 0
            ew = rw[x] * cw[y] / tw
            if ea >= 20 and ew >= 20:
                cells.append((0.0, W[key] / ew))
    a = [c[0] for c in cells]; w = [c[1] for c in cells]
    ties = len(a) - len(set(a)), len(w) - len(set(w))
    return dict(units=units, ncells=len(cells), first=spearman(a, w, False),
                avg=spearman(a, w, True), ties=ties)

def voy(logged):
    out = {'A': [], 'B': []}
    lang = None
    for raw in open(f'{DL}/ivtff/ZL3b-n.txt', encoding='latin-1'):
        raw = raw.rstrip('\n')
        if raw.startswith('#') or not raw.strip():
            continue
        if raw.startswith('<f') and ',' not in raw.split('>')[0]:
            m = re.search(r'\$L=(\w)', raw)
            lang = m.group(1) if m else None
            continue
        m = re.match(r'<([^>]*)>\s*(.*)$', raw)
        if not m:
            continue
        locus, text = m.groups()
        if 'P' not in locus.split(',')[-1] or lang not in out:
            continue
        text = re.sub(r'<![^>]*>', '', text)
        text = re.sub(r'<[^>]*>', '', text)
        text = re.sub(r'@\d+;', '', text)
        text = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', text)
        text = re.sub(r'\{[^}]*\}', '', text) if logged else re.sub(r'[{}]', '', text)
        words = [w for w in re.split(r'[.,]', text) if w]
        words = [w for w in words if '?' not in w]
        if words:
            out[lang].append(words)
    return out

def timm(eight):
    ws = []; lines = []
    for raw in open(TIMM, encoding='utf-8'):
        if raw.startswith('#') or not raw.strip():
            continue
        w = raw.split()
        if eight:
            ws += w
        else:
            lines.append(w)
    if eight:
        lines = [ws[i:i + 8] for i in range(0, len(ws), 8)]
    return lines

def lang(name, tok=False):
    txt = open(f'{DL}/bible/{name}.xml', encoding='utf-8').read()
    ws = []
    for v in re.findall(r'''<seg[^>]*type=["']verse["'][^>]*>(.*?)</seg>''', txt, re.S):
        v = re.sub(r'<[^>]*>', ' ', v).lower()
        ws += re.findall(r'[^\W\d_]+', v)
        if len(ws) >= 30000:
            break
    ws = ws[:30000]
    return [ws[i:i + 8] for i in range(0, len(ws), 8)]

rows = []
def rec(text, loader, mode, res):
    rows.append((text, loader, mode, res['units'], res['ncells'], res['ties'],
                 f"{res['first']:+.4f}", f"{res['avg']:+.4f}"))

ctl = []
# controls first
x = [1, 2, 3, 4]; y = [1, 1, 2, 2]
ctl.append(f'ties x=[1,2,3,4] y=[1,1,2,2]: first-seen {spearman(x,y,False):+.4f} average {spearman(x,y,True):+.4f} (hand value avg 0.8944)')
y2 = [1, 3, 2, 4]
ctl.append(f'no ties y=[1,3,2,4]: first-seen {spearman(x,y2,False):+.4f} average {spearman(x,y2,True):+.4f} (hand value 0.8)')
lat = lang('Latin')
flat = [w for l in lat for w in l]
random.Random(1).shuffle(flat)
shuf = [flat[i:i + 8] for i in range(0, len(flat), 8)]
r = stream(shuf, 'primary')
ctl.append(f'negative control, Latin words shuffled seed 1: units {r["units"]} first {r["first"]:+.4f} average {r["avg"]:+.4f}')
open(f'{OUT}/blind_controls.txt', 'w').write('\n'.join(ctl) + '\n')
print('\n'.join(ctl))

for logged, lname in ((True, 'logged'), (False, 'committed')):
    v = voy(logged)
    for t in 'AB':
        for mode in ('primary', 'alt'):
            rec('Voynich ' + t, lname, mode, stream(v[t], mode))
for mode in ('primary', 'alt'):
    rec('Timm 1-per-line', '-', mode, stream(timm(False), mode))
    rec('Timm 8-word', '-', mode, stream(timm(True), mode))
    for n in ('Latin', 'Italian', 'German', 'Finnish', 'Vietnamese'):
        rec(n, '-', mode, stream(lang(n), mode))

with open(f'{OUT}/blind_values.csv', 'w') as f:
    f.write('text,loader,mode,units,cells,tie_pairs_across_within,rho_first_seen,rho_average\n')
    for r in rows:
        f.write(f'{r[0]},{r[1]},{r[2]},{r[3]},{r[4]},{r[5][0]}/{r[5][1]},{r[6]},{r[7]}\n')
print(open(f'{OUT}/blind_values.csv').read())
