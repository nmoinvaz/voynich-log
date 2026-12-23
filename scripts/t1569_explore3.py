"""Search per-source length filters for the reported chant count and word count (counts only)."""
import collections, csv, os, re
csv.field_size_limit(10**9)
p = os.path.expanduser('~/Source/voynich-log/dl/cantus/csv/chant.csv')
NOTE = re.compile('[89a-hj-sA-HJ-S]')
G = collections.defaultdict(list)
for r in csv.DictReader(open(p, encoding='utf-8')):
    v = r['volpiano']
    if not v:
        continue
    w = [u for u in re.split('-{3,}', v) if NOTE.search(u)]
    f = (v.startswith('1'), '6------6' not in v, '7' in v, bool(r['full_text']))
    for k in ('all', r['siglum'], r['genre_id'], (r['siglum'], r['genre_id'])):
        G[k].append((len(w), f))
tests = {'any': lambda f: True, 'clef': lambda f: f[0], 'complete': lambda f: f[1], 'clef+complete': lambda f: f[0] and f[1],
         'lines': lambda f: f[2], 'lines+complete': lambda f: f[1] and f[2], 'text+complete': lambda f: f[1] and f[3]}
res = []
for k, L in G.items():
    if len(L) < 1659:
        continue
    for tn, t in tests.items():
        S = [n for n, f in L if t(f)]
        for lo in range(0, 41):
            T = [n for n in S if n >= lo]
            if len(T) < 1500:
                break
            res.append((abs(len(T) - 1659) / 1659 + abs(sum(T) - 27778) / 27778, str(k), tn, lo, len(T), sum(T)))
for x in sorted(res)[:10]:
    print(x)
