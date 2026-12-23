"""T1110: independent recount of T788's v101 d-form test. Standard library only.
usage: t1110_recount.py DATA_DIR TABLES_JSON OUTDIR STAGE [variant flags]
stages: parse | run
"""
import sys, re, json, math, random, collections, hashlib

data_dir, tables_json, outdir, stage = sys.argv[1:5]
flags = set(sys.argv[5:])
GC = json.load(open(tables_json))['GC']
QORDER = 'ABCDEFGHIJKLMNOQST'
HALF = {q: i % 2 for i, q in enumerate(QORDER)}
UNITS = ['cth', 'ckh', 'cph', 'cfh', 'ch', 'sh']


def eva_glyphs(s):
    out, i = [], 0
    while i < len(s):
        for u in UNITS:
            if s.startswith(u, i):
                out.append(u); i += len(u); break
        else:
            out.append(s[i]); i += 1
    return out


def parse():
    page_q, rows = {}, []
    page = None
    loci_counts = collections.Counter()
    notes = collections.Counter()
    for raw in open(data_dir + '/GC2a-n.txt', encoding='latin-1'):
        raw = raw.rstrip('\n')
        if raw.startswith('#'):
            continue
        m = re.match(r'<(f[A-Za-z0-9]+)>\s*<!(.*)>', raw)
        if m:
            page = m.group(1)
            q = re.search(r'\$Q=(\w)', m.group(2))
            page_q[page] = q.group(1) if q else None
            continue
        m = re.match(r'<(f[A-Za-z0-9]+)\.([0-9]+)([a-z]?),([^>]*)>\s*(.*)$', raw)
        if not m:
            continue
        pg, ln, sfx, code, text = m.groups()
        if len(code) < 2 or code[1] != 'P':
            continue
        lid = pg + '.' + ln + sfx
        pstart = (code[0] in '@*') if 'markerstart' in flags else text.startswith('<%>')
        for k in re.findall(r"<[^>]*>|\[[^\]]*\]|\{[^}]*\}|'", text):
            notes[k if k in ('<%>', '<$>') else k[:1]] += 1
        text = re.sub(r'<[%$]>', '', text)
        text = text.replace('<->', '.')
        text = re.sub(r'@\d+;', '?', text)  # high-ascii code: unreadable glyph
        words = [w for w in re.split(r'[.,\s]+', text) if w]
        rows.append((pg, page_q.get(pg), lid, pstart, words))
        for w in words:
            for ch in w:
                if ch in '678':
                    loci_counts[ch] += 1
    return rows, loci_counts, notes


def tokens(rows):
    """returns list of dict tokens after dedupe, before stratum dropping"""
    single = 'single' in flags       # variant: previous/next by single EVA letters
    readable_pos = 'readpos' in flags
    out = []
    ntok_raw = 0
    for pg, q, lid, pstart, words in rows:
        ev = []
        for w in words:
            e = []
            ok = True
            for ch in w:
                v = GC.get(ch)
                if v is None or v == '?':
                    ok = False; break
                e.append(v)
            ev.append((w, ok, ''.join(e) if ok else None))
        if readable_pos:
            idx = [i for i, x in enumerate(ev) if x[1]]
        nw = len(ev)
        keep = {}
        for i, (w, ok, e) in enumerate(ev):
            if not ok:
                continue
            # positions of d in the v101 word mapped to EVA string
            # build EVA string with a map from v101 char index to eva offset
            offs, s = [], ''
            for ch in w:
                offs.append(len(s)); s += GC[ch]
            g = list(s) if single else eva_glyphs(s)
            # glyph start offsets
            starts, p = [], 0
            for x in g:
                starts.append(p); p += len(x)
            for ci, ch in enumerate(w):
                if ch not in '678':
                    continue
                ntok_raw += 1
                gi = starts.index(offs[ci])
                prev = g[gi - 1] if gi > 0 else '<'
                nxt = g[gi + 1] if gi + 1 < len(g) else '>'
                if readable_pos:
                    j = idx.index(i)
                    pos = 'F' if j == 0 else ('L' if j == len(idx) - 1 else 'M')
                else:
                    pos = 'F' if i == 0 else ('L' if i == nw - 1 else 'M')
                key = (e, lid, prev, nxt)
                keep[key] = dict(page=pg, q=q, type=e, line=lid, prev=prev, next=nxt, pos=pos,
                                 ps=pstart, minor=1 if ch in '67' else 0, form=ch)
        out.extend(keep.values())
    return out, ntok_raw


