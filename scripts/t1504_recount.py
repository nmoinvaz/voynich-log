"""T1504 recount of T627 from its stated rule. Usage: t1504_recount.py IVTFF old|committed OUT.json"""
import json, random, re, statistics as st, sys
from collections import Counter

LOCUS = re.compile(r'^<f[^.>,]+\.\d+,.([A-Za-z])[^>]*>\s*(.*)$')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
SHARES = [0.30] + [s / 100 for s in range(35, 101, 5)]


def load(path, loader):
    pool, labels = [], []
    for line in open(path, encoding='utf-8', errors='replace'):
        m = LOCUS.match(line.rstrip('\n'))
        if not m or m[1] not in 'PL':
            continue
        t = re.sub(r'<!.*?>', '', m[2])
        t = t.replace('<->', '.').replace('<~>', '.')
        t = re.sub(r'<.*?>', '', t)
        t = re.sub(r'\[([^\]:]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'\{[^}]*\}', '', t) if loader == 'old' else t.replace('{', '').replace('}', '')
        raw = [w for w in re.split(r'[.\s]+', t.replace(',', '')) if w]
        good = [tuple(GLYPH.findall(w)) for w in raw if re.fullmatch('[a-z]+', w)]
        if m[1] == 'P':
            pool += good
        elif len(good) == len(raw):
            labels += good
    return labels, pool


def is_o(w):
    return len(w) >= 2 and w[0] == 'o'


def established(w, counts, minus=None):
    r = w[1:]
    return len(r) >= 3 and counts[r] - (minus[r] if minus else 0) >= 5


def oneoffs(words):
    return [w for w, c in Counter(words).items() if c == 1 and is_o(w)]


def rates(pairs):
    hit, tot = Counter(), Counter()
    for w, f in pairs:
        for k in (min(len(w), 9), 'all'):
            tot[k] += 1
            hit[k] += f
    return {k: hit[k] / tot[k] for k in tot}


def score(words, found, rate, rng):
    n = len(words)
    share = sum(found) / n
    cells = Counter(k if (k := min(len(w), 9)) in rate else 'all' for w in words)
    draws = sorted(sum(rng.binomialvariate(k, rate[c]) for c, k in cells.items()) / n for _ in range(1000))
    med = st.median(draws)
    return {'n': n, 'found': share, 'median': med, 'p': (1 + sum(d >= share for d in draws)) / 1001, 'diff': share - med}


def mean_sd(x):
    return {'mean': st.mean(x), 'sd': st.stdev(x), 'n': len(x)}


def main(path, loader, out):
    labels, pool = load(path, loader)
    counts = Counter(pool)
    running_o = [w for w in pool if is_o(w)]
    lab_o = [w for w in labels if is_o(w)]
    res = {'loader': loader, 'label_tokens': len(labels), 'pool': len(pool), 'running_o': len(running_o),
           'label_o': len(lab_o), 'label_o_oneoffs': len(oneoffs(labels))}
    res['established_running_o'] = sum(established(w, counts) for w in running_o) / len(running_o)
    res['recurring_running_o_t613'] = sum(counts[w[1:]] >= 1 for w in running_o) / len(running_o)

    rng = random.Random(627)
    pairs, per_n, per_share = [], [], []
    for _ in range(1000):
        s = rng.sample(pool, 964)
        c = Counter(s)
        got = [(w, established(w, counts, c)) for w in oneoffs(s)]
        pairs += got
        per_n.append(len(got))
        per_share.append(sum(f for _, f in got) / len(got))
    res['null_oneoff_n'] = mean_sd(per_n)
    res['null_oneoff_share'] = mean_sd(per_share)
    res['null_oneoff_share_pooled'] = sum(f for _, f in pairs) / len(pairs)
    tok_rate = rates((w, established(w, counts)) for w in running_o)
    one_rate = rates(pairs)
    draw = random.Random(6270)

    res['power'] = {}
    for share in SHARES:
        need = round(share * 964)
        trials, eligible, short, est_plant = [], [], [], []
        for i in range(20):
            r = random.Random(6273 + i)
            s = r.sample(pool, 964)
            ok = [j for j, w in enumerate(s) if ('o',) + w not in counts]
            eligible.append(len(ok))
            if len(ok) < need:
                continue
            c = Counter(s)
            planted = list(s)
            picks = r.sample(ok, need)
            for j in picks:
                planted[j] = ('o',) + s[j]
            short.append(sum(len(s[j]) < 3 for j in picks) / need)
            est_plant.append(sum(established(planted[j], counts, c) for j in picks) / need)
            row = {}
            for name, words, rate in (('tokens', [w for w in planted if is_o(w)], tok_rate),
                                      ('oneoffs', oneoffs(planted), one_rate)):
                row[name] = score(words, [established(w, counts, c) for w in words], rate, draw)
            trials.append(row)
        cell = {'eligible_min': min(eligible), 'eligible_mean': st.mean(eligible), 'need': need}
        if len(trials) < 20:
            cell['infeasible'] = 20 - len(trials)
        else:
            cell['detected'] = {k: sum(t[k]['p'] < .01 for t in trials) for k in ('tokens', 'oneoffs')}
            cell['diff'] = {k: mean_sd([t[k]['diff'] for t in trials]) for k in ('tokens', 'oneoffs')}
            cell['count'] = {k: mean_sd([t[k]['n'] for t in trials]) for k in ('tokens', 'oneoffs')}
            cell['short_remainder_share'] = st.mean(short)
            cell['planted_established_share'] = st.mean(est_plant)
        res['power'][f'{share:.2f}'] = cell
    passing = [float(k) for k, v in res['power'].items() if 'detected' in v and min(v['detected'].values()) >= 18]
    res['smallest_share'] = min(passing) if passing else None

    shuffled = list(running_o)
    random.Random(6271).shuffle(shuffled)
    a, b = shuffled[:len(shuffled) // 2], shuffled[len(shuffled) // 2:]
    b_rate = rates((w, established(w, counts)) for w in b)
    r = random.Random(6271 * 10)
    hits = 0
    for _ in range(1000):
        s = r.sample(a, len(lab_o))
        hits += score(s, [established(w, counts) for w in s], b_rate, draw)['p'] < .05
    res['calibration_halves'] = hits
    r = random.Random(6272)
    hits, ns = 0, []
    for _ in range(1000):
        s = r.sample(pool, 964)
        c = Counter(s)
        words = oneoffs(s)
        ns.append(len(words))
        hits += score(words, [established(w, counts, c) for w in words], one_rate, draw)['p'] < .05
    res['calibration_oneoffs'] = hits
    res['calibration_oneoff_n'] = mean_sd(ns)
    json.dump(res, open(out, 'w'), indent=1)


main(*sys.argv[1:])
