"""T1020: controls, grid, and comparison of the recount with T921's published numbers. Standard library only.
usage: python3 -I -B t1020_checks.py DL_DIR OUT_DIR   (OUT_DIR is results/t1020)"""
import csv, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1020_recount as R

# published values: (cell, words, X_common, X_rare, S) from results/t921/README.md lines 11-14 (3 decimals)
# and 2-decimal values quoted in tasks.csv:1021 and findings.csv:1017
README = {'IT2a-B': (22700, .923, .120, -.804, 'results/t921/README.md:11'),
          'ZL3b-B': (23000, .847, .125, -.722, 'results/t921/README.md:12'),
          'IT2a-A': (11000, .579, .147, -.433, 'results/t921/README.md:13'),
          'ZL3b-A': (11100, .577, .126, -.451, 'results/t921/README.md:14')}
QUOTED = {'ZL3b-B': (.85, .13, -.72), 'IT2a-B': (.92, .12, -.80), 'ZL3b-A': (None, None, -.45), 'IT2a-A': (None, None, -.43)}
SCORES = {'IT2a-A': 2, 'IT2a-B': 3, 'ZL3b-A': 4, 'ZL3b-B': 5}  # results/t921/scores.csv line numbers


def r3(x):
    return round(x + (1e-12 if x >= 0 else -1e-12), 3)


def r2(x):
    return round(x + (1e-12 if x >= 0 else -1e-12), 2)


