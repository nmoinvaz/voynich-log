"""T1492 checks: own recount (conv.json) against results/t279.md and results/t253.md.
Usage: t1492_check.py REPO CONV_JSON OUTDIR"""
import sys, os, re, json, math, statistics, csv

def parse_t279(path):
    rows = {}
    for i, ln in enumerate(open(path), 1):
        c = [x.strip() for x in ln.strip().strip('|').split('|')]
        if len(c) == 8 and c[1].isdigit():
            q = c[3].split('/'); g = c[6].split('/')
            rows[c[0]] = dict(line=i, n=int(c[1]), median=float(c[2]), q1=float(q[0]), q3=float(q[1]), gt2=float(c[4].rstrip('%')),
                              gt4=float(c[5].rstrip('%')), g_glyph=float(g[0]), g_start=float(g[1]), g_end=float(g[2]), g_word=float(g[3]),
                              top=[re.match(r'(.*) ([\d.]+)$', t.strip()).groups() for t in c[7].split(', ')])
    return rows

def main(repo, conv, out):
    T = parse_t279(os.path.join(repo, 'results/t279.md')); R = json.load(open(conv))
    t253 = open(os.path.join(repo, 'results/t253.md')).read()
    pa = re.search(r'A (\d+), B (\d+)', t253); tot = re.search(r'(\d+) pages with', t253)
    checks = []
    def add(dec, text, q, tgt, own, own1, sd, tol, passed, line, note=''):
        checks.append(dict(deciding=dec, text=text, quantity=q, target=tgt, own_mean=own, own_seed1=own1, sd=sd, tol=tol, diff=(None if own is None else own - tgt) if isinstance(tgt, (int, float)) else '', passed=passed, ref='results/t279.md:%d' % line if line else 'results/t253.md:3', note=note))
    # page counts
    pa_A, pa_B = int(pa[1]), int(pa[2])
    add('Y', 'Voynich A', 'pages >= 30 words', pa_A, R['Voynich A']['pages'], R['Voynich A']['pages'], 0, 0, R['Voynich A']['pages'] == pa_A, 0)
    add('Y', 'Voynich B', 'pages >= 30 words', pa_B, R['Voynich B']['pages'], R['Voynich B']['pages'], 0, 0, R['Voynich B']['pages'] == pa_B, 0)
    add('Y', 'Voynich A+B', 'pages total', int(tot[1]), R['Voynich A']['pages'] + R['Voynich B']['pages'], '', 0, 0, R['Voynich A']['pages'] + R['Voynich B']['pages'] == int(tot[1]), 0)
    names = [k for k in T if k in R]
    F281_GM = {'Voynich B', 'Timm, B page sizes', 'Latin Bible, B page sizes'}
    own = {}
    for nm in names:
        st = R[nm]['stats']; r = len(st); t = T[nm]
        add('Y', nm, 'features', t['n'], len(R[nm]['feats_seed1']), len(R[nm]['feats_seed1']), 0, 0, len(R[nm]['feats_seed1']) == t['n'], t['line'])
        def mean_sd(k): xs = [s[k] for s in st]; return statistics.mean(xs), statistics.stdev(xs)
        own[nm] = {}
        for k, lab, half, dec in (('gt2', 'share > 2 (%)', .5, 'Y'), ('gt4', 'share > 4 (%)', .5, 'Y'), ('median', 'median', .005, 'Y'),
                                  ('q1', 'Q1', .005, 'N'), ('q3', 'Q3', .005, 'N'), ('g_glyph', 'median glyph', .05, 'Y' if nm in F281_GM else 'N'),
                                  ('g_start', 'median start', .05, 'Y' if nm in F281_GM else 'N'), ('g_end', 'median end', .05, 'Y' if nm in F281_GM else 'N'),
                                  ('g_word', 'median word', .05, 'Y' if nm in F281_GM else 'N')):
            m, sd = mean_sd(k); own[nm][k] = m; tgt = t[k]; s1 = st[0][k]
            if k in ('gt2', 'gt4') and (tgt in (0, 100) or m in (0, 100) or sd == 0):
                ht = tgt * t['n'] / 100; ho = m * len(R[nm]['feats_seed1']) / 100; nn = t['n']
                pb = (ht + ho + 1) / (nn + len(R[nm]['feats_seed1']) + 2); se = math.sqrt(pb * (1 - pb) / nn) * 100
                tol = 4 * math.sqrt(2) * se + half; note = 'pooled' + ('; strict half-digit tol passes: %s' % (abs(m - tgt) <= half) if sd == 0 and tgt not in (0, 100) and m not in (0, 100) else '')
            else:
                tol = 4 * math.sqrt(2) * sd + half; note = ''
            add(dec, nm, lab, tgt, round(m, 4), round(s1, 4), round(sd, 4), round(tol, 4), abs(m - tgt) <= tol, t['line'], note)
        # exact seed-1 reproduction (the rule's own draw set), informational
        printed = lambda s: (f"{s['median']:.2f}", f"{s['q1']:.2f}", f"{s['q3']:.2f}", f"{s['gt2']/100:.0%}", f"{s['gt4']/100:.0%}", f"{s['g_glyph']:.1f}", f"{s['g_start']:.1f}", f"{s['g_end']:.1f}", f"{s['g_word']:.1f}")
        tp = (f"{t['median']:.2f}", f"{t['q1']:.2f}", f"{t['q3']:.2f}", f"{t['gt2']:.0f}%", f"{t['gt4']:.0f}%", f"{t['g_glyph']:.1f}", f"{t['g_start']:.1f}", f"{t['g_end']:.1f}", f"{t['g_word']:.1f}")
        add('N', nm, 'seed-1 draw set prints identically (median,Q1,Q3,>2,>4,4 groups)', ' '.join(tp), '', ' '.join(printed(st[0])), '', '', printed(st[0]) == tp, t['line'])
        # top 5
        s1 = st[0]['top']; tt = t['top']
        same = [a[0] for a in s1] == [b[0] for b in tt] and all(abs(float(a[1]) - float(b[1])) < .051 for a, b in zip(s1, tt))
        ov = len({a[0] for a in s1} & {b[0] for b in tt})
        add('N', nm, 'top 5 names and values (seed 1)', '; '.join('%s %s' % tuple(x) for x in tt), '', '; '.join('%s %.1f' % tuple(x) for x in s1), '', '', same, t['line'], 'overlap %d of 5' % ov)
    # control / call checks (deciding), on own means
    g = lambda n, k: own[n][k]
    add('Y', 'control order', 'Pliny share>2 < Bible < Voynich B', '', '', '', '', '', g('Pliny 20-27, B page sizes', 'gt2') < g('Latin Bible, B page sizes', 'gt2') < g('Voynich B', 'gt2'), 0, '%.1f < %.1f < %.1f' % (g('Pliny 20-27, B page sizes', 'gt2'), g('Latin Bible, B page sizes', 'gt2'), g('Voynich B', 'gt2')))
    add('Y', 'control order', 'Voynich B share>4 > 50% and Pliny, Bible share>4 under 5%', '', '', '', '', '', g('Voynich B', 'gt4') > 50 and g('Pliny 20-27, B page sizes', 'gt4') < 5 and g('Latin Bible, B page sizes', 'gt4') < 5, 0, '%.1f / %.1f / %.1f' % (g('Voynich B', 'gt4'), g('Pliny 20-27, B page sizes', 'gt4'), g('Latin Bible, B page sizes', 'gt4')))
    add('Y', 'call', 'Timm B share>2 within Voynich A..B and share>4 within 15 points of Voynich B', '', '', '', '', '', g('Voynich A', 'gt2') - 1 <= g('Timm, B page sizes', 'gt2') <= g('Voynich B', 'gt2') + 1 and abs(g('Timm, B page sizes', 'gt4') - g('Voynich B', 'gt4')) <= 15, 0, '%.1f in [%.1f,%.1f]; >4 %.1f vs %.1f' % (g('Timm, B page sizes', 'gt2'), g('Voynich A', 'gt2'), g('Voynich B', 'gt2'), g('Timm, B page sizes', 'gt4'), g('Voynich B', 'gt4')))
    for nm in ('Voynich B', 'Timm, B page sizes', 'Latin Bible, B page sizes'):
        o = own[nm]; ok = o['g_glyph'] >= o['g_start'] and o['g_glyph'] >= o['g_end'] and o['g_word'] < min(o['g_glyph'], o['g_start'], o['g_end'])
        add('Y', nm, 'call: glyph group highest, word group lowest', '', '', '', '', '', ok, T[nm]['line'], '%.2f/%.2f/%.2f/%.2f' % (o['g_glyph'], o['g_start'], o['g_end'], o['g_word']))
    add('Y', 'T250 model (B)', 'row taken as printed: shares 0 and 0, median 1.22', '', '', '', '', '', T['T250 model (B)']['gt2'] == 0 and T['T250 model (B)']['gt4'] == 0 if 'T250 model (B)' in T else None, 0, 'not recomputed (needs model code and T241 json)')
    os.makedirs(out, exist_ok=True)
    cols = ['deciding', 'text', 'quantity', 'target', 'own_mean', 'own_seed1', 'sd', 'tol', 'diff', 'passed', 'ref', 'note']
    with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n'); w.writeheader()
        for c in checks: w.writerow({k: c[k] for k in cols})
    dec = [c for c in checks if c['deciding'] == 'Y']
    print('deciding', len(dec), 'fail', [(c['text'], c['quantity'], c['ref']) for c in dec if c['passed'] is not True])
    print('exploratory', len(checks) - len(dec), 'fail', [(c['text'], c['quantity'][:30], c['ref']) for c in checks if c['deciding'] == 'N' and c['passed'] is not True])
    return checks, own

if __name__ == '__main__':
    main(*sys.argv[1:4])
