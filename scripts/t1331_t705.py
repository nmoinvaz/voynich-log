"""T1331: rebuild T707's 'T705 comparison' rows (cross-break and 1→2 on break pages) from the recount parse."""
import sys
from collections import defaultdict

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import t1331_recount as R


def share(records):
    """records: (lang, sect, upper idx, lower idx). Exact E over (lang, sect) pools."""
    pools = defaultdict(lambda: ([], []))
    for lg, sc, u, l in records:
        pools[lg, sc][0].append(u)
        pools[lg, sc][1].append(l)
    o = sum(R.MATCH[u * R.NC + l] for _, _, u, l in records)
    e = 0.0
    for us, ls in pools.values():
        cu, cl = defaultdict(int), defaultdict(int)
        for u in us:
            cu[u] += 1
        for l in ls:
            cl[l] += 1
        e += sum(cu[a] * cl[b] for a, b in R.PAIRIDX) / len(us)
    return len(records), o, e


def main():
    datadir, out = sys.argv[1:3]
    lines = ['| Reading | Scope | Edges | O | E | O/E | Observed-share | Expected-share |', '| --- | --- | --- | --- | --- | --- | --- | --- |']
    conv = R.CONV_BY_STAGE['convention']
    for name in ('ZL3b', 'IT2a'):
        data = R.Data(R.read_pages('%s/%s-n.txt' % (datadir, name), conv), conv)
        paras = []
        for lg in 'AB':
            for pg in data.pages:
                if pg['lang'] == lg:
                    for pa in pg['paras']:
                        paras.append((lg, pg['sect'], pg['page'], pa))
        across = [(lg, sc, pg, R.CI[a[-1][1]], R.CI[b[0][1]])
                  for (lg, sc, pg, a), (l2, _, p2, b) in zip(paras, paras[1:]) if (lg, pg) == (l2, p2)]
        pages = {r[2] for r in across}
        inside = []
        for pg, ed in zip(data.pages, data.edges):
            if pg['page'] in pages:
                inside += [(pg['lang'], pg['sect'], u, l) for u, l, _, _ in ed['1→2']]
        for label, recs in (('Cross-break', [(a, b, u, l) for a, b, _, u, l in across]), ('1→2 on break pages', inside)):
            n, o, e = share(recs)
            lines.append('| %s | %s | %d | %d | %s | %s | %.3f%% | %.3f%% |' % (
                name, label, n, o, R.fmt5(e), R.fmt5(o / e), 100 * o / n, 100 * e / n))
    open(out, 'w').write('\n'.join(lines) + '\n')


main()