def main():
    dl, out = sys.argv[1], sys.argv[2]
    rows = []

    def add(check, case, expected, got, ok, where='', note=''):
        rows.append([check, case, expected, got, 'pass' if ok else ('flag' if ok is None else 'FAIL'), where, note])

    # controls first
    c = dict(R.PRIMARY)
    c.update(R.CONVENTIONS['T865'])
    cases = [("a.b,c<->d.e", dict(R.PRIMARY), ['a', 'b', 'c', 'd', 'e']),
             ("a.[cth:oto]res.x", dict(R.PRIMARY), ['a', 'cthres', 'x']),
             ("o.{c'y}.sh", dict(R.PRIMARY), ['o', 'cy', 'sh']),
             ("o.{c'y}.sh", c, ['o', 'sh']),
             ("<%>ab.cd<!bar over o>.q?x<$>", c, ['ab', 'cd']),
             ("ab<~>cd", dict(R.PRIMARY, gap='join'), ['abcd'])]
    for text, conv, want in cases:
        got = R.tokenize(text, conv)
        add('control tokenizer', text, want, got, got == want)
    # toy text: planted burst type; exact null vs 2000-shuffle estimate
    rng = random.Random('t1020-toy')
    vocab = ['w%d' % i for i in range(400)]
    toy = []
    for wi in range(60):
        toy += [rng.choice(vocab[:30]) if rng.random() < .5 else rng.choice(vocab) for _ in range(100)]
    toy = toy[:6000]
    res, _ = R.band_stats(toy, R.PRIMARY)
    cnt = {}
    for w in toy:
        cnt[w] = cnt.get(w, 0) + 1
    first = {}
    for i, w in enumerate(toy):
        first.setdefault(w, i)
    ranked = sorted(cnt, key=lambda w: (-cnt[w], first[w]))
    band = ranked[:20]
    acc = 0.0
    w2 = list(toy)
    n = 2000
    for _ in range(n):
        rng.shuffle(w2)
        wc = {t: [0] * 60 for t in band}
        for i, w in enumerate(w2):
            if w in wc:
                wc[w][i // 100] += 1
        f = 0
        for t in band:
            m = sum(wc[t]) / 60
            f += (sum((v - m) ** 2 for v in wc[t]) / 60) / m
        acc += f / len(band)
    mc = acc / n
    add('control exact null', 'toy 6000 words, common band, mean Fano', fmt(res['common_null']), fmt(mc),
        abs(mc - res['common_null']) < .005)
    # shuffle control: shuffled manuscript cell has X near 0 (exact null unbiased)
    streams = R.read_cell(os.path.join(dl, 'ivtff', 'ZL3b-n.txt'), c)
    ws = streams['B'][:23000]
    rng = random.Random('t1020-shuf')
    xs = []
    for _ in range(20):
        s2 = list(ws)
        rng.shuffle(s2)
        r, _ = R.band_stats(s2, c)
        xs.append((r['common_X'], r['rare_X']))
    mxc = sum(x[0] for x in xs) / 20
    mxr = sum(x[1] for x in xs) / 20
    add('control shuffled cell', 'ZL3b-B words shuffled 20 times: mean X_common and X_rare', '|X| < .03',
        '%.4f %.4f' % (mxc, mxr), abs(mxc) < .03 and abs(mxr) < .03)
    if any(r[4] == 'FAIL' for r in rows):
        write(out, rows, None)
        print('control failed')
        return

    # manuscript, T865 convention
    grid = []
    for name in ['T865']:
        cv = dict(R.PRIMARY)
        cv.update(R.CONVENTIONS[name])
        for label, fn in R.CELLS:
            streams = R.read_cell(os.path.join(dl, 'ivtff', fn), cv)
            for lang in ('B', 'A'):
                r, _ = R.band_stats(streams[lang], cv)
                cell = label + '-' + lang
                N, xc, xr, s, where = README[cell]
                add('words', cell, N, r['N'], r['N'] == N, where)
                add('windows', cell, N // 100, r['W'], r['W'] == N // 100, where, 'windows implied by words / 100')
                add('types', cell, 'not stated by T921', r['types'], None, '', 'reported only')
                for q, got, exp in (('X_common', r['common_X'], xc), ('X_rare', r['rare_X'], xr), ('S', r['S'], s)):
                    add(q + ' 3dp', cell, '%.3f' % exp, '%.3f' % r3(got), r3(got) == exp, where, 'unrounded %.6f' % got)
                sc = [l for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 't921', 'scores.csv'))][SCORES[cell] - 1].split(',')
                add('X_common 4dp', cell, sc[2], '%.4f' % got_if(r, 'common_X'), '%.4f' % got_if(r, 'common_X') == sc[2],
                    'results/t921/scores.csv:%d' % SCORES[cell])
                add('X_rare 4dp', cell, sc[3], '%.4f' % got_if(r, 'rare_X'), '%.4f' % got_if(r, 'rare_X') == sc[3],
                    'results/t921/scores.csv:%d' % SCORES[cell])
                add('S 4dp', cell, sc[4], '%.4f' % got_if(r, 'S'), '%.4f' % got_if(r, 'S') == sc[4],
                    'results/t921/scores.csv:%d' % SCORES[cell])
                qc, qr, qs = QUOTED[cell]
                for q, got, exp, loc in (('X_common 2dp', r['common_X'], qc, 'tasks.csv:1021 findings.csv:1017'),
                                         ('X_rare 2dp', r['rare_X'], qr, 'tasks.csv:1021 findings.csv:1017'),
                                         ('S 2dp', r['S'], qs, 'tasks.csv:1021 findings.csv:1017')):
                    if exp is None:
                        continue
                    ok = r2(got) == exp
                    edge = abs(abs(got) * 1000 - round(abs(got) * 1000)) < 1e-9 or abs(round(abs(got) * 200) / 200 - abs(got)) < .0005
                    add(q, cell, '%.2f' % exp, '%.2f' % r2(got), True if ok else (None if edge and abs(r3(got) - exp) < .0051 else False),
                        loc, 'unrounded %.6f; 3dp %.3f' % (got, r3(got)))
                grid.append((name, cell, r))
    write(out, rows, grid)


def got_if(r, k):
    return r[k] + (1e-12 if r[k] >= 0 else -1e-12)


def fmt(x):
    return '%.6f' % x


def write(out, rows, grid):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['check', 'case', 'expected', 'got', 'result', 'file:line', 'note'])
        w.writerows(rows)
    print(sum(1 for r in rows if r[4] == 'pass'), 'pass', sum(1 for r in rows if r[4] == 'flag'), 'flag',
          sum(1 for r in rows if r[4] == 'FAIL'), 'FAIL')


if __name__ == '__main__':
    main()
