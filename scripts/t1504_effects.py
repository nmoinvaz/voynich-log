"""Effect of each unstated step, one at a time (exploratory). Usage: t1504_effects.py IVTFF OUT.json"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1504_recount as R  # noqa: E402

CASES = {'reviewed conventions': ('committed', {}), 'rosettes page kept': ('committed', {'ros': False}),
         '<~> splits words': ('committed', {'tilde': False}), 'file order kept on herbal first lines': ('committed', {'rotate': False}),
         'letters in braces deleted': ('old', {})}


def main(path, out):
    res = {'sets': {}, 'one_split_calibration': []}
    for name, (loader, kw) in CASES.items():
        labels, pool = R.load(path, loader, True, **kw)
        res['sets'][name] = [len(labels), len(pool), sum(map(R.is_o, pool)), sum(map(R.is_o, labels)), len(R.oneoffs(labels))]
    labels, pool = R.load(path, 'committed', True)
    counts = R.Counter(pool)
    words = [w for w in pool if R.is_o(w)]
    found = lambda w: R.established(w, counts)
    k = sum(map(R.is_o, labels))
    for seed in range(20):
        r, draw = random.Random(seed), random.Random(seed + 1)
        s = list(words)
        r.shuffle(s)
        a, b = s[:len(s) // 2], s[len(s) // 2:]
        rate = R.rates((w, found(w)) for w in b)
        hits = 0
        for _ in range(1000):
            x = r.sample(a, k)
            hits += R.score(x, [found(w) for w in x], rate, draw)['p'] < .05
        res['one_split_calibration'].append(hits)
    json.dump(res, open(out, 'w'), indent=1)
    print(res)


main(*sys.argv[1:])
