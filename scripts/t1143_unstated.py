import sys, os, re, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1143_recount as R

dl, out = sys.argv[1], sys.argv[2]
base_units = R.units


def mk(variant):
    def u(raw, conv):
        end = '<$>' in raw
        t = R.COMMENT.sub('', raw)
        t = R.TAG.sub('', t)
        while True:
            n = R.ALT.sub(r'\2' if variant == 'second_alt' else r'\1', t) if variant != 'second_alt' else re.sub(r'\[([^\[\]:]*)(?::([^\[\]:]*))?[^\[\]]*\]', lambda m: m.group(2) if m.group(2) is not None else m.group(1), t)
            if n == t:
                break
            t = n
        t = t.replace('{', '').replace('}', '')
        t = R.HIGH.sub('#', t) if variant != 'high3' else R.HIGH.sub('###', t)
        t = re.sub(r"[.,\s]", '', t)
        if variant == 'no_apostrophe':
            t = t.replace("'", '')
        if variant == 'digraph':
            t = re.sub(r'cth|ckh|cph|cfh|ch|sh', 'G', t)
        return t, end
    return u


def run(variant):
    R.units = mk(variant)
    res = {}
    for name, fn in (('ZL3b', 'ZL3b-n.txt'), ('IT2a', 'IT2a-n.txt')):
        pages, order = R.load(os.path.join(dl, 'ivtff', fn), 'x')
        rows = R.cells_of(pages, order)
        c, inf, d0, X, exp, cutoff = R.stats(rows)
        res[name] = (len(c), len(inf), len(rows), sum(r[4] for r in rows), X, float(exp), cutoff, float(R.tail(d0, X)), rows)
    return res


variants = ['t442', 'no_apostrophe', 'second_alt', 'high3', 'digraph']
out_rows = []
allres = {}
for v in variants:
    allres[v] = run(v)
    for name, r in allres[v].items():
        out_rows.append([v, name, r[0], r[1], r[2], r[3], r[4], f'{r[5]:.4f}', r[6], f'{r[7]:.6f}'])
with open(os.path.join(out, 'unstated_sensitivity.csv'), 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['variant', 'file', 'cells', 'informative_cells', 'lines', 'flagged_lines', 'X', 'expected', 'cutoff', 'upper_p'])
    w.writerows(out_rows)

# lines whose cell differs between t442 and no_apostrophe
with open(os.path.join(out, 'unstated_diff_lines.csv'), 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['file:line', 'band_t442', 'band_no_apostrophe', 'position', 'flagged', 'text'])
    for name in ('ZL3b', 'IT2a'):
        a = {r[5]: r for r in allres['t442'][name][8]}
        b = {r[5]: r for r in allres['no_apostrophe'][name][8]}
        fn = f'ivtff/{name}-n.txt'
        txt = open(os.path.join(dl, fn), encoding='utf-8').read().split('\n')
        for ln in sorted(set(a) | set(b)):
            ra, rb = a.get(ln), b.get(ln)
            if ra is None or rb is None or ra[1] != rb[1]:
                w.writerow([f'{fn}:{ln}', '' if ra is None else ra[1], '' if rb is None else rb[1], (ra or rb)[3], (ra or rb)[4], txt[ln - 1].split('>', 1)[1].strip()])
