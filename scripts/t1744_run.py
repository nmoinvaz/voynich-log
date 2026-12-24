"""T1744: independent recount of T1732. Usage:
python3 t1744_run.py PHASE DL OUT PAIRS TABLE   (PHASE: align | gates | score)
"""
import json
import math
import multiprocessing as mp
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1744_tokens as T  # noqa: E402
import t1744_stat as S  # noqa: E402

DRAWS = 10000
WORKERS = 3
CFG = {}


def dump(path, obj):
    with open(path, 'w') as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
        fh.write('\n')


def setup(dl, pairs, table):
    tokens, st = T.build(dl, pairs, table, 'E')
    cons = [t for t in tokens if t['cons']]
    cells, strata = S.build_cells(cons, 'hyp')
    pa, pb, units = S.pairs_of(cells)
    CFG.update(tokens=tokens, cons=cons, cells=cells, pa=pa, pb=pb, st=st, strata=strata)
    return tokens, cons, cells, pa, pb


def get_getters():
    if 'getters' not in CFG:
        CFG['getters'] = S.perm_getters(CFG['cells'], CFG['pa'], CFG['pb'], DRAWS, 1732)
    return CFG['getters']


def one_copy(args):
    kind, seed, k = args
    cons, cells = CFG['cons'], CFG['cells']
    rng = random.Random('%s:%d' % (seed, k))
    leans = S.lean_vector(cons, kind, rng)
    labels = S.plant_labels(cons, leans, rng)
    z = S.z_from_labels(cons, cells, labels)
    stat = S.mean_product(z, CFG['pa'], CFG['pb'])
    null = S.null_stats(z, get_getters(), len(CFG['pa']))
    p, hits = S.p_value(stat, null)
    return [stat, p, hits]


