"""Recount of T140 under the reviewed convention. Usage: t1586_adopted.py DL OUTDIR"""
import collections, csv, json, math, random, sys

from t1586_recount import SEED, mi, oshb, psalms

REPS = 1000
SHUFFLES = 5


def paged(lines, per=30):
    return [lines[i:i + per] for i in range(0, len(lines), per)]


def pair_sets(pages):
    within, across = [], []
    for p in pages:
        for i, line in enumerate(p):
            if i:
                across.append((p[i - 1][-1][-1], line[0][0]))
            within += [(a[-1], b[0]) for a, b in zip(line, line[1:])]
    return within, across


def excess(pairs, seeds):
    a = [x for x, _ in pairs]
    total = 0
    for s in seeds:
        b = [y for _, y in pairs]
        random.Random(s).shuffle(b)
        total += mi(a, b)
    return mi(a, [y for _, y in pairs]) - total / len(seeds)


def one_kept(within, across, sample_seed, shuffle_seeds):
    sub = random.Random(sample_seed).sample(within, len(across))
    return excess(across, shuffle_seeds) / excess(sub, shuffle_seeds)


def kept(pages):
    within, across = pair_sets(pages)
    rng = random.Random(SEED)

    def draw():
        return one_kept(within, across, rng.getrandbits(64),
                        [rng.getrandbits(64) for _ in range(SHUFFLES)])

    own = draw()
    reps = [draw() for _ in range(REPS)]
    mean = sum(reps) / REPS
    sd = math.sqrt(sum((x - mean) ** 2 for x in reps) / (REPS - 1))
    return {'own': own, 'mean': mean, 'sd': sd, 'within': len(within), 'across': len(across),
            'target_seeds': one_kept(within, across, 1, range(SHUFFLES)),
            'q025': sorted(reps)[int(0.025 * REPS)], 'q975': sorted(reps)[int(0.975 * REPS)],
            'share_over_30': sum(x > 0.30 for x in reps) / REPS,
            'share_over_60': sum(x >= 0.60 for x in reps) / REPS}


def entropy(counts):
    n = sum(counts)
    return -math.fsum(c / n * math.log2(c / n) for c in counts if c)


def info(lines, end):
    place, letter = [], []
    for line in lines:
        for i, w in enumerate(line):
            place.append(0 if i == 0 else 2 if i == len(line) - 1 else 1)
            letter.append(w[end])
    return mi(place, letter) / entropy(collections.Counter(letter).values())


def measure(verses):
    lines = [v for v in verses if 3 <= len(v) <= 25]
    flat = [w for l in lines for w in l]
    cuts = paged([flat[i:i + 8] for i in range(0, len(flat), 8)])
    return {'verses': len(lines), 'first': info(lines, 0), 'last': info(lines, -1),
            'kept': kept(paged(lines)), 'cuts': kept(cuts)}


T140 = {'Latin': ('2510', '0.7', '0.6', '22', '164'), 'Hebrew': ('2460', '0.6', '0.6', '17', '71')}
ROW = {'Latin': 'results/t138_141.md:27', 'Hebrew': 'results/t138_141.md:28'}
NAMES = ('verses', 'first_info', 'last_info', 'kept', 'cuts_kept')


def checks(res):
    out = []
    for lang, logged in T140.items():
        r = res[lang]
        values = [r['verses'], 100 * r['first'], 100 * r['last'], r['kept'], r['cuts']]
        for name, target, v in zip(NAMES, logged, values):
            if name == 'verses':
                got, tol, ok = str(v), '0', str(v) == target
            elif name.endswith('info'):
                got, tol = f'{v:.3f}', 'last digit'
                ok = f'{v:.1f}' == target
            else:
                t = 100 * (4 * math.sqrt(2) * v['sd']) + 0.5
                got, tol = f"{100 * v['own']:.2f}", f'{t:.2f}'
                ok = abs(100 * v['own'] - float(target)) <= t
            for label, where in (('report', ROW[lang]), ('F138', 'findings.csv:F138')):
                out.append([f'{lang} {name} ({label})', where, target, got, tol,
                            'yes', 'pass' if ok else 'FAIL'])
    for lang, logged in T140.items():
        for name, target in zip(NAMES[3:], logged[3:]):
            v = res[lang][name.removesuffix('_kept')]
            for label, key in (('reviewed seeds, exploratory', 'target_seeds'), (f'mean of {REPS} draws, exploratory', 'mean')):
                got = f'{100 * v[key]:.2f}'
                out.append([f'{lang} {name} ({label})', ROW[lang], target, got, 'last digit', 'no',
                            '-' if key == 'mean' else 'pass' if f'{100 * v[key]:.0f}' == target else 'FAIL'])
    gates = [('kept <= 30% in either', True, lambda r: r['kept']['own'] <= 0.30, any),
             ('last info >= 1.0% in either', False, lambda r: 100 * r['last'] >= 1.0, any),
             ('kept >= 60% in both', False, lambda r: r['kept']['own'] >= 0.60, all)]
    got = []
    for name, target, f, agg in gates:
        v = agg(f(res[l]) for l in T140)
        got.append(v)
        out.append([name, 'results/t138_141.md:27', str(target), str(v), 'gate', 'yes',
                    'pass' if v == target else 'FAIL'])
    call = 'song-like' if got[0] and got[1] else 'not song-like' if got[2] else 'undecided'
    out.append(['call', 'findings.csv:F138', 'undecided', call, '0', 'yes',
                'pass' if call == 'undecided' else 'FAIL'])
    return out


if __name__ == '__main__':
    dl, out = sys.argv[1:]
    res = {'Latin': measure(psalms(dl + '/bible/Latin.xml')),
           'Hebrew': measure(psalms(dl + '/bible/Hebrew.xml')),
           'Hebrew_oshb': measure(oshb(dl + '/oshb/oshb.zip'))}
    with open(out + '/adopted.json', 'w', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    with open(out + '/checks.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['name', 'file_line', 'T140', 'recount', 'tolerance', 'deciding', 'pass'])
        w.writerows(checks(res))
