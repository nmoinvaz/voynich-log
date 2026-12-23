"""Judge the recount against T405's report and F429 under the plan's tolerances.
Usage: t1480_compare.py REPO OUTDIR"""
import csv, json, math, os, sys
from fractions import Fraction

TEXTS = {"Latin in the Voynich's lines": 'latin', "Latin, closing register planted in last lines": 'planted',
         'Voynich ZL A': 'ZL A', 'Voynich ZL B': 'ZL B', 'Voynich IT A': 'IT A', 'Voynich IT B': 'IT B'}
DECIDING = ('latin', 'planted', 'ZL A', 'ZL B')
REPORT, LEDGER = 'results/t405/t405.md', 'findings.csv'


def targets(repo):
    """(text, test, quantity, printed target, file:line)."""
    out = []
    with open(os.path.join(repo, REPORT), encoding='utf-8') as f:
        for n, line in enumerate(f, 1):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if cells[0] not in TEXTS:
                continue
            name, ref = TEXTS[cells[0]], f'{REPORT}:{n}'
            out.append((name, '-', 'paragraphs', cells[1], ref))
            for test, at in (('last', 2), ('first', 5)):
                for k, q in enumerate(('observed', 'null', 'p')):
                    out.append((name, test, q, cells[at + k], ref))
    with open(os.path.join(repo, LEDGER), encoding='utf-8') as f:
        ref = next(f'{LEDGER}:{n}' for n, line in enumerate(f, 1) if line.startswith('F429,'))
    for name, test, q, v in (
            ('latin', 'last', 'observed', '.317'), ('latin', 'last', 'null', '.273'), ('latin', 'last', 'p', '.002'),
            ('ZL A', 'last', 'observed', '.380'), ('ZL A', 'last', 'null', '.315'), ('ZL A', 'last', 'p', '.002'),
            ('ZL B', 'last', 'observed', '.268'), ('ZL B', 'last', 'null', '.222'), ('ZL B', 'last', 'p', '.002'),
            ('latin', 'first', 'p', '.285'), ('ZL A', 'first', 'p', '.002'), ('ZL B', 'first', 'p', '.002')):
        out.append((name, test, q, v, ref))
    return out


def half_digit(printed):
    return Fraction(1, 2 * 10 ** len(printed.split('.')[1]))


def judge(test_result, q, printed):
    """Return (own value, tolerance, passed)."""
    x, t, n = test_result, Fraction(printed), test_result['draws']
    if q == 'observed':
        own = f"{x['observed']:.{len(printed.split('.')[1])}f}"
        return own, 'equal at printed digits', Fraction(own) == t
    if q == 'null':
        tol = 4 * math.sqrt(2) * x['sd'] / math.sqrt(n) + float(half_digit(printed))
        return f"{x['null']:.5f}", f'{tol:.5f}', abs(x['null'] - float(t)) <= tol
    own = Fraction(x['hits'] + 1, n + 1)
    hits_t = round(t * (n + 1)) - 1
    ends = (0, 1, Fraction(1, n + 1))
    if own in ends or hits_t in (0, n):
        pbar = Fraction(hits_t + x['hits'] + 1, 2 * n + 2)
        variance = 2 * pbar * (1 - pbar) / n
    else:
        variance = (t * (1 - t) + own * (1 - own)) / n
    excess = max(Fraction(0), abs(own - t) - half_digit(printed))
    tol = 4 * math.sqrt(variance) + float(half_digit(printed))
    return f'{float(own):.5f}', f'{tol:.5f}', excess ** 2 <= 16 * variance


def check(res, rows):
    out = []
    for name, test, q, printed, ref in rows:
        if q == 'paragraphs':
            own = str(res[name]['paragraphs'])
            out.append((own, 'exact', own == printed))
        else:
            out.append(judge(res[name][test], q, printed))
    return out


def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)['results']


def own_ref(folder, name):
    order = list(TEXTS.values())
    return f'results/t1480/{folder}/recount.md:{order.index(name) + 3}'


def gates(res):
    latin = Fraction(res['latin']['last']['hits'] + 1, res['latin']['last']['draws'] + 1)
    plant = Fraction(res['planted']['last']['hits'] + 1, res['planted']['last']['draws'] + 1)
    ok = latin > Fraction(5, 100) and plant <= Fraction(1, 100)
    return latin > Fraction(5, 100), plant <= Fraction(1, 100), ok


def main():
    repo, out = sys.argv[1], sys.argv[2]
    base = os.path.join(repo, 'results', 't1480')
    rows = targets(repo)
    own, replay, blind = (load(os.path.join(base, d, 'recount.json')) for d in ('own', 'replay', 'blind'))
    a, b = check(own, rows), check(replay, rows)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, 'checks.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['text', 'test', 'quantity', 'deciding', 'target', 'target_at', 'own', 'own_at', 'tolerance',
                    'verdict', 'replay', 'replay_verdict'])
        for row, x, y in zip(rows, a, b):
            name, test, q, printed, ref = row
            w.writerow([name, test, q, 'yes' if name in DECIDING else 'no', printed, ref, x[0],
                        own_ref('own', name), x[1], 'pass' if x[2] else 'FAIL', y[0], 'pass' if y[2] else 'FAIL'])
        with open(os.path.join(repo, REPORT), encoding='utf-8') as g:
            gate_ref = next(f'{REPORT}:{n}' for n, line in enumerate(g, 1) if line.startswith('Controls:'))
        for label, res, other, i, want in (('Latin control passes', own, replay, 0, False),
                                           ('planted control passes', own, replay, 1, True),
                                           ('controls pass', own, replay, 2, False)):
            g, h = gates(res)[i], gates(other)[i]
            w.writerow(['gate', 'last', label, 'yes', want, gate_ref, g, own_ref('own', 'planted' if i == 1 else 'latin'), 'by p',
                        'pass' if g == want else 'FAIL', h, 'pass' if h == want else 'FAIL'])
    summary = {}
    for label, verdicts in (('own', a), ('replay', b), ('blind (negative control)', check(blind, rows))):
        for scope in (True, False):
            sel = [v for r, v in zip(rows, verdicts) if (r[0] in DECIDING) == scope]
            summary[f"{label}, {'deciding' if scope else 'other'}"] = f'{sum(v[2] for v in sel)}/{len(sel)}'
    moved = []
    for name, test, q, printed, ref in rows:
        if q == 'paragraphs':
            moved.append((name, test, q, str(int(printed) + 1), ref))
        else:
            shift = {'observed': Fraction(1, 1000), 'null': Fraction(1, 100), 'p': Fraction(1, 5)}[q]
            moved.append((name, test, q, f'{float(Fraction(printed) + shift):.{len(printed.split(".")[1])}f}', ref))
    summary['moved targets passing (negative control)'] = f'{sum(v[2] for v in check(own, moved))}/{len(moved)}'
    with open(os.path.join(out, 'summary.json'), 'w', newline='\n') as f:
        json.dump(summary, f, indent=1, sort_keys=True)
    print(json.dumps(summary, indent=1, sort_keys=True))
    for row, x in zip(rows, check(blind, rows)):
        if not x[2]:
            print('blind fails', row[0], row[1], row[2], 'target', row[3], 'got', x[0])


if __name__ == '__main__':
    main()
