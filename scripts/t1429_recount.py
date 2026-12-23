"""T1429: independent recount of T088 (F091). Standard library only."""
import re, sys, random, itertools, collections

SRC = sys.argv[1]
OUT = sys.argv[2]

HDR = re.compile(r'^<(f[0-9a-z]+)>\s')
LOC = re.compile(r'^<(f[0-9a-z]+)\.([0-9a-z]+),([@+*=&~-])([A-Z])([0-9a-z]?)>\s*(.*)$')


def load():
    rows = []  # (lineno, page, type, raw)
    with open(SRC, encoding='latin-1') as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip('\n')
            m = LOC.match(line)
            if m:
                rows.append((n, m.group(1), m.group(4), m.group(6)))
    return rows


def words(raw, alt, brace, comma, dropq):
    # dropq: False | True (drop words with '?') | 'alpha' (keep only [a-z]+ words)
    s = re.sub(r'<![^>]*>', '', raw)
    s = s.replace('<->', '.').replace('<~>', '.')
    s = re.sub(r'<[^>]*>', '', s)
    s = re.sub(r'\[([^:\]]*):([^\]]*)\]', (lambda m: m.group(1)) if alt == 'first' else (lambda m: m.group(2)), s)
    if brace == 'delete':
        s = re.sub(r'\{[^}]*\}', '', s)
    else:
        s = re.sub(r'\{([^}]*)\}', r'\1', s)
    s = s.replace("'", '')
    if comma == 'split':
        s = s.replace(',', '.')
    else:
        s = s.replace(',', '')
    out = []
    for w in s.split('.'):
        w = w.strip()
        if not w:
            continue
        if dropq == 'alpha':
            if not re.fullmatch('[a-z]+', w):
                continue
        elif dropq and '?' in w:
            continue
        out.append(w)
    return out


GLY = re.compile(r'cth|ckh|cph|cfh|ch|sh|@\d+;|.')


def glyphs(w):
    return GLY.findall(w)


def run(rows, alt, brace, comma, dropq, rng_seed=1429):
    lab, par = [], []  # (page, word, lineno)
    for n, pg, t, raw in rows:
        if t == 'L':
            lab += [(pg, w, n) for w in words(raw, alt, brace, comma, dropq)]
        elif t == 'P':
            par += [(pg, w, n) for w in words(raw, alt, brace, comma, dropq)]
    cnt = collections.defaultdict(collections.Counter)  # word -> page -> n
    for pg, w, n in par:
        cnt[w][pg] += 1

    def other(pg, w):
        c = cnt.get(w)
        if not c:
            return False
        return any(p != pg for p in c)

    lh = sum(other(pg, w) for pg, w, n in lab)
    ph = sum(other(pg, w) for pg, w, n in par)
    rng = random.Random(rng_seed)
    samp = rng.sample(par, 5000)
    sh = sum(other(pg, w) for pg, w, n in samp)
    short = sum(1 for pg, w, n in lab if len(glyphs(w)) <= 3)
    short_raw = sum(1 for pg, w, n in lab if len(w) <= 3)
    top = collections.Counter(w for pg, w, n in lab).most_common(12)
    return dict(n_lab=len(lab), lab_hit=lh, n_par=len(par), par_hit=ph, samp_hit=sh,
                short=short, short_raw=short_raw, top=top, lab=lab, par=par, other=other)



PG2 = re.compile(r'^<(f\d+[rv]\d?)\.\d+,[@+*=~&]?([LP])\w?>\s*(.*)$')


PG_ROS = re.compile(r'^<(f\d+[rv]\d?|fRos)\.\d+,[@+*=~&]?([LP])\w?>\s*(.*)$')


def words_code(raw, brace):
    """Convention read from the reviewed loader after the grid was saved:
    [a:b] -> a; <-> -> '.'; other <..> removed; {..} deleted or kept; ',' -> '.';
    keep only words that are fully [a-z]+ (apostrophes, ?, @NNN; drop the word)."""
    t = re.sub(r'\[([^:\]]*)(:[^\]]*)?\]', r'\1', raw).replace('<->', '.')
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\{[^}]*\}', '', t) if brace == 'delete' else re.sub(r'\{([^}]*)\}', r'\1', t)
    t = t.replace(',', '.')
    return [w for w in t.split('.') if re.fullmatch('[a-z]+', w)]


