"""T1392: independent recount of T160/T161 (recipe paragraph openings and closings).
usage: python3 -I -B t1392_recount.py MODE ZL3B_FILE APICIUS_DIR OUTDIR   (MODE: counts | full)
"""
import sys, re, math, random, csv, os
from collections import Counter

PAGE = re.compile(r'^<(f[0-9a-z]+)>\s+<!(.*)>')
LOCUS = re.compile(r'^<(f[0-9a-z]+)\.([^,>]+),([^>]*)>\s*(.*)$')


def voy_paragraphs(path, braces_kept=False, comma_breaks=True, drop_q=False):
    paras, orphans = [], 0
    page_ok = False
    cur = None
    for line in open(path, encoding='utf-8', errors='replace'):
        line = line.rstrip('\n')
        m = PAGE.match(line)
        if m:
            ctx = m.group(2)
            page_ok = ('$I=S' in ctx.split()) and ('$L=B' in ctx.split())
            cur = None
            continue
        if line.startswith('#'):
            continue
        m = LOCUS.match(line)
        if not m or not page_ok:
            continue
        t = m.group(4)
        t = t.replace('<%>', '\x01').replace('<$>', '\x02')
        t = t.replace('<->', '.').replace('<~>', '.')
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\[([^\]:]*)(?::[^\]]*)*\]', r'\1', t)
        t = re.sub(r'\{[^}]*\}', (lambda mo: mo.group(0)[1:-1]) if braces_kept else '', t)
        t = t.replace(',', '.' if comma_breaks else '')
        for piece in re.split('(\x01|\x02)', t):
            if piece == '\x01':
                if cur:
                    paras.append(cur)
                cur = []
            elif piece == '\x02':
                if cur:
                    paras.append(cur)
                cur = None
            else:
                ws = [w for w in piece.split('.') if w.strip()]
                if drop_q:
                    ws = [w for w in ws if '?' not in w]
                if cur is None:
                    orphans += len(ws)
                else:
                    cur.extend(ws)
        # a paragraph still open continues on the next locus
    if cur:
        paras.append(cur)
    return [p for p in paras if p], orphans


def apicius_paragraphs(d, variant='A1'):
    paras = []
    for i in range(1, 6):
        s = open(os.path.join(d, 'apicius%d.shtml' % i), encoding='utf-8', errors='replace').read()
        for blk in re.findall(r'<p[^>]*>(.*?)</p>', s, flags=re.S | re.I):
            if '<b>' in blk.lower() and variant != 'A3':
                continue
            txt = re.sub(r'<[^>]*>', ' ', blk).strip()
            txt = re.sub(r'^\d+\.\s*', '', txt)
            letters = re.sub(r'[^A-Za-z]', '', txt)
            if not letters:
                continue
            if variant != 'A2' and letters.isupper():
                continue
            ws = re.findall(r'[a-z]+', txt.lower())
            if ws:
                paras.append(ws)
    return paras


def drop_tall(w):
    return w.replace('p', '').replace('f', '')


def edge_words(paras, which, drop=False):
    out = []
    for p in paras:
        w = p[0] if which == 'first' else p[-1]
        out.append(drop_tall(w) if drop else w)
    return out


def shared_count(words):
    c = Counter(w for w in words if w)
    return sum(1 for w in words if w and c[w] >= 2)


def exact_mean(paras, drop=False):
    n = len(paras)
    ent = {}
    for j, p in enumerate(paras):
        ws = [drop_tall(w) for w in p] if drop else p
        L = len(p)
        for w, k in Counter(ws).items():
            if w:
                ent.setdefault(w, []).append((j, k / L))
    tot = 0.0
    for w, lst in ent.items():
        for (i, qi) in lst:
            prod = 1.0
            for (j, qj) in lst:
                if j != i:
                    prod *= (1 - qj)
            tot += qi * (1 - prod)
    return tot / n


