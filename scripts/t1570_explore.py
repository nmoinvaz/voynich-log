import csv, sys, collections, os, re
csv.field_size_limit(10**9)
rows = list(csv.DictReader(open(os.path.expanduser('~/Source/voynich-log/dl/cantus/csv/chant.csv'), encoding='utf-8')))
print(len(rows), sum(bool(r['volpiano']) for r in rows))
have = [r for r in rows if r['volpiano'] and r['full_text_manuscript']]
print('vol+ms', len(have))
c = collections.Counter(r['source_id'] for r in have)
print(c.most_common(25))
def complete(r):
    return '-' in r['volpiano'] and len(r['volpiano']) > 20
c2 = collections.Counter(r['source_id'] for r in have if complete(r))
print([x for x in c.items() if 1600 <= x[1] <= 1720], [x for x in c2.items() if 1600 <= x[1] <= 1720])
c3 = collections.Counter(r['source_id'] for r in rows if r['volpiano'])
print([x for x in c3.items() if 1600 <= x[1] <= 1720], c3.most_common(10))

def twords(t):
    return [w for w in t.split() if w not in ('|',) and not w.startswith('~')]
def vwords(v):
    return [w for w in re.split(r'---+', v) if re.search(r'[a-hj-sA-HJ-S89()]', w)]
def lat(r):
    return r['full_text_manuscript'] or ''
tests = {
 'align': lambda r: len(twords(lat(r))) == len(vwords(r['volpiano'])),
 'starts1': lambda r: r['volpiano'].startswith('1---'),
 'no#': lambda r: '#' not in lat(r) and '~' not in lat(r) and '{' not in lat(r) and '6------6' not in r['volpiano'],
 'barline': lambda r: '3' in r['volpiano'],
 'line': lambda r: '7' in r['volpiano'],
}
for name, f in tests.items():
    n = collections.Counter(r['source_id'] for r in have if f(r))
    print(name, sum(n.values()), [x for x in n.items() if 1640 <= x[1] <= 1680])
