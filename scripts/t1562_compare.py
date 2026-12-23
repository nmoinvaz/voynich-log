"""T1562: check T387's report against the recount.
Usage: t1562_compare.py REPORT.md RECOUNT.json OUT_CSV [--mutate]   (exit 1 when a deciding row fails)
       t1562_compare.py --toggles BASE.json OUT_CSV NAME@RECOUNT.json ..."""
import csv, json, re, sys

NAMES = {'Regimen': 'Regimen', 'Bible Latin': 'Bible', 'Pliny': 'Pliny', 'Macer': 'Macer',
         'Voynich ZL': 'ZL', 'Voynich IT2a': 'IT2a', 'Regimen, its own verse lines': 'Regimen',
         'Macer, its own verse lines': 'Macer'}
FIELDS = ['target_at', 'text', 'L', 'quantity', 'target', 'own', 'tolerance', 'result', 'deciding']
REPORT = 'results/t387/t387.md'


def name(cell):
    return NAMES[cell] if cell in NAMES else NAMES[re.sub(r' \(.*', '', cell)]


def tables(path):
    """(kind, line number, cells) for every data row of the report"""
    kind = None
    with open(path, encoding='utf-8') as fh:
        for n, line in enumerate(fh, 1):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if not line.startswith('|') or set(line) <= set('|-: \n'):
                continue
            if cells[0] == 'Text':
                kind = 'bump' if cells[1] == 'Words' else 'lags' if cells[1] == 'L' else 'lines'
                continue
            yield kind, n, cells


def check(path, res, mutate):
    rows, z = [], {}

    def add(at, text, L, quantity, target, own, tol, deciding=True):
        ok = target == own if tol is None else abs(float(target) - float(own)) <= tol + 1e-12
        rows.append(dict(target_at='%s:%s' % (REPORT, at), text=text, L=L, quantity=quantity, target=target,
                         own=own if isinstance(own, (int, str)) else '%.5f' % own,
                         tolerance='exact' if tol is None else '%.5f' % tol,
                         result='pass' if ok else 'FAIL', deciding='yes' if deciding else 'no'))

    for kind, n, c in tables(path):
        text = name(c[0])
        if kind == 'bump':
            words, L, lag = int(c[1].replace(',', '')), c[2], int(c[6])
            if mutate:
                words, lag = words + 1, lag + 1
            t = res['texts'][text]
            v = t['L'][L]
            if L == '2':
                add(n, text, L, 'words', words, t['words'], None)
            for k in (1, 2, 3):
                add(n, text, L, 'r(%d), bump table' % k, c[2 + k], v['r'][str(k)], 4 * v['r_se'][str(k)] + .005)
            add(n, text, L, 'bump lag', lag, v['lag'], None)
            add(n, text, L, 'bump B', c[7], v['B'], 4 * v['B_se'] + .0005)
            add(n, text, L, 'bump z', c[8], v['z'], 4 * v['z_se'] * (1 + 1 / v['batches']) ** .5 + .05)
            z[text, L] = (float(c[8]), v['z'], n)
        elif kind == 'lags':
            L = c[1]
            v = res['texts'][text]['L'][L]
            for k in range(1, 15):
                add(n, text, L, 'r(%d)' % k, c[1 + k], v['r'][str(k)], 4 * v['r_se'][str(k)] + .005)
        else:
            L = c[2]
            v = res['line_end']['%s/%s' % (text, L)]
            add(n, text, L, 'line-end lines', int(c[1].replace(',', '')), v['lines'], None, False)
            add(n, text, L, 'line-end ratio', c[3], v['ratio'], 4 * v['ratio_se'] + .005, False)
            add(n, text, L, 'line-end z', c[4], v['z'], 4 * v['z_se'] * (1 + 1 / v['batches']) ** .5 + .05, False)

    usable = {'target': [], 'own': []}
    for L in '23':
        passed = {'target': True, 'own': True}
        for text, high in (('Regimen', True), ('Bible', False), ('Pliny', False)):
            t, o, n = z[text, L]
            gate = {side: (x >= 5) if high else (x < 3) for side, x in (('target', t), ('own', o))}
            add(n, text, L, 'gate z %s' % ('>= 5' if high else '< 3'), *('pass' if gate[s] else 'fail' for s in ('target', 'own')), None)
            passed = {s: passed[s] and gate[s] for s in passed}
        for s in passed:
            if passed[s]:
                usable[s].append(L)
    call = {s: 'control-failed' if not u else 'a usable L' for s, u in usable.items()}
    add('100', 'all', '-', 'call', call['target'], call['own'], None)

    flat = [res['texts'][t]['L'][L]['r'][str(k)] for t in ('ZL', 'IT2a') for L in '23' for k in range(1, 15)]
    add('F394', 'ZL, IT2a', '2,3', 'prose: r(k) minimum, lags 1-14', '1.00', min(flat), .005, False)
    add('F394', 'ZL, IT2a', '2,3', 'prose: r(k) maximum, lags 1-14', '1.12', max(flat), .005, False)
    for text in ('ZL', 'IT2a'):
        for L in '23':
            lag = res['texts'][text]['L'][L]['lag']
            add('F394', text, L, 'prose: bump lag within 9-11', 'yes', 'yes' if 9 <= lag <= 11 else 'no', None, False)
    return rows