def run_gate(name, kind, seed, copies, out):
    get_getters()
    with mp.get_context('fork').Pool(WORKERS) as pool:
        res = pool.map(one_copy, [(kind, seed, k) for k in range(copies)], chunksize=5)
    passed = sum(1 for r in res if r[1] < .01)
    obj = {'name': name, 'kind': kind, 'seed': seed, 'copies': copies, 'draws': DRAWS,
           'p_below_.01': passed, 'stats_median': sorted(r[0] for r in res)[len(res) // 2],
           'hits_max': max(r[2] for r in res), 'hits_min': min(r[2] for r in res),
           'p_above_.05': sum(1 for r in res if r[1] > .05)}
    if copies <= 20:
        obj['copies_detail'] = res
    dump(os.path.join(out, name + '.json'), obj)
    print(name, passed, 'of', copies)


def quantile(sv, q):
    return sv[min(len(sv) - 1, int(math.ceil(q * len(sv))) - 1)]


def null_summary(seed, z):
    g = S.perm_getters(CFG['cells'], CFG['pa'], CFG['pb'], DRAWS, seed)
    nl = sorted(S.null_stats(z, g, len(CFG['pa'])))
    return [(nl[len(nl) // 2 - 1] + nl[len(nl) // 2]) / 2, quantile(nl, .99), nl[-1]]


def phase_align(out):
    tokens, cons, cells, pa, pb = CFG['tokens'], CFG['cons'], CFG['cells'], CFG['pa'], CFG['pb']
    all_cells, _ = S.build_cells(tokens, 'hyp')
    apa, apb, _ = S.pairs_of(all_cells)
    st = CFG['st']
    obj = {
        'it2a_lines': st['lines'], 'it2a_twin_tokens': len(tokens),
        'diff_wc_ZL3b': st['diff_Z'], 'diff_wc_GC2a': st['diff_G'],
        'absent_ZL3b': st['absent_Z'], 'absent_GC2a': st['absent_G'],
        'agree_ZL3b': st['agree_Z'], 'agree_GC2a': st['agree_G'],
        'consensus': len(cons), 'disagree': len(tokens) - len(cons),
        'consensus_same_wc_lines': sum(1 for t in cons if t['same']),
        'consensus_other_lines': sum(1 for t in cons if not t['same']),
        'cells_consensus': len(cells), 'pairs_consensus': len(pa),
        'pairs_consensus_e': sum(1 for a in pa if cells[a]['cls'] == 'e'),
        'pairs_consensus_i': sum(1 for a in pa if cells[a]['cls'] == 'i'),
        'pairs_consensus_B': sum(1 for a in pa if cells[a]['lang'] == 'B'),
        'cells_all': len(all_cells), 'pairs_all': len(apa),
        'pairs_all_e': sum(1 for a in apa if all_cells[a]['cls'] == 'e'),
        'pairs_all_i': sum(1 for a in apa if all_cells[a]['cls'] == 'i'),
    }
    dump(os.path.join(out, 'alignment.json'), obj)
    print(obj)


def mean_sub(cells, z, pa, pb, cls=None, lang=None):
    idx = [k for k, a in enumerate(pa)
           if (cls is None or cells[a]['cls'] == cls) and (lang is None or cells[a]['lang'] == lang)]
    return len(idx), sum(z[pa[k]] * z[pb[k]] for k in idx) / len(idx)


def group_score(tokens, label, seed):
    cells, _ = S.build_cells(tokens, 'hyp')
    pa, pb, _ = S.pairs_of(cells)
    z = [c['z'] for c in cells]
    stat = S.mean_product(z, pa, pb)
    nl = sorted(S.null_stats(z, S.perm_getters(cells, pa, pb, DRAWS, seed), len(pa)))
    p, hits = S.p_value(stat, nl)
    return {'label': label, 'cells': len(cells), 'pairs': len(pa), 'mean_product': stat,
            'p': p, 'hits': hits, 'null_median': (nl[len(nl) // 2 - 1] + nl[len(nl) // 2]) / 2,
            'null_q99': quantile(nl, .99), 'null_max': nl[-1], 'null_mean': sum(nl) / len(nl)}


def phase_score(out):
    cons, tokens = CFG['cons'], CFG['tokens']
    cells = CFG['cells']
    z = [c['z'] for c in cells]
    obj = {'deciding': group_score(cons, 'consensus', 1732)}
    obj['all_tokens'] = group_score(tokens, 'all', 1732)
    obj['consensus_e'] = group_score([t for t in cons if t['cls'] == 'e'], 'e', 1732)
    obj['consensus_i'] = group_score([t for t in cons if t['cls'] == 'i'], 'i', 1732)
    obj['all_e'] = group_score([t for t in tokens if t['cls'] == 'e'], 'e', 1732)
    obj['all_i'] = group_score([t for t in tokens if t['cls'] == 'i'], 'i', 1732)
    obj['disagree'] = None
    dis = [t for t in tokens if not t['cons']]
    dc, _ = S.build_cells(dis, 'hyp')
    dpa, dpb, _ = S.pairs_of(dc)
    obj['disagree'] = {'cells': len(dc), 'pairs': len(dpa)}
    n, v = mean_sub(cells, z, CFG['pa'], CFG['pb'], lang='B')
    obj['consensus_B'] = {'pairs': n, 'mean_product': v}
    n, v = mean_sub(cells, z, CFG['pa'], CFG['pb'], lang='A')
    obj['consensus_A'] = {'pairs': n, 'mean_product': v}
    dump(os.path.join(out, 'score.json'), obj)
    d = obj['deciding']
    print('consensus', round(d['mean_product'], 3), d['p'], d['null_median'], d['null_q99'], d['null_max'])


def phase_nullse(out):
    z = [c['z'] for c in CFG['cells']]
    with mp.get_context('fork').Pool(WORKERS) as pool:
        res = pool.starmap(null_summary, [(9000 + k, z) for k in range(20)])
    cols = list(zip(*res))

    def sd(xs):
        m = sum(xs) / len(xs)
        return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))
    obj = {'seeds': '9000..9019', 'median': [sum(cols[0]) / 20, sd(cols[0])],
           'q99': [sum(cols[1]) / 20, sd(cols[1])], 'max': [sum(cols[2]) / 20, sd(cols[2])]}
    dump(os.path.join(out, 'null_se.json'), obj)
    print(obj)


if __name__ == '__main__':
    phase, dl, out, pairs, table = sys.argv[1:6]
    os.makedirs(out, exist_ok=True)
    setup(dl, pairs, table)
    if phase == 'align':
        phase_align(out)
    elif phase == 'control':
        run_gate('control', 'shared', 17323, 20, out)
    elif phase == 'calibration':
        run_gate('calibration', 'indep', 17321, 20, out)
    elif phase == 'forecast':
        run_gate('forecast', 'shared', 17322, 1000, out)
    elif phase == 'score':
        phase_score(out)
    elif phase == 'nullse':
        phase_nullse(out)