def mc(paras, which, drop, draws, seed):
    rng = random.Random(seed)
    lens = [len(p) for p in paras]
    ws = [[drop_tall(w) for w in p] if drop else p for p in paras]
    counts = []
    for _ in range(draws):
        drawn = [ws[i][rng.randrange(lens[i])] for i in range(len(ws))]
        counts.append(shared_count(drawn))
    return counts


def top(words, k=4):
    return Counter(words).most_common(k)


def pairs(paras, which):
    return [' '.join(p[:2]) if which == 'first' else ' '.join(p[-2:]) for p in paras if len(p) >= 2]



def apicius_rev(d):
    """Reviewed-code convention, adopted after the counts file was written: blocks run to the next <p;
    skip blocks opening with a roman numeral or digit and a point; at least 6 words."""
    out = []
    for i in range(1, 6):
        s = open(os.path.join(d, 'apicius%d.shtml' % i), encoding='utf-8', errors='replace').read()
        for blk in re.findall(r'<p[^>]*>(.*?)(?=<p|</body)', s, flags=re.S | re.I):
            t = re.sub(r'<[^>]*>', ' ', blk).strip()
            if re.match(r'^([IVXL]+|\d+)\.', t):
                continue
            w = re.findall(r'[a-z]+', t.lower())
            if len(w) >= 6:
                out.append(w)
    return out


def pool(paras, interior):
    return [p[1:-1] if interior else p for p in paras]


def exact_mean_pool(pools, drop):
    ent = {}
    for j, ws in enumerate(pools):
        L = len(ws)
        for w, k in Counter([strip_lead(x) if drop else x for x in ws]).items():
            if w:
                ent.setdefault(w, []).append((j, k / L))
    tot = 0.0
    for lst in ent.values():
        for (i, qi) in lst:
            prod = 1.0
            for (j, qj) in lst:
                if j != i:
                    prod *= (1 - qj)
            tot += qi * (1 - prod)
    return tot / len(pools)


def strip_lead(w):
    return w[1:] if w and w[0] in 'tkpf' else w


def mc_pool(pools, drop, draws, seed):
    rng = random.Random(seed)
    lens = [len(p) for p in pools]
    ws = [[strip_lead(x) if drop else x for x in p] for p in pools]
    res = []
    for _ in range(draws):
        res.append(shared_count([ws[i][rng.randrange(lens[i])] for i in range(len(ws))]))
    return res


def p_check(h_t, n_t, p_t, draws_own, p_own, h_own):
    edge = lambda p: p in (0.0, 1.0) or abs(p - 1.0 / (draws_own + 1)) < 1e-12 or abs(p - 1.0 / (n_t + 1)) < 1e-12
    if edge(p_t) or edge(p_own) or h_own == 0 or h_own == draws_own:
        pbar = (h_t + h_own + 1) / (n_t + draws_own + 2)
        se_t = math.sqrt(pbar * (1 - pbar) / n_t); se_o = math.sqrt(pbar * (1 - pbar) / draws_own)
        mode = 'pooled'
    else:
        se_o = math.sqrt(p_own * (1 - p_own) / draws_own); se_t = se_o * math.sqrt(draws_own / n_t)
        mode = 'binomial'
    tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.0005
    return tol, mode


def edge_words2(paras, pos, drop=False):
    return [strip_lead(p[pos]) if drop else p[pos] for p in paras]


