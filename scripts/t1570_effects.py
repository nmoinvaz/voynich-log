"""Exploratory: how much each unstated step moves the numbers, one change at a time."""
import collections, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1570_final as F  # noqa: E402

C = collections.Counter
rows = F.chant_rows()
vols = F.sample(rows)
with_text = F.csv.DictReader(open(F.DL + '/cantus/csv/chant.csv', encoding='utf-8'))
pool = [r['volpiano'] for r in with_text if r['volpiano'] and r['full_text_manuscript']]
other = [pool[i] for i in sorted(random.Random(1).sample(range(len(pool)), 1659))]
print('notes written 8 in the sample (dropped by the code):', sum(v.count('8') for v in vols),
      'in', sum('8' in v for v in vols), 'chants')


def blind_orders(words):
    pc = C((a, b) for w in words for a, b in zip(w, w[1:]) if a != b)
    major = total = two = 0
    for (a, b), n in pc.items():
        m = pc.get((b, a), 0)
        if m and a > b:
            continue
        major += max(n, m)
        total += n + m
        two += n + m if min(n, m) / (n + m) >= 0.10 else 0
    return major / total, two / total


ref = {n: F.measures(w)[0] for n, w in F.references(rows).items()}
v = F.voynich('delete')
voy = {L: F.measures([u for p in v[L] for u in p])[0] for L in 'AB'}
code_lo = {k: min(voy['A'][k], voy['B'][k]) - 0.15 * (max(m[k] for m in ref.values()) - min(m[k] for m in ref.values()))
           for k in F.KEYS}
code_hi = {k: max(voy['A'][k], voy['B'][k]) + 0.15 * (max(m[k] for m in ref.values()) - min(m[k] for m in ref.values()))
           for k in F.KEYS}
for level in ('word', 'neume'):
    for coding in ('pitch', 'interval'):
        pages = F.chant(vols, level, coding)
        units = [u for p in pages for u in p]
        m, words = F.measures(units)
        order, two = blind_orders(words)
        cap, F.CAP = F.CAP, 10**9
        full = F.measures(units)[0]
        F.CAP = cap
        o = F.measures([u for p in F.chant(other, level, coding) for u in p])[0]
        n15 = sum(0.85 * min(voy['A'][k], voy['B'][k]) <= m[k] <= 1.15 * max(voy['A'][k], voy['B'][k]) for k in F.KEYS)
        print('Chant %s, %s' % (level, coding))
        print('  blind pair order %.3f (code %.3f); blind two-way %.3f (code %.3f)'
              % (order, m['pair order'], two, m['two-way pairs']))
        print('  score with blind agreement rule %d (code %d)' % (n15, len(F.score(m, code_lo, code_hi))))
        print('  all units instead of first 20000: score %d;' % len(F.score(full, code_lo, code_hi)),
              ' '.join('%s %.3f' % (k, full[k]) for k in F.KEYS))
        print('  blind chant sample: score %d;' % len(F.score(o, code_lo, code_hi)),
              ' '.join('%s %.3f' % (k, o[k]) for k in F.KEYS))