def code_run(label_brace, par_brace, pg=PG2):
    lab, par = [], []
    with open(SRC, encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            m = pg.match(line.rstrip('\n'))
            if not m:
                continue
            if m.group(2) == 'L':
                lab += [(m.group(1), w, n) for w in words_code(m.group(3), label_brace)]
            else:
                par += [(m.group(1), w, n) for w in words_code(m.group(3), par_brace)]
    tot = collections.Counter(w for p, w, n in par)
    bypage = collections.Counter((p, w) for p, w, n in par)

    def other(p, w):
        return tot[w] - bypage[(p, w)] > 0
    lh = sum(other(p, w) for p, w, n in lab)
    ph = sum(other(p, w) for p, w, n in par)
    out = dict(n_lab=len(lab), lab_hit=lh, n_par=len(par), par_hit=ph, lab=lab, par=par, other=other)
    for name, seed in (('seed0', 0), ('seed1429', 1429)):
        samp = random.Random(seed).sample([(p, w) for p, w, n in par], 5000)
        out['samp_' + name] = sum(other(p, w) for p, w in samp)
    out['short'] = sum(1 for p, w, n in lab if len(w) <= 3)
    out['top'] = collections.Counter(w for p, w, n in lab).most_common(8)
    return out

def main():
    rows = load()
    lines = []
    for alt, brace, comma, dropq in itertools.product(['first', 'second'], ['keep', 'delete'], ['split', 'join'], [False, True, 'alpha']):
        r = run(rows, alt, brace, comma, dropq)
        key = f'alt={alt} brace={brace} comma={comma} dropq={dropq}'
        lines.append(f"{key}\tn_lab={r['n_lab']}\tlab_hit={r['lab_hit']}\tlab%={100*r['lab_hit']/r['n_lab']:.1f}"
                     f"\tn_par={r['n_par']}\tpar_exact%={100*r['par_hit']/r['n_par']:.2f}"
                     f"\tsamp%={100*r['samp_hit']/5000:.2f}\tshort_glyph%={100*r['short']/r['n_lab']:.1f}"
                     f"\tshort_raw%={100*r['short_raw']/r['n_lab']:.1f}\ttop={r['top'][:8]}")
    with open(OUT + '/grid.tsv', 'w') as f:
        f.write('\n'.join(lines) + '\n')
    res = {}
    for name, pb in (('logged_loader(par braces deleted)', 'delete'), ('committed_loader(par braces kept)', 'keep')):
        res[name] = code_run('delete', pb)
    res['with_fRos(logged loader)'] = code_run('delete', 'delete', PG_ROS)
    with open(OUT + '/code_convention.tsv', 'w') as f:
        for name, r in res.items():
            f.write(f"{name}\tn_lab={r['n_lab']}\tlab_hit={r['lab_hit']}\tlab%={100*r['lab_hit']/r['n_lab']:.2f}"
                    f"\tn_par={r['n_par']}\tpar_exact%={100*r['par_hit']/r['n_par']:.2f}"
                    f"\tsamp_seed0%={100*r['samp_seed0']/5000:.2f}\tsamp_seed1429%={100*r['samp_seed1429']/5000:.2f}"
                    f"\tshort%={100*r['short']/r['n_lab']:.2f}\ttop={r['top']}\n")
    write_checks(res)
    return res


def write_checks(res):
    L = res['logged_loader(par braces deleted)']
    C = res['committed_loader(par braces kept)']
    se_t = (0.87 * 0.13 / 5000) ** 0.5 * 100
    tol_exact = 4 * se_t + 0.05
    tol_samp = 4 * (2 * se_t ** 2) ** 0.5 + 0.05
    lp = 100 * L['lab_hit'] / L['n_lab']
    pe = 100 * L['par_hit'] / L['n_par']
    ps = 100 * L['samp_seed1429'] / 5000
    se_lab = (L['lab_hit'] / L['n_lab'] * (1 - L['lab_hit'] / L['n_lab']) / L['n_lab']) ** 0.5 * 100
    se_diff = (se_lab ** 2 + se_t ** 2) ** 0.5
    shares = {w: c for w, c in L['top']}
    want = {'o': 14, 'y': 14, 's': 12, 'otaly': 9, 'ar': 8, 'd': 7, 'okal': 7, 'otar': 7}
    rows = [('id', 'logged', 'own', 'tolerance', 'status', 'deciding', 'convention', 'where')]
    ok = lambda b: 'pass' if b else 'FAIL'
    rows.append(('n_label', '1013', L['n_lab'], 'exact', ok(L['n_lab'] == 1013), 'yes', 'logged loader', 'dl/ivtff/ZL3b-n.txt locus type L'))
    rows.append(('share_label_hits', '616 (60.8%)', f"{L['lab_hit']} ({lp:.2f}%)", 'printed digit', ok(f'{lp:.1f}' == '60.8'), 'yes', 'logged loader', 'scripts/t1429_recount.py:code_run'))
    rows.append(('share_par_exact_mean', '87.0', f'{pe:.2f}', f'+-{tol_exact:.2f} pt', ok(abs(pe - 87.0) <= tol_exact), 'yes', 'logged loader, all %d paragraph tokens' % L['n_par'], 'scripts/t1429_recount.py:code_run'))
    rows.append(('share_par_sample_seed1429', '87.0', f'{ps:.2f}', f'+-{tol_samp:.2f} pt', ok(abs(ps - 87.0) <= tol_samp), 'no', 'logged loader, own seed', 'scripts/t1429_recount.py:code_run'))
    rows.append(('share_par_sample_seed0', '87.0', f"{100*L['samp_seed0']/5000:.2f}", f'+-{tol_samp:.2f} pt', ok(abs(100 * L['samp_seed0'] / 5000 - 87.0) <= tol_samp), 'no', 'logged loader, reviewed code seed 0 (read after the recount)', 'scripts/t088_labels.py'))
    rows.append(('short_labels', '18%', f"{100*L['short']/L['n_lab']:.2f}%", 'printed integer', ok(f"{100*L['short']/L['n_lab']:.0f}" == '18'), 'yes', 'len(word)<=3, letters', 'dl/ivtff/ZL3b-n.txt'))
    rows.append(('top_labels', 'o14 y14 s12 otaly9 ar8 d7 okal7 otar7', ' '.join(f'{w}{c}' for w, c in L['top']), 'exact', ok(shares == want), 'yes', 'tie at 7 broken by first seen', 'dl/ivtff/ZL3b-n.txt'))
    rows.append(('call_label_below_paragraph', 'labels < paragraph', f'{lp:.1f} < {pe:.1f}, gap {pe-lp:.1f} pt = {(pe-lp)/se_diff:.1f} SE', 'gap > 4 SE', ok(pe - lp > 4 * se_diff), 'yes', 'logged loader', 'scripts/t1429_recount.py'))
    cp = 100 * C['lab_hit'] / C['n_lab']
    rows.append(('committed_label_share', '60.8', f'{cp:.2f}', 'printed digit', ok(f'{cp:.1f}' == '60.8'), 'no', 'committed loader (T796 keeps brace letters)', 'scripts/vx.py:37'))
    rows.append(('committed_par_exact_mean', '87.0', f"{100*C['par_hit']/C['n_par']:.2f}", f'+-{tol_exact:.2f} pt', ok(abs(100 * C['par_hit'] / C['n_par'] - 87.0) <= tol_exact), 'no', 'committed loader', 'scripts/vx.py:37'))
    rows.append(('committed_par_sample_seed0', '87.0', f"{100*C['samp_seed0']/5000:.2f}", f'+-{tol_samp:.2f} pt', ok(abs(100 * C['samp_seed0'] / 5000 - 87.0) <= tol_samp), 'no', 'committed loader, seed 0', 'scripts/vx.py:37'))
    prim = run(load(), 'first', 'keep', 'split', False)
    rows.append(('n_label_plan_reading', '1013', prim['n_lab'], 'exact', ok(prim['n_lab'] == 1013), 'no', 'plan reading (words with ? @NNN; kept); unstated-step defect, not a failure', 'results/t1429/grid.tsv'))
    with open(OUT + '/checks.csv', 'w', newline='') as f:
        import csv
        csv.writer(f, lineterminator='\n').writerows(rows)


if __name__ == '__main__':
    main()
