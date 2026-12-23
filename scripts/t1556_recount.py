"""T1556: independent recount of T329 (strip the added margin glyph). Standard library only.
usage: python3 -I -B t1556_recount.py ZL3b-n.txt OUTDIR [option=value ...]
"""
import re, sys, math, random, json, os
from collections import Counter, defaultdict

OPT = dict(alt='first', brace='keep', apos='drop', bad='dropword', gap='split', comma='split',
           ptypes='P', ros='skip', vocab='all', selffix='swap', draws=20000, pdraws=500, pseeds=40,
           scope='pairs', nullkey='para_last', pstart='markonly', flag='eq')
for a in sys.argv[3:]:
    k, v = a.split('=')
    OPT[k] = int(v) if v.isdigit() else v

LOC = re.compile(r'^<(f(?:[0-9]+[rv][0-9]*|' + ('Ros' if OPT['ros'] == 'keep' else 'NoSuchPage') + r'))\.([0-9]+)[^,>]*,([@+*=&/~;-])([A-Z][^>]*)>\s*(.*)$')
HDR = re.compile(r'^<(f(?:[0-9]+[rv][0-9]*|' + ('Ros' if OPT['ros'] == 'keep' else 'NoSuchPage') + r'))>\s+<!(.*)>')
GL = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')


def clean(raw):
    s = raw
    g = '\x00' if OPT['gap'] == 'split' else ''
    s = s.replace('<->', g).replace('<~>', g)
    s = re.sub(r'<[^>]*>', '', s)
    if OPT['alt'] == 'first':
        s = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', s)
    else:
        s = re.sub(r'\[[^:\]]*:([^\]]*)\]', r'\1', s)
    if OPT['brace'] == 'keep':
        s = re.sub(r'\{([^}]*)\}', r'\1', s)
    else:
        s = re.sub(r'\{[^}]*\}', '', s)
    seps = '. \x00' + (',' if OPT['comma'] == 'split' else '')
    if OPT['comma'] != 'split':
        s = s.replace(',', '')
    out = []
    for w in re.split('[' + re.escape(seps) + ']+', s):
        if not w:
            continue
        if OPT['apos'] == 'drop':
            w = w.replace("'", '')
        if not re.fullmatch('[a-z]+', w):
            if OPT['bad'] == 'dropword':
                continue
            w = re.sub('[^a-z]', '', w)
            if not w:
                continue
        out.append(w)
    return out


def load(path):
    """paras[lang] = list of paragraphs; paragraph = list of (words, last_flag)"""
    paras = {'A': [], 'B': []}
    lang = None
    para = None
    cur_para = {}
    for line in open(path, encoding='latin-1'):
        line = line.rstrip('\n')
        if line.startswith('#') or not line.strip():
            continue
        m = HDR.match(line)
        if m:
            mm = re.search(r'\$L=(.)', m.group(2))
            lang = mm.group(1) if mm else None
            para = None
            continue
        m = LOC.match(line)
        if not m:
            continue
        pg, ln, kind, typ, text = m.groups()
        if typ[0] not in OPT['ptypes']:
            para = None
            continue
        if lang not in ('A', 'B'):
            para = None
            continue
        if OPT['pstart'] == 'markonly':
            cur = cur_para.get(lang)
            if '<%>' in text or cur is None:
                cur = []
                paras[lang].append(cur)
                cur_para[lang] = cur
            cur.append([clean(text), kind == '=' or '<$>' in text])
            continue
        if OPT['pstart'] == 'mark':
            start = ('<%>' in text) or kind == '*' or para is None
        elif OPT['pstart'] == 'star':
            start = kind in '*@' or para is None
        else:
            start = ('<%>' in text) or para is None
        if start:
            para = []
            paras[lang].append(para)
        para.append([clean(text), kind == '=' or '<$>' in text])
    return paras


def gl(w):
    return GL.findall(w)


XLOG = [0.0] + [c * math.log2(c) for c in range(1, 5000)]