def run_full(zl, adir, out, draws=20000):
    ap = [p for p in apicius_rev(adir) if len(p) >= 3]
    ap_all = apicius_rev(adir)
    vp, _ = voy_paragraphs(zl, False, True, True)
    vp = [p for p in vp if len(p) >= 3]
    W = 'results/t156_161.md'
    tgt = {  # key: (file:line, paragraphs, logged share count, printed null mean, printed p, text)
        ('T160', 'apicius'): (W + ':51', 170, 91, 0.407, 0.005),
        ('T160', 'voynich'): (W + ':52', 285, 69, 0.406, 1.000),
        ('T160', 'voynich_dropped'): (W + ':53', 285, 97, 0.406, 0.970),
        ('T161', 'apicius'): (W + ':59', 170, 99, 0.407, 0.005),
        ('T161', 'voynich'): (W + ':60', 285, 95, 0.406, 0.975),
    }
    checks, own_rows = [], []
    def add(name, where, target, own, tol, ok, note=''):
        checks.append([name, where, target, own, tol, 'pass' if ok else 'FAIL', note])
    # counts
    for (tid, key), (where, n, k, nm, pt) in tgt.items():
        paras = ap if key == 'apicius' else vp
        pos = 0 if tid == 'T160' else -1
        drop = key == 'voynich_dropped'
        words = edge_words2(paras, pos, drop)
        own_k = shared_count(words)
        add('%s %s paragraphs' % (tid, key), where, n, len(paras), 'exact', len(paras) == n)
        add('%s %s shared count' % (tid, key), where, k, own_k, 'exact', own_k == k)
        add('%s %s share printed' % (tid, key), where, '%.1f%%' % (100 * k / n), '%.1f%%' % (100 * own_k / len(paras)), 'exact', '%.1f%%' % (100 * k / n) == '%.1f%%' % (100 * own_k / len(paras)))
    # commonest words
    for label, paras, pos, tgt_list, where in (
        ('Apicius first', ap_all, 0, [('piper', 11), ('accipies', 10), ('adicies', 6)], W + ':62'),
        ('Apicius last', ap_all, -1, [('inferes', 50), ('apicii', 5), ('liquamen', 5)], W + ':62'),
        ('Voynich first', vp, 0, [('tchedy', 6), ('pol', 5), ('polaiin', 5), ('pchedal', 4)], W + ':63'),
        ('Voynich last', vp, -1, [('chedy', 7), ('cheody', 5), ('aiin', 4), ('qokeey', 4)], W + ':63')):
        own = Counter(p[pos] for p in paras).most_common(len(tgt_list))
        add('commonest ' + label, where, str(tgt_list), str(own), 'exact', own == tgt_list)
    # nulls and p
    spec = [('T160', 'apicius', ap, 0, False), ('T160', 'voynich', vp, 0, False), ('T160', 'voynich_dropped', vp, 0, True),
            ('T161', 'apicius', ap, -1, False), ('T161', 'voynich', vp, -1, False)]
    for conv, interior, null_drop in (('reviewed: interior positions, null not stripped', True, False),
                                      ('plan: all positions, null stripped as the real row', False, True)):
        for idx, (tid, key, paras, pos, drop) in enumerate(spec):
            where, n, k, nm, pt = tgt[(tid, key)]
            pools = pool(paras, interior)
            nd = drop and null_drop
            draws_l = mc_pool(pools, nd, draws, 1392 + idx)
            mean_draw = sum(draws_l) / draws / len(paras)
            sd = math.sqrt(sum((x - sum(draws_l) / draws) ** 2 for x in draws_l) / (draws - 1)) / len(paras)
            ex = exact_mean_pool(pools, nd)
            se_t = sd / math.sqrt(200)
            tol = 4 * se_t + 0.0005
            own_k = shared_count(edge_words2(paras, pos, drop))
            h = sum(1 for x in draws_l if x >= own_k)
            p_own = (1 + h) / (draws + 1)
            h_t = round(pt * 201) - 1
            ptol, pmode = p_check(h_t, 200, pt, draws, p_own, h)
            ok_m = abs(ex - nm) <= tol + 0.0
            if pmode == 'pooled' and interior:
                r_t = (h_t) / 200.0; r_o = h / draws
                pb = (h_t + h + 1) / (200 + draws + 2)
                tol_r = 4 * math.sqrt(pb * (1 - pb) / 200 + pb * (1 - pb) / draws) + 0.0005
                add('%s %s hit rate h/n (post hoc, not deciding)' % (tid, key), where, '%d/200' % h_t, '%d/%d' % (h, draws), 'pooled %.4f' % tol_r, abs(r_t - r_o) <= tol_r, 'plan p compares (1+h)/(n+1); floors differ with draws')
            ok_p = abs(pt - p_own) <= ptol
            tag = conv.split(':')[0]
            add('%s %s null mean [%s]' % (tid, key, tag), where, nm, '%.4f (draws %.4f)' % (ex, mean_draw), '4*SE_t+0.0005 = %.4f' % tol, ok_m)
            add('%s %s p [%s]' % (tid, key, tag), where, pt, '%.5f (h=%d of %d)' % (p_own, h, draws), '%s %.4f' % (pmode, ptol), ok_p)
            add('%s %s call [%s]' % (tid, key, tag), where, 'pass' if pt < 0.01 else 'no formula', 'pass' if p_own < 0.01 else 'no formula', 'p<0.01', (pt < 0.01) == (p_own < 0.01))
            own_rows.append([tag, tid, key, len(paras), own_k, '%.6f' % (own_k / len(paras)), '%.6f' % ex, '%.6f' % mean_draw, '%.6f' % sd, h, '%.6f' % p_own])
    with open(os.path.join(out, 'checks.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['check', 'where', 'target', 'own', 'tolerance', 'result', 'note'])
        w.writerows(checks)
    with open(os.path.join(out, 'own_values.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['null_convention', 'task', 'row', 'paragraphs', 'shared', 'share', 'exact_null_mean', 'draw_null_mean', 'sd_one_draw', 'hits', 'p'])
        w.writerows(own_rows)
    # word-pair extras (descriptive)
    ex = []
    for label, paras in (('apicius', ap), ('voynich', vp)):
        for pos in ('first', 'last'):
            prs = pairs(paras, pos)
            c = Counter(prs)
            ex.append([label, pos, len(prs), sum(1 for x in prs if c[x] > 1), str(c.most_common(3))])
    with open(os.path.join(out, 'pairs_extra.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['text', 'edge', 'paragraphs', 'paragraphs_with_shared_pair', 'top3'])
        w.writerows(ex)
    for c in checks:
        print(c[5], c[0], '| target', c[2], '| own', c[3], '|', c[4])


def main():
    mode, zl, adir, out = sys.argv[1:5]
    os.makedirs(out, exist_ok=True)
    if mode == 'full':
        run_full(zl, adir, out)
        return
    counts_mode(zl, adir, out)


def counts_mode(zl, adir, out):
    rows = []
    print('== Apicius variants')
    for v in ('A1', 'A2', 'A3'):
        ap = apicius_paragraphs(adir, v)
        f = edge_words(ap, 'first'); l = edge_words(ap, 'last')
        print(v, len(ap), shared_count(f), shared_count(l), top(f, 3), top(l, 3))
        rows.append(['apicius', v, len(ap), shared_count(f), '', shared_count(l), str(top(f, 4)), str(top(l, 4))])
    print('== Voynich variants')
    for bk in (False, True):
        for cb in (True, False):
            for dq in (False, True):
                ps, orph = voy_paragraphs(zl, bk, cb, dq)
                f = edge_words(ps, 'first'); fd = edge_words(ps, 'first', True); l = edge_words(ps, 'last')
                name = 'L%d-%s-%s' % (2 if bk else 1, 'C1' if cb else 'C2', 'Q2' if dq else 'Q1')
                print(name, len(ps), orph, shared_count(f), shared_count(fd), shared_count(l), top(f), top(l))
                rows.append(['voynich', name, len(ps), shared_count(f), shared_count(fd), shared_count(l), str(top(f)), str(top(l))])
    with open(os.path.join(out, 'counts.csv'), 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['text', 'variant', 'paragraphs', 'first_shared', 'first_dropped_shared', 'last_shared', 'top_first', 'top_last'])
        w.writerows(rows)

if __name__ == '__main__':
    main()
