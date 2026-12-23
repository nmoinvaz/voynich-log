"""Compare a T1116 run with T834's published counts and gates. Usage: t1116_compare.py DL RUN OUT.csv"""
import csv
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1116_recount as R

PUB = os.path.join(HERE, '..', 'results', 't834')
SD_DRAWS = 20000  # scripts/t834_nullsd.py


def lines(name):
    with open(os.path.join(PUB, name), encoding='utf-8') as f:
        return f.read().splitlines()


def published_counts():
    out = {}
    log = lines('logs/reader.log')
    for i, line in enumerate(log, 1):
        m = re.match(r'(\w+): paragraphs (\d+), with >= 10 words (\d+); strata used (\d+) holding (\d+) '
                     r'\(dropped (\d+)\)', line)
        if not m:
            continue
        case = f'results/t834/logs/reader.log:{i}'
        for key, v in zip(('paragraphs', 'ten_words', 'strata', 'held', 'dropped'), m.groups()[1:]):
            out[m.group(1), key] = (int(v), case)
        for name, v in re.findall(r"str_\('([^']+)'\): (\d+)", log[i]):
            out[m.group(1), 'stratum ' + name] = (int(v), f'results/t834/logs/reader.log:{i + 1}')
    return out


def my_counts(dl, opt):
    out = {}
    for reading, name in R.READINGS:
        paras = R.paragraphs(os.path.join(dl, name), opt)
        keep, drop = R.strata_of(paras, opt)
        ten = sum(len(p[4]) >= int(opt['minwords']) for p in paras)
        held = sum(map(len, keep.values()))
        out.update({(reading, 'paragraphs'): len(paras), (reading, 'ten_words'): ten,
                    (reading, 'strata'): len(keep), (reading, 'held'): held,
                    (reading, 'dropped'): ten - held})
        out.update({(reading, f'stratum {k[0]}|{k[1]}'): len(v) for k, v in keep.items()})
    return out


def count_rows(pub, mine):
    for key in sorted(set(pub) | set(mine)):
        value, case = pub.get(key, ('', 'results/t834/logs/reader.log'))
        got = mine.get(key, '')
        yield ['count ' + key[1], key[0], value, got, 0, 'pass' if got == value else 'FAIL', case]


def three_se(calls, copies=1000):
    p = calls / copies
    return 3 * math.sqrt(p * (1 - p) * copies)


def gate_row(reading, gate, published, mine, case):
    tol = three_se(published)
    return [gate + ' calls', reading, published, mine, f'{tol:.1f}',
            'pass' if abs(mine - published) <= tol else 'FAIL', case]


def main():
    dl, run, out = sys.argv[1:4]
    opt = dict(R.OPT)
    opt.update(R.T834)
    pub = published_counts()
    mine = my_counts(dl, opt)
    rows = list(count_rows(pub, mine))

    with open(os.path.join(run, 'gates.csv'), encoding='utf-8') as f:
        got = {(r['reading'], r['gate']): r for r in csv.DictReader(f)}
    for i, line in enumerate(lines('gates.csv')[1:], 2):
        reading, gate, _, calls, _, bar, result = line.split(',')
        case = f'results/t834/gates.csv:{i}'
        if gate == 'swap':
            for r in ('ZL3b', 'IT2a'):
                rows.append(['swap flips rho', r, result, got[r, 'swap']['result'], 0,
                             'pass' if got[r, 'swap']['result'] == result else 'FAIL', case])
            continue
        g = got[reading, gate]
        rows.append(gate_row(reading, gate, int(calls), int(g['calls']), case))
        rows.append([gate + ' bar', reading, result, g['result'], bar,
                     'pass' if g['result'] == result else 'FAIL', case])

    with open(os.path.join(run, 'nullsd.csv'), encoding='utf-8') as f:
        sds = {r['reading']: r for r in csv.DictReader(f)}
    for i, line in enumerate(lines('logs/nullsd.log'), 1):
        m = re.match(r'(\w+) \d+ null sd ([0-9.]+)', line)
        if not m:
            continue
        published = float(m.group(2))
        tol = 3 * published / math.sqrt(2 * SD_DRAWS) + .00005
        for kind in ('exact_sd', 'drawn_sd'):
            value = float(sds[m.group(1)][kind])
            rows.append(['null ' + kind, m.group(1), f'{published:.5f}', f'{value:.5f}', f'{tol:.5f}',
                         'pass' if abs(value - published) <= tol else 'FAIL',
                         f'results/t834/logs/nullsd.log:{i}'])

    shifted = gate_row('ZL3b', 'control', 92, 92 + int(three_se(92)) + 1, '')
    wrong = dict(opt, minwords='11')
    bad = [r for r in count_rows(pub, my_counts(dl, wrong)) if r[5] == 'FAIL']
    rows.append(['control: shifted value is rejected', 'ZL3b', 92, shifted[3], shifted[4],
                 'pass' if shifted[5] == 'FAIL' else 'FAIL', ''])
    rows.append(['control: 11-word floor is rejected', 'both', 0, len(bad), 0,
                 'pass' if bad else 'FAIL', ''])

    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['check', 'reading', 'published', 'mine', 'tolerance', 'result', 'case'])
        w.writerows(rows)
    failed = [r for r in rows if r[5] == 'FAIL']
    print(f'{len(rows)} checks, {len(failed)} failed')
    for r in failed:
        print(*r, sep=',')


if __name__ == '__main__':
    R.below_normal()
    main()