def mi_from(pairs):
    n = len(pairs)
    cx = Counter(a for a, b in pairs)
    cy = Counter(b for a, b in pairs)
    cxy = Counter(pairs)
    s = 0.0
    for (a, b), c in cxy.items():
        s += c * math.log2(c * n / (cx[a] * cy[b]))
    return s / n


def make_groups(keys):
    d = defaultdict(list)
    for i, k in enumerate(keys):
        d[k].append(i)
    return [v for k, v in sorted(d.items(), key=lambda kv: str(kv[0]))]


def perm_z(firsts, seconds, keys, draws, rng):
    """z of MI vs second element permuted within groups; returns obs, z, mean, sd"""
    n = len(firsts)
    groups = make_groups(keys)
    obs = mi_from(list(zip(firsts, seconds)))
    vals = []
    for _ in range(draws):
        sec = list(seconds)
        for g in groups:
            if len(g) < 2:
                continue
            vs = [seconds[i] for i in g]
            rng.shuffle(vs)
            if OPT['selffix'] == 'swap':
                m = len(g)
                for j in range(m):
                    if vs[j] is seconds[g[j]] or False:
                        pass
                # fix self pairs by index identity: positions where perm index maps to itself
            for j, i in enumerate(g):
                sec[i] = vs[j]
        vals.append(mi_from(list(zip(firsts, sec))))
    mu = sum(vals) / draws
    sd = math.sqrt(sum((v - mu) ** 2 for v in vals) / (draws - 1))
    return obs, (obs - mu) / sd if sd else 0.0, mu, sd


def perm_z_idx(firsts, seconds, keys, draws, rng):
    """same, with a derangement fix: no element keeps its own index (singletons stay)"""
    n = len(firsts)
    groups = make_groups(keys)
    obs = mi_from(list(zip(firsts, seconds)))
    vals = []
    for _ in range(draws):
        sec = list(seconds)
        for g in groups:
            m = len(g)
            if m < 2:
                continue
            idx = list(range(m))
            rng.shuffle(idx)
            if OPT['selffix'] == 'swap':
                for j in range(m):
                    if idx[j] == j:
                        k = (j + 1) % m if idx[(j + 1) % m] != j else (j + 2) % m
                        idx[j], idx[k] = idx[k], idx[j]
            for j in range(m):
                sec[g[j]] = seconds[g[idx[j]]]
        vals.append(mi_from(list(zip(firsts, sec))))
    mu = sum(vals) / draws
    sd = math.sqrt(sum((v - mu) ** 2 for v in vals) / (draws - 1))
    return obs, (obs - mu) / sd if sd else 0.0, mu, sd