def write(path, fields, rows):
    with open(path, 'w', encoding='utf-8', newline='') as fh:
        w = csv.DictWriter(fh, fields, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def load(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def verdict(texts):
    """usable L and the call, by the gate and outcome rule of the T387 row"""
    z = lambda t, L: texts[t]['L'][L]['z']
    usable = [L for L in '23' if z('Regimen', L) >= 5 and z('Bible', L) < 3 and z('Pliny', L) < 3]
    if not usable:
        return usable, 'control-failed'
    if any(all(z(t, L) >= 5 and 4 <= texts[t]['L'][L]['lag'] <= 12 for t in ('ZL', 'IT2a')) for L in usable):
        return usable, 'supported'
    if all(z(t, L) < 3 for L in usable for t in ('ZL', 'IT2a')):
        return usable, 'refuted'
    return usable, 'undecided'


def toggles(argv):
    base, out, rows = load(argv[0]), argv[1], []
    for arg in argv[2:]:
        label, path = arg.split('@', 1)
        texts = load(path)['texts']
        usable, call = verdict({**base['texts'], **texts})
        for text, t in texts.items():
            for L, v in t['L'].items():
                b = base['texts'][text]['L'][L]
                rows.append(dict(toggle=label, text=text, L=L, words=t['words'], base_words=base['texts'][text]['words'],
                                 lag=v['lag'], base_lag=b['lag'], B='%.4f' % v['B'], base_B='%.4f' % b['B'],
                                 z='%.2f' % v['z'], base_z='%.2f' % b['z'], usable_L=' '.join(usable) or 'none', call=call))
    write(out, list(rows[0]), rows)


def main(argv):
    if argv[0] == '--toggles':
        return toggles(argv[1:])
    mutate = '--mutate' in argv
    rows = check(argv[0], load(argv[1]), mutate)
    write(argv[2], FIELDS, rows)
    for deciding in ('yes', 'no'):
        part = [r for r in rows if r['deciding'] == deciding]
        print('deciding' if deciding == 'yes' else 'not deciding', len(part), 'rows,',
              sum(r['result'] == 'FAIL' for r in part), 'fail')
    for r in rows:
        if r['result'] == 'FAIL' and not mutate:
            print('  FAIL', r['target_at'], r['text'], r['L'], r['quantity'], r['target'], r['own'], r['deciding'])
    return int(any(r['result'] == 'FAIL' and r['deciding'] == 'yes' for r in rows))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
