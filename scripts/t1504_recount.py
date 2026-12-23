"""T1504 recount of T627 from its stated rule. Usage: t1504_recount.py IVTFF old|committed OUT.json [own|target]
Without the last argument: the blind pass. With it: the reviewed code's conventions, under this recount's seeds or its seeds."""
import json, random, re, statistics as st, sys
from collections import Counter

LOCUS = re.compile(r'^<f[^.>,]+\.\d+,.([A-Za-z])[^>]*>\s*(.*)$')
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
SHARES = [0.30] + [s / 100 for s in range(35, 101, 5)]


def load(path, loader, reviewed, ros=None, tilde=None, rotate=None):
    ros, tilde, rotate = (reviewed if x is None else x for x in (ros, tilde, rotate))
    pool, labels, herbal, seen = [], [], set(), set()
    for line in open(path, encoding='utf-8', errors='replace'):
        head = re.match(r'<(f\w+)>\s+<!(.*)>', line)
        if head and '$I=H' in re.findall(r'\$I=\w', head[2]):
            herbal.add(head[1])
        m = LOCUS.match(line.rstrip('\n'))
        if not m or m[1] not in 'PL' or ros and not re.match(r'<f\d+[rv]\d?\.', line):
            continue
        t = re.sub(r'<!.*?>', '', m[2])
        t = t.replace('<->', '.')
        if not tilde:
            t = t.replace('<~>', '.')
        t = re.sub(r'<.*?>', '', t)
        t = re.sub(r'\[([^\]:]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'\{[^}]*\}', '', t) if loader == 'old' else t.replace('{', '').replace('}', '')
        raw = [w for w in re.split(r'[.\s]+', t.replace(',', '')) if w]
        good = [tuple(GLYPH.findall(w)) for w in raw if re.fullmatch('[a-z]+', w)]
        if m[1] == 'P':
            page = line[1:line.index('.')]
            if rotate and page in herbal and page not in seen:
                seen.add(page)
                if raw and re.fullmatch('[a-z]+', raw[0]):
                    good = good[1:] + good[:1]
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
    return {'n': n, 'found': share, 'median': med, 'lo': draws[25], 'hi': draws[975], 'p': (1 + sum(d >= share for d in draws)) / 1001, 'diff': share - med}


def mean_sd(x):
    return {'mean': st.mean(x), 'sd': st.stdev(x), 'n': len(x)}


def main(path, loader, out, mode=None):
    labels, pool = load(path, loader, bool(mode))
    n = len(labels) if mode else 964
    counts = Counter(pool)
    running_o = [w for w in pool if is_o(w)]
    lab_o = [w for w in labels if is_o(w)]
    trial_seed, halves_seed, fresh_seed = (6270, 6271, 6273) if mode == 'target' else (6273, 6271, 6272)
    res = {'loader': loader, 'mode': mode or 'blind', 'label_tokens': len(labels), 'pool': len(pool), 'running_o': len(running_o),
           'label_o': len(lab_o), 'label_o_oneoffs': len(oneoffs(labels))}
    res['established_running_o'] = sum(established(w, counts) for w in running_o) / len(running_o)
    res['recurring_running_o_t613'] = sum(counts[w[1:]] >= 1 for w in running_o) / len(running_o)

    rng = random.Random(627)
    pairs, per_n, per_share = [], [], []
    for _ in range(1000):
        s = rng.sample(pool, n)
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
        need = round(share * n)
        trials, eligible, short, est_plant = [], [], [], []
        for i in range(20):
            r = random.Random(trial_seed + i)
            if mode == 'target':
                draw = random.Random(trial_seed + i + 500000)
            s = r.sample(pool, n)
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
        if share == .30:
            res['trials30'] = trials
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
    if not mode:
        random.Random(6271).shuffle(shuffled)
    r = random.Random(halves_seed if mode else 62710)
    if mode == 'target':
        draw = random.Random(6272)
    hits = 0
    for i in range(1000):
        if mode:
            shuffled = list(running_o)
            r.shuffle(shuffled)
        if mode or i == 0:
            a, b = shuffled[:len(shuffled) // 2], shuffled[len(shuffled) // 2:]
            b_rate = rates((w, established(w, counts)) for w in b)
        s = r.sample(a, len(lab_o))
        hits += score(s, [established(w, counts) for w in s], b_rate, draw)['p'] < .05
    res['calibration_halves'] = hits
    r = random.Random(fresh_seed)
    hits, ns = 0, []
    for _ in range(1000):
        s = r.sample(pool, n)
        c = Counter(s)
        words = oneoffs(s)
        ns.append(len(words))
        hits += score(words, [established(w, counts, c) for w in words], one_rate, draw)['p'] < .05
    res['calibration_oneoffs'] = hits
    res['calibration_oneoff_n'] = mean_sd(ns)
    res['short_natural_o'] = sum(len(w) <= 3 for w in running_o) / len(running_o)
    res['short_running'] = sum(len(w) < 3 for w in pool) / len(pool)
    json.dump(res, open(out, 'w'), indent=1)


if __name__ == '__main__':
    main(*sys.argv[1:])
