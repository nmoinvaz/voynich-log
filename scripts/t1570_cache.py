"""Compare the recount's reference measures with the committed compare8 cache."""
import csv, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(ROOT + '/results/compare8_cache.json'))
logged = {n: m for n, m in data['ref'].items()}
logged.update({'Voynich ' + L: m for L, m in data['voy'].items()})
vals = {r['name']: r['value'] for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))}
diff = []
for n, m in logged.items():
    for k, v in m.items():
        key = '%s,%s' % (n if n.startswith('Voynich') else 'ref,' + n, k)
        if abs(float(vals[key]) - v) > 5e-7:
            diff.append((n, k, v, float(vals[key])))
print(sum(map(len, logged.values())), 'cached values,', len(diff), 'differ')
for d in diff:
    print(*d)
