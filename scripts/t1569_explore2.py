"""Count chants and units under candidate sample filters (counts only, no outcome measures)."""
import collections, csv, os, re
csv.field_size_limit(10**9)
p = os.path.expanduser('~/Source/voynich-log/dl/cantus/csv/' + (__import__('sys').argv[1:] or ['chant.csv'])[0])
NOTE = re.compile('[89a-hj-sA-HJ-S()]')
def units(v, sep):
    return [u for u in (''.join(NOTE.findall(x)) for x in re.split(sep, v)) if u]
rows = [r for r in csv.DictReader(open(p, encoding='utf-8')) if r['volpiano']]
def text_words(r):
    t = r['full_text_manuscript'] or r['full_text']
    t = t.split('|')[0]
    return [x for x in re.sub(r'[{\[].*?[}\]]|[#~]', ' ', t).split() if re.search('[a-zA-Z]', x)]
S = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])
for r in rows:
    v = r['volpiano']
    if not v.startswith('1') or '6------6' in v:
        continue
    w = units(v, '-{3,}'); s = units(v, '-{2,}'); n = units(v, '-+')
    if not w:
        continue
    st = (1, len(w), len(s), len(n), v.count('7'), v.count('3') + v.count('4'))
    keys = ['all', ('g', r['genre_id']), ('s', r['siglum']), ('sg', r['siglum'], r['genre_id']), ('so', r['siglum'], r['office_id'])]
    if len(text_words(r)) == len(w):
        keys += ['aligned', ('as', r['siglum']), ('asg', r['siglum'], r['genre_id']), ('ag', r['genre_id'])]
    for k in keys:
        for i, x in enumerate(st):
            S[k][i] += x
print('all', S['all'], 'aligned', S['aligned'])
def d(x): return abs(x[0]-1659)/1659 + abs(x[1]-27778)/27778 + abs(x[2]-64531)/64531 + abs(x[3]-72340)/72340
for k, x in sorted(S.items(), key=lambda kv: d(kv[1]))[:12]:
    print(k, x, round(d(x), 3))
