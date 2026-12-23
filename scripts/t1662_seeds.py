"""o / qo under the reviewed code's null for seeds 0 to 99, and its loader against the recount's.

usage: t1662_seeds.py <copy of the reviewed branch> <data folder> <output json>
Run only after the blind results are pushed.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
copy, data, target = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]).expanduser(), pathlib.Path(sys.argv[3])
sys.path.insert(0, str(copy / 'scripts'))
import t1615  # noqa: E402
import t1640  # noqa: E402

mine = {'__file__': str(HERE / 't1662.py')}
source = (HERE / 't1662.py').read_text().rsplit('\nmain()', 1)[0]
exec(compile(source, 't1662.py', 'exec'), mine)

table = json.loads((HERE.parent / 'results/t442/t442b_tables.json').read_text())['GC']
out = {'loader': {}, 'o/qo': {}}
for name, tab in (('GC2a', table), ('IT2a', None)):
    theirs = t1640.read(data, name)
    ours = mine['load'](data / 'ivtff' / f'{name}-n.txt', tab)
    for label, rule, drop in (('dropped', 'main', True), ('kept', None, False)):
        a, b = t1640.select(theirs, rule), mine['build'](ours, drop=drop)[0]
        out['loader'][f'{name} {label}'] = {'pages': len(a), 'lines': sum(map(len, a)), 'same': a == b}

pages = t1640.read(data, 'GC2a')
listed = t1615.twin_pairs(t1640.select(pages, 'main'))['o_qo']
for label, rule in (('<%> or @', 'main'), ('<%> only', 'tag')):
    used = t1640.select(pages, rule)
    values = t1615.line_values(used, t1615.coefficients(t1640.recount(used, listed)))
    d = t1615.statistic(values)
    runs = []
    for seed in [1640, *range(100)]:
        n = t1615.null(values, seed)
        runs.append({'seed': seed, 'q95': n[t1615.Q95], 'q99': n[t1615.Q99],
                     'hits': sum(x >= d for x in n), 'passes': d > n[t1615.Q99]})
    frozen, others = runs[0], runs[1:]
    out['o/qo'][label] = {
        'D': d, 'frozen': frozen, 'seeds_passing_q99': sum(r['passes'] for r in others),
        'seeds_passing_q95': sum(d > r['q95'] for r in others),
        'q99_min': min(r['q99'] for r in others), 'q99_max': max(r['q99'] for r in others),
        'p_long': sum(r['hits'] for r in others) / 100000, 'runs': others}
target.write_text(json.dumps(out, indent=1) + '\n')
