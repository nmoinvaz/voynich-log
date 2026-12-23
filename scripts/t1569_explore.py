"""List per-source counts of Cantus chants with melody, to locate the reported sample."""
import collections, csv, os, re
csv.field_size_limit(10**9)
p = os.path.expanduser('~/Source/voynich-log/dl/cantus/csv/chant.csv')
full = collections.Counter(); any_ = collections.Counter(); w = collections.Counter()
for r in csv.DictReader(open(p, encoding='utf-8')):
    v = r['volpiano']
    if not v:
        continue
    k = (r['source_id'], r['siglum'])
    any_[k] += 1
    if '6------6' not in v and len(v) > 20:
        full[k] += 1
        w[k] += len([x for x in re.split('-{3,}', v) if re.search('[89a-zA-Z()]', x)])
for k, n in any_.most_common(15):
    print(k, n, full[k], w[k])
