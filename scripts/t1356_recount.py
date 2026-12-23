import sys, re, random, csv, os

# usage: t1356_recount.py DL_IVTFF_DIR OUTDIR TAG COMMA(split|drop|code) DRAWS [SEED]
# COMMA=code: conventions read from the reviewed script after the blind counts were saved
D, OUT, TAG, COMMA, DRAWS = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
SEED = int(sys.argv[6]) if len(sys.argv) > 6 else 1356
CODE = COMMA == 'code'
os.makedirs(OUT, exist_ok=True)

LOC = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
HDR = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")

def load_code(path):
    pages, order = {}, []
    for raw in open(path, encoding='utf-8'):
        h = HDR.match(raw)
        if h:
            pages[h[1]] = {'attrs': dict(re.findall(r'\$(\w)=(\w+)', h[2])), 'lines': {}}
            order.append(h[1])
            continue
        m = LOC.match(raw)
        if m:
            pages.setdefault(m[1], {'attrs': {}, 'lines': {}})
            if m[1] not in order: order.append(m[1])
            pages[m[1]]['lines'][int(m[2])] = m[4]
    return pages, order

def words_code(t):
    t = re.sub(r'<[^>]*>', lambda x: '.' if x[0] == '<->' else '', t)
    t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', t)
    out = []
    for p in re.split(r'[.,]', t):
        if not p:
            continue
        c = re.sub(r'\{([^}]*)\}', r'\1', p)
        if re.fullmatch(r'[a-z]+', c):
            out.append(c)
    return out

def load(path):
    if CODE:
        return load_code(path)
    pages, order, cur = {}, [], None
    for raw in open(path, encoding='latin-1'):
        raw = raw.rstrip('\n')
        if not raw or raw[0] == '#':
            continue
        m = re.match(r'<(f[^.>]*)>\s+<!(.*)>\s*$', raw)
        if m:
            cur = m.group(1)
            attrs = dict(re.findall(r'\$(\w)=(\S+)', m.group(2)))
            pages[cur] = {'attrs': attrs, 'lines': {}}
            order.append(cur)
            continue
        m = re.match(r'<([^,>]+),[^>]*>\s*(.*)$', raw)
        if m and cur:
            pages[cur]['lines'][m.group(1)] = m.group(2)
    return pages, order

def words(t):
    if CODE:
        return words_code(t)
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = t.replace('{', '').replace('}', '').replace("'", '')
    if COMMA == 'split':
        t = t.replace(',', '.')
    else:
        t = t.replace(',', '')
    return [w for w in t.split('.') if w != '']

zl, zo = load(os.path.join(D, 'ZL3b-n.txt'))
it, io = load(os.path.join(D, 'IT2a-n.txt'))

pagerows = []
nl = {'compared': 0, 'equal': 0}
for pg in zo:
    if pg not in it:
        continue
    n = d = 0
    for loc, zt in zl[pg]['lines'].items():
        if loc not in it[pg]['lines']:
            continue
        a, b = words(zt), words(it[pg]['lines'][loc])
        nl['compared'] += 1
        if len(a) != len(b):
            continue
        nl['equal'] += 1
        n += len(a)
        d += sum(1 for x, y in zip(a, b) if x != y)
    a = zl[pg]['attrs']
    if n or not CODE:
        pagerows.append((pg, a.get('H', '?'), a.get('I', '?'), n, d))

def chi(groups):
    N = sum(g[0] for g in groups); D_ = sum(g[1] for g in groups)
    c = 0.0
    for n, d in groups:
        for o, tot in ((d, D_), (n - d, N - D_)):
            e = n * tot / N
            if e:
                c += (o - e) ** 2 / e
    return c

def test(name, keys, sel):
    if CODE:
        keys = sorted({sel(h, s) for p, h, s, n, d in pagerows})
    rows = [(p, sel(h, s), n, d) for p, h, s, n, d in pagerows if sel(h, s) in keys]
    def agg(labels):
        acc = {k: [0, 0] for k in keys}
        for (p, _, n, d), l in zip(rows, labels):
            acc[l][0] += n; acc[l][1] += d
        return [acc[k] for k in keys]
    lab = [r[1] for r in rows]
    obs = agg(lab)
    c0 = chi(obs)
    rng = random.Random(SEED)
    ge = 0
    for _ in range(DRAWS):
        l = lab[:]
        rng.shuffle(l)
        if chi(agg(l)) >= c0 - 1e-9:
            ge += 1
    return keys, obs, c0, (1 + ge) / (DRAWS + 1), len(rows)

res = {}
res['hand'] = test('hand', list('12345'), lambda h, s: h)
res['section'] = test('section', list('BCHPST'), lambda h, s: s)

with open(os.path.join(OUT, f'{TAG}_groups.csv'), 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['test', 'group', 'pages', 'words', 'differ', 'share_pct'])
    for t, (keys, obs, c0, p, npg) in res.items():
        sel = (lambda h, s: h) if t == 'hand' else (lambda h, s: s)
        for k, (n, d) in zip(keys, obs):
            if CODE and n < 300:
                w.writerow([t, k, 'unlisted(n<300)', n, d, f'{100*d/n:.1f}' if n else ''])
                continue
            pc = sum(1 for r in pagerows if sel(r[1], r[2]) == k)
            w.writerow([t, k, pc, n, d, f'{100*d/n:.1f}'])
    for t, (keys, obs, c0, p, npg) in res.items():
        w.writerow([t, 'chi2', npg, '', '', f'{c0:.4f}'])
        w.writerow([t, 'p', DRAWS, '', '', f'{p:.6f}'])
with open(os.path.join(OUT, f'{TAG}_summary.txt'), 'w') as f:
    f.write(f"lines compared {nl['compared']} equal {nl['equal']}\n")
    f.write(f"pages {len(pagerows)}\n")
print(open(os.path.join(OUT, f'{TAG}_summary.txt')).read())
print(open(os.path.join(OUT, f'{TAG}_groups.csv')).read())