def strata(toks):
    st = collections.defaultdict(list)
    for t in toks:
        st[(t['page'], t['prev'], t['next'], t['pos'], t['ps'])].append(t)
    kept = {}
    drop = 'dropinv' in flags
    for k, v in st.items():
        if len({t['type'] for t in v}) < 2:
            continue
        if drop and len({t['minor'] for t in v}) < 2:
            continue
        kept[k] = v
    return kept


def build():
    rows, loci_counts, notes = parse()
    toks, nraw = tokens(rows)
    kept = strata(toks)
    ktoks = [t for v in kept.values() for t in v]
    cnt = collections.defaultdict(lambda: [0, 0])
    for t in ktoks:
        h = HALF.get(t['q'])
        if h is None:
            continue
        cnt[t['type']][h] += 1
    elig = sorted(w for w, c in cnt.items() if c[0] >= 3 and c[1] >= 3)
    info = dict(loci_counts=dict(loci_counts), markup_seen=dict(notes), tokens_raw=nraw,
                tokens_after_dedupe=len(toks), strata_all=len({(t['page'], t['prev'], t['next'], t['pos'], t['ps']) for t in toks}),
                strata_kept=len(kept), tokens_kept=len(ktoks),
                minority_kept=sum(t['minor'] for t in ktoks),
                share_kept=sum(t['minor'] for t in ktoks) / len(ktoks),
                n_types_elig=len(elig),
                tokens_in_elig=sum(1 for t in ktoks if t['type'] in set(elig)),
                no_half_tokens=sum(1 for t in ktoks if HALF.get(t['q']) is None),
                quires={q: sum(1 for t in ktoks if t['q'] == q) for q in sorted({t['q'] for t in ktoks if t['q']})})
    return kept, elig, info


def moments(kept, elig):
    """per (type, half): list of (stratum idx, m, n, k); exact E, var."""
    E = collections.defaultdict(float); V = collections.defaultdict(float); O = collections.defaultdict(float)
    es = set(elig)
    cells = collections.defaultdict(list)
    for si, (k_, v) in enumerate(kept.items()):
        n = len(v); k = sum(t['minor'] for t in v)
        p = k / n
        ms = collections.Counter(); os_ = collections.Counter()
        for t in v:
            if t['type'] in es and HALF.get(t['q']) is not None:
                c = (t['type'], HALF[t['q']])
                ms[c] += 1; os_[c] += t['minor']
        for c, m in ms.items():
            E[c] += m * p
            V[c] += m * p * (1 - p) * (n - m) / (n - 1)
            O[c] += os_[c]
            cells[c].append((si, m, n, k))
    return E, V, O, cells


def zscores(elig, E, V, O):
    za, zb = [], []
    for w in elig:
        z = []
        for h in (0, 1):
            c = (w, h)
            sd = math.sqrt(V[c]) if V[c] > 1e-12 else 0.0
            z.append((O[c] - E[c]) / sd if sd > 0 else 0.0)
        za.append(z[0]); zb.append(z[1])
    return za, zb