def analyze(lang, paras, out):
    # vocabulary of non-initial words
    non = set()
    for p in paras:
        for ws, last in p:
            non.update(ws[1:])
    openings = []   # (pid, last_flag_next, prev_last_glyph, opening word)
    midpairs = []   # (pid, last, prev word, word)
    for pid, p in enumerate(paras):
        for li in range(1, len(p)):
            ws, last = p[li]
            pw = p[li - 1][0]
            if not ws or not pw:
                continue
            openings.append((pid, last, gl(pw[-1])[-1], ws[0]))
        for li in range(len(p)):
            ws, last = p[li]
            for i in range(1, len(ws)):
                midpairs.append((pid, last, ws[i - 1], ws[i]))
    nlines = sum(len(p) for p in paras)
    nopen = sum(len(p) - 1 for p in paras)
    strip = []
    for o in openings:
        w = o[3]
        g = gl(w)
        rem = ''.join(g[1:])
        if w not in non and rem and rem in non:
            strip.append((o, g[0], rem))
    gcount = Counter(s[1] for s in strip)
    print(lang, 'paragraphs', len(paras), 'lines', nlines, 'openings(after first)', nopen,
          'openings with prev words', len(openings), 'stripped', len(strip),
          file=out)
    print(lang, 'stripped glyphs', sorted(gcount.items(), key=lambda kv: (-kv[1], kv[0])), file=out)
    res = dict(lang=lang, paragraphs=len(paras), lines=nlines, openings=nopen, openings_pairs=len(openings),
               stripped=len(strip), glyphs=sorted(gcount.items(), key=lambda kv: (-kv[1], kv[0])))
    fz = perm_z_idx if OPT['selffix'] != 'none' else perm_z
    keys = [(s[0][0], s[0][1]) for s in strip]
    firsts = [s[0][2] for s in strip]
    rng = random.Random(1556)
    secs = [gl(s[2])[0] for s in strip]
    obs, z, mu, sd = fz(firsts, secs, keys, OPT['draws'], rng)
    res['stripped_mi'] = obs; res['z_stripped'] = z
    print(lang, 'stripped MI %.4f bits null %.4f sd %.4f z %.3f' % (obs, mu, sd, z), file=out)
    secs_w = [gl(s[0][3])[0] for s in strip]
    obs, z, mu, sd = fz(firsts, secs_w, keys, OPT['draws'], rng)
    res['z_whole'] = z
    print(lang, 'whole MI %.4f z %.3f' % (obs, z), file=out)
    # controls
    gl_list = []
    for g, c in sorted(gcount.items()):
        gl_list += [g] * c
    pz = []
    negz = []
    for seed in range(OPT['pseeds']):
        r = random.Random(10000 + seed)
        chosen = r.sample(midpairs, len(strip))
        pre = [r.choice(gl_list) for _ in chosen]
        f = [gl(c[2][-1])[-1] for c in chosen]
        k = [(c[0], c[1]) for c in chosen]
        s2 = [gl(c[3])[0] for c in chosen]
        _, z1, _, _ = fz(f, s2, k, OPT['pdraws'], r)
        pz.append(z1)
        if seed < 1:
            _, zw, _, _ = fz(f, pre, k, OPT['pdraws'], r)
            res['planted_whole_z_seed0'] = zw
        # negatives: second word replaced by a random non-initial word of its paragraph
        zs = []
        for ns in range(5):
            r2 = random.Random(20000 + seed * 5 + ns)
            s3 = []
            for c in chosen:
                p = paras[c[0]]
                cand = [w for ws, _ in p for w in ws[1:]]
                s3.append(gl(r2.choice(cand))[0])
            _, zn, _, _ = fz(f, s3, k, OPT['pdraws'], r2)
            zs.append(zn)
        negz.append(zs)
    mean = sum(pz) / len(pz)
    sdp = math.sqrt(sum((x - mean) ** 2 for x in pz) / (len(pz) - 1))
    print(lang, 'planted z mean %.3f sd %.3f min %.2f max %.2f; seed0 %.3f; share >=3 %.3f' % (
        mean, sdp, min(pz), max(pz), pz[0], sum(x >= 3 for x in pz) / len(pz)), file=out)
    allneg = [x for zs in negz for x in zs]
    nneg3 = sum(x >= 3 for x in allneg)
    print(lang, 'negatives n %d >=3: %d; mean %.3f sd %.3f; seed0 five %s' % (
        len(allneg), nneg3, sum(allneg) / len(allneg),
        math.sqrt(sum(x * x for x in allneg) / len(allneg)), [round(x, 2) for x in negz[0]]), file=out)
    res.update(planted_mean=mean, planted_sd=sdp, planted_seed0=pz[0], planted_ge3=sum(x >= 3 for x in pz),
               neg_n=len(allneg), neg_ge3=nneg3, neg_seed0=negz[0])
    return res


def main():
    paras = load(sys.argv[1])
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    out = open(os.path.join(outdir, 'run.txt'), 'w')
    print('options', json.dumps(OPT, sort_keys=True), file=out)
    R = {}
    for lang in 'AB':
        R[lang] = analyze(lang, paras[lang], out)
        out.flush()
    zc = (R['A']['z_stripped'] + R['B']['z_stripped']) / math.sqrt(2)
    print('combined z %.3f' % zc, file=out)
    json.dump(R, open(os.path.join(outdir, 'res.json'), 'w'), indent=1, sort_keys=True)
    out.close()


main()
