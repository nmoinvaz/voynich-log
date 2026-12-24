"""T1726: judge blind_values.csv against the target values named in the plan. Usage: OUTDIR"""
import sys, csv
OUT = sys.argv[1]
MODE = sys.argv[2] if len(sys.argv) > 2 else 'blind'
SRC, DST, TIMM = ('blind_values.csv', 'blind.csv', 'Timm 1-per-line') if MODE == 'blind' else ('conv_values.csv', 'conv.csv', 'Timm 8-word')
V = {}
for r in csv.DictReader(open(f'{OUT}/{SRC}')):
    V[(r['text'], r['loader'], r['mode'])] = r
def g(t, l, k, m='primary'):
    return V[(t, l, m)][k]
# (label, text, loader, key, target, kind)
rows = [
 ('Voynich A units, logged loader', 'Voynich A', 'logged', 'units', '11232', 'exact'),
 ('Voynich B units, logged loader', 'Voynich B', 'logged', 'units', '23039', 'exact'),
 ('Voynich A units, committed loader', 'Voynich A', 'committed', 'units', '11194', 'exact'),
 ('Voynich B units, committed loader', 'Voynich B', 'committed', 'units', '22996', 'exact'),
 ('Voynich A rho first-seen, logged', 'Voynich A', 'logged', 'rho_first_seen', '+0.46', 'r2'),
 ('Voynich A rho average, logged', 'Voynich A', 'logged', 'rho_average', '+0.47', 'r2'),
 ('Voynich B rho first-seen, logged', 'Voynich B', 'logged', 'rho_first_seen', '+0.62', 'r2'),
 ('Voynich B rho average, logged (implied unchanged)', 'Voynich B', 'logged', 'rho_average', '+0.62', 'r2'),
 ('Voynich A rho first-seen, committed', 'Voynich A', 'committed', 'rho_first_seen', '+0.45', 'r2'),
 ('Voynich B rho first-seen, committed', 'Voynich B', 'committed', 'rho_first_seen', '+0.62', 'r2'),
 ('Timm rho first-seen', TIMM, '-', 'rho_first_seen', '+0.12', 'r2'),
 ('Timm rho average', TIMM, '-', 'rho_average', '+0.16', 'r2'),
 ('Latin rho first-seen', 'Latin', '-', 'rho_first_seen', '+0.09', 'r2'),
 ('Italian rho first-seen', 'Italian', '-', 'rho_first_seen', '-0.02', 'r2'),
 ('Italian rho average', 'Italian', '-', 'rho_average', '+0.01', 'r2'),
 ('German rho first-seen', 'German', '-', 'rho_first_seen', '-0.04', 'r2'),
 ('Finnish rho first-seen', 'Finnish', '-', 'rho_first_seen', '-0.02', 'r2'),
 ('Vietnamese rho first-seen', 'Vietnamese', '-', 'rho_first_seen', '-0.18', 'r2'),
 ('Vietnamese rho average', 'Vietnamese', '-', 'rho_average', '-0.06', 'r2'),
]
out = [('row', 'target', 'mine', 'tolerance', 'result')]
for lab, t, l, k, tgt, kind in rows:
    mine = g(t, l, k)
    if kind == 'exact':
        ok = mine == tgt; tol = 'exact'
    else:
        ok = f'{float(mine):+.2f}' == tgt; tol = 'equal at 2 decimals'
        mine = f'{float(mine):+.4f}'
    out.append((lab, tgt, mine, tol, 'pass' if ok else 'fail'))
# F062 call
def a(t, l, k): return float(g(t, l, k))
for k in ('rho_first_seen', 'rho_average'):
    lm = max(a(n, '-', k) for n in ('Latin', 'Italian', 'German', 'Finnish', 'Vietnamese'))
    ok = a('Voynich A', 'logged', k) - lm >= .2 and a('Voynich B', 'logged', k) - lm >= .2
    out.append((f'F062 call, {k}: A and B each exceed all 5 languages by >= .2', 'supported', 'supported' if ok else 'not met',
                'bar .2', 'pass' if ok else 'fail'))
out.append(('F094 chant sung-word rho +.94 / chant sample 1,659', '+0.94', 'not run (dl/cantus absent)', 'exact', 'cannot run')) if MODE == 'blind' else None
with open(f'{OUT}/{DST}', 'w', newline='') as f:
    csv.writer(f).writerows(out)
print(open(f'{OUT}/{DST}').read())