def pearson(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    return sxy / math.sqrt(sxx * syy)


def exact_var_S(kept, elig):
    """exact Var(S): halves independent, so Var S = sum_{w,w'} CovA_ww' CovB_ww' / (sdA sdA' sdB sdB')."""
    es = {w: i for i, w in enumerate(elig)}
    E, V, O, cells = moments(kept, elig)
    sd = {c: (math.sqrt(V[c]) if V[c] > 1e-12 else 0.0) for c in V}
    covs = []
    vals = list(kept.values())
    for h in (0, 1):
        cov = collections.defaultdict(float)
        for si, v in enumerate(vals):
            n = len(v); k = sum(t['minor'] for t in v); p = k / n
            if k == 0 or k == n:
                continue
            ms = collections.Counter(t['type'] for t in v if t['type'] in es and HALF.get(t['q']) == h)
            items = list(ms.items())
            for a in range(len(items)):
                wa, ma = items[a]
                cov[(wa, wa)] += ma * p * (1 - p) * (n - ma) / (n - 1)
                for b in range(a + 1, len(items)):
                    wb, mb = items[b]
                    c = -ma * mb * p * (1 - p) / (n - 1)
                    cov[(wa, wb)] += c; cov[(wb, wa)] += c
        covs.append(cov)
    tot = 0.0
    for (wa, wb), ca in covs[0].items():
        cb = covs[1].get((wa, wb), 0.0)
        s = sd.get((wa, 0), 0) * sd.get((wb, 0), 0) * sd.get((wa, 1), 0) * sd.get((wb, 1), 0)
        if s > 0:
            tot += ca * cb / s
    return tot


if stage == 'parse':
    kept, elig, info = build()
    json.dump(info, open(outdir + '/counts_%s.json' % ('_'.join(sorted(flags)) or 'default'), 'w'), indent=1, sort_keys=True)
    json.dump(elig, open(outdir + '/types_%s.json' % ('_'.join(sorted(flags)) or 'default'), 'w'))
    print(json.dumps(info, indent=1, sort_keys=True))
    sys.exit()

# ---------------- score and gate ----------------
import bisect
kept, elig, info = build()
tag = '_'.join(sorted(flags)) or 'default'
NDRAW = 40000
vals = list(kept.values())
cellid = {}
for w in elig:
    for h in (0, 1):
        cellid[(w, h)] = len(cellid)
NC = len(cellid)
pairs = [(cellid[(w, 0)], cellid[(w, 1)]) for w in elig]
# token -> (stratum, cell or None, minor, type)
TOK = []
for si, v in enumerate(vals):
    TOK.append([(cellid.get((t['type'], HALF.get(t['q']))), t['minor'], t['type']) for t in v])


def stats_of(labels):
    """labels: list per stratum of 0/1 lists -> (Evar, sd, Ovar) over varied strata, per cell."""
    Ev = [0.0] * NC; Vv = [0.0] * NC; Ov = [0.0] * NC
    vstr = []
    for si, lab in enumerate(labels):
        n = len(lab); k = sum(lab)
        if not (0 < k < n):
            continue
        p = k / n
        ms = collections.Counter(); os_ = collections.Counter()
        cl = []
        for (c, _, _), y in zip(TOK[si], lab):
            cl.append(c)
            if c is not None:
                ms[c] += 1; os_[c] += y
        for c, m in ms.items():
            Ev[c] += m * p
            Vv[c] += m * p * (1 - p) * (n - m) / (n - 1)
            Ov[c] += os_[c]
        vstr.append((n, k, cl))
    sd = [math.sqrt(x) if x > 1e-12 else 0.0 for x in Vv]
    return Ev, sd, Ov, vstr


def S_of(X, Ev, sd):
    s = 0.0
    for a, b in pairs:
        if sd[a] > 0 and sd[b] > 0:
            s += (X[a] - Ev[a]) / sd[a] * (X[b] - Ev[b]) / sd[b]
    return s


def shuffle_X(vstr, rng, NC=NC):
    X = [0] * NC
    for n, k, cl in vstr:
        for j in rng.sample(range(n), k):
            c = cl[j]
            if c is not None:
                X[c] += 1
    return X


real_labels = [[m for (_, m, _) in tk] for tk in TOK]
Ev, sd, Ov, vstr = stats_of(real_labels)

if stage == 'score':
    E, V, O, cells = moments(kept, elig)
    za, zb = zscores(elig, E, V, O)
    S_full = sum(a * b for a, b in zip(za, zb))
    r117 = pearson(za, zb)
    both = [i for i, w in enumerate(elig) if V[(w, 0)] > 1e-12 and V[(w, 1)] > 1e-12]
    r107 = pearson([za[i] for i in both], [zb[i] for i in both])
    exact_sd = math.sqrt(exact_var_S(kept, elig))
    S = S_of(Ov, Ev, sd)
    rng = random.Random(1110)
    nulls = []
    mom = [[0.0, 0.0] for _ in range(NC)]
    for d in range(NDRAW):
        X = shuffle_X(vstr, rng)
        nulls.append(S_of(X, Ev, sd))
        for i, x in enumerate(X):
            mom[i][0] += x; mom[i][1] += x * x
    mean_null = sum(nulls) / NDRAW
    sd_null = math.sqrt(sum((x - mean_null) ** 2 for x in nulls) / (NDRAW - 1))
    p_val = (1 + sum(1 for x in nulls if x >= S - 1e-9)) / (NDRAW + 1)
    ns = sorted(nulls)
    wm = wv = 0.0; zm2 = []; zv2 = []
    for i in range(NC):
        exv = sd[i] ** 2
        if exv > 0:
            mu = mom[i][0] / NDRAW; var = mom[i][1] / NDRAW - mu * mu
            zm = (mu - Ev[i]) / math.sqrt(exv / NDRAW); zm2.append(zm * zm)
            zvv = (var - exv) / (exv * math.sqrt(2.0 / NDRAW)); zv2.append(zvv * zvv)
            wm = max(wm, abs(zm)); wv = max(wv, abs(zvv))
    res = dict(tag=tag, info=info, S=S, S_full=S_full, r_all117=r117, r_both107=r107, n_both=len(both),
               exact_mean=0.0, exact_sd=exact_sd, mc_mean=mean_null, mc_sd=sd_null, p=p_val,
               q95=ns[int(0.95 * NDRAW)], ndraw=NDRAW, worst_cell_mean_z=wm, worst_cell_var_z=wv, n_cells_checked=len(zm2), mean_z2_mean=sum(zm2)/len(zm2), mean_z2_var=sum(zv2)/len(zv2),
               normal_p=0.5 * math.erfc((S / exact_sd) / math.sqrt(2)))
    json.dump(res, open(outdir + '/score_%s.json' % tag, 'w'), indent=1, sort_keys=True)
    json.dump(sorted(nulls), open('/tmp/t1110_nulls_%s.json' % tag, 'w'))
    print(json.dumps(res, indent=1, sort_keys=True))
    sys.exit()

# stage 'gate': args after flags are not used; use env-free positional via flags 'arm=..', 'shard=..'
opts = dict(f.split('=') for f in flags if '=' in f)
arm = opts['arm']; shard = int(opts.get('shard', 0)); runs = int(opts.get('runs', 200)); M = int(opts.get('M', 1000))
sdp = 0.5 if arm.endswith('pref') else 0.0
g = random.Random(11101 + 100 * shard + (7 if arm.endswith('none') else 0) + (1000 if arm.startswith('bern') else 0))
types = sorted({t['type'] for v in vals for t in v})
shares = [sum(l) / len(l) for l in real_labels]
called = 0
if arm.startswith('cond'):
    thr = json.load(open('/tmp/t1110_nulls_single.json'))
for run in range(runs):
    u = {w: g.gauss(0, sdp) for w in types}
    labels = []
    for si, lab in enumerate(real_labels):
        n = len(lab); k = sum(lab)
        if not (0 < k < n):
            labels.append(lab); continue
        if arm.startswith('cond'):
            wt = [math.exp(u[t[2]]) for t in TOK[si]]
            idxs = list(range(n)); chosen = set()
            for _ in range(k):
                tot = sum(wt[j] for j in idxs); x = g.random() * tot; acc = 0.0
                for pos, j in enumerate(idxs):
                    acc += wt[j]
                    if acc >= x:
                        break
                chosen.add(idxs.pop(pos))
            labels.append([1 if j in chosen else 0 for j in range(n)])
        else:
            pc = min(max(k / n, 1e-3), 1 - 1e-3)
            lg = math.log(pc / (1 - pc))
            labels.append([1 if g.random() < 1 / (1 + math.exp(-(lg + u[t[2]]))) else 0 for t in TOK[si]])
    Er, sdr, Or, vs = stats_of(labels)
    s = S_of(Or, Er, sdr)
    if arm.startswith('cond'):
        p = (1 + len(thr) - bisect.bisect_left(thr, s - 1e-9)) / (len(thr) + 1)
    else:
        ge = sum(1 for _ in range(M) if S_of(shuffle_X(vs, g), Er, sdr) >= s - 1e-9)
        p = (1 + ge) / (M + 1)
    called += p <= 0.05
res = dict(arm=arm, shard=shard, runs=runs, M=M, called=called)
json.dump(res, open(outdir + '/gate_%s_%d.json' % (arm, shard), 'w'))
print(res)
