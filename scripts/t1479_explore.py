"""Exploratory: free plant over 20 plants; A-language context z with 10000 draws; bare 'dy' tokens.
Usage: t1479_explore.py DL OUT.json"""
import json, pathlib, random, sys

dl, dst = sys.argv[1], sys.argv[2]
sys.argv = ['t1479_recount.py', dl, dst, '--reviewed']
src = pathlib.Path(__file__).with_name('t1479_recount.py').read_text()
exec(src.split("out = {'voynich'")[0])

zl = load('ZL3b-n.txt')
words = bible('Latin')
lines, p = [], 0
for page, _, ws in zl:
    lines.append((page, None, words[p:p + len(ws)]))
    p += len(ws)
every = tokens(lines, final('m', 's'))
runs = []
for seed in range(20):
    v = shuffled([a[2] for a in every], groups([a[0] for a in every]), random.Random(f'spread {seed}'))
    r = measure(common([(a[0], a[1], b, a[3], a[4]) for a, b in zip(every, v)]), f'spread {seed}')
    runs.append({'R': r['R'], 'lo': r['lo'], 'hi': r['hi'], 'page bits': r['page']['bits'], 'class': r['class']})
report = {'R': '.001', 'lo': '-.009', 'hi': '.010', 'page bits': '.0043'}
res = {}
for k, target in report.items():
    m, sd = meansd([r[k] for r in runs])
    res[k] = {'report': target, 'mean': m, 'sd over plants': sd,
              'min': min(r[k] for r in runs), 'max': max(r[k] for r in runs)}
res['classes'] = sorted({r['class'] for r in runs})
dy = {}
for tr, name in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
    for lang in 'AB':
        dy[f'{tr} {lang}'] = sum(w == ('d', 'y') for _, l, ws in load(name) if l == lang for w in ws)
res['bare dy tokens'] = dy
sw = dict(SWITCHES)
many = {}
for tr, name in (('ZL', 'ZL3b-n.txt'), ('IT', 'IT2a-n.txt')):
    cell = [l for l in load(name) if l[1] == 'A']
    for k in ('q before o', 'a/o before closer', 'l/r last', 'ch/sh'):
        t = common(tokens(cell, sw[k]))
        fg = groups([a[1] for a in t])
        rng = random.Random(f'many {tr} {k}')
        many[f'{tr} A {k}'] = {n: context(t, ix, fg, rng, 10000)['z'] for n, ix in (('prev', 3), ('next', 4))}
    for label, keep in (('as coded', lambda a: True), ('bare dy removed', lambda a: a[1:3] != (('d', 'y'), '-'))):
        t = [a for a in common(tokens(cell, sw['d before final y'])) if keep(a)]
        R, se = share(t, 1000, random.Random(f'dy {tr} {label}'))
        res[f'{tr} A d before y R, {label}'] = {'tokens': len(t), 'R': R}
res['z with 10000 draws'] = many
json.dump(res, open(dst, 'w'), indent=1, sort_keys=True)
print(json.dumps(res, sort_keys=True))
