import sys, json, itertools, multiprocessing as mp
sys.path.insert(0, '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work')
from common import parse, metrics, sign_rank, W
def configs(name):
    ranked, _ = sign_rank(name); top = ranked[:16]; out = []
    marksets = [((s,), 'count') for s in top] + [(p, m) for p in itertools.combinations(top, 2) for m in ('count', 'type')]
    for ms, mode in marksets:
        for before in (True, False):
            for z in [()] + [(s,) for s in top if s not in ms]:
                out.append(dict(marks=ms, mode=mode, before=before, nulls=z, splitbench=False, named=''))
    if name in ('voynich', 'surrogate'):
        G = ('k', 't', 'p', 'f')
        for mode in ('count', 'type'):
            for before in (True, False):
                out.append(dict(marks=G, mode=mode, before=before, nulls=(), splitbench=False, named=f'gallows {mode} {"before" if before else "after"}'))
                out.append(dict(marks=G, mode=mode, before=before, nulls=(), splitbench=True, named=f'gallows split from benches {mode} {"before" if before else "after"}'))
        out.append(dict(marks=('e',), mode='count', before=True, nulls=('n', 'r', 'l', 'i', 'q'), splitbench=False, named='e-runs, nulls n r l i q'))
    return out
def run(job):
    name, cfg = job
    m = metrics(parse(name, cfg['marks'], cfg['mode'], cfg['before'], cfg['nulls'], cfg['splitbench']))
    return dict(text=name, **cfg, **m)
if __name__ == '__main__':
    names = sys.argv[1:]
    jobs = [(n, c) for n in names for c in configs(n)]
    print('configs', {n: sum(1 for j in jobs if j[0] == n) for n in names}, flush=True)
    with mp.get_context('fork').Pool(10) as pool:
        res = pool.map(run, jobs, chunksize=8)
    json.dump(res, open(W + 'stage1.json', 'w'))
    for n in names:
        r = [x for x in res if x['text'] == n]
        sel = sorted(r, key=lambda x: (x['k99'] > 30, -x['h2']))[:8]
        print(f'\n== {n}: {len(r)} parsings, {sum(x["k99"] <= 30 for x in r)} with K99<=30, {sum(x["k99"] <= 30 and x["h2"] >= 3.1 for x in r)} also H2>=3.1')
        for x in sel + [x for x in r if x['named']]:
            print(f'  {x["named"] or "top"} marks={"".join(x["marks"])} {x["mode"]} {"before" if x["before"] else "after"} nulls={"".join(x["nulls"])} split={x["splitbench"]} K99={x["k99"]} H2={x["h2"]} fill={x["fill"]} units={x["units"]}')
