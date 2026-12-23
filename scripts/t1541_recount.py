"""Independent T1541 recount of T931. Writes its tables to results/t1541/recount/."""
import collections
import csv
import math
import os
import random
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1541_load as L  # noqa: E402

RESULTS = os.path.join(os.path.dirname(HERE), 'results')
OUT = os.path.join(RESULTS, 't1541', 'recount')
SIDES = ('pooled', 'own')


def table(name, header, rows):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)


def stats(lines):
    """lines: token lists. {initial: (tokens, openings, E, V)} with exact E and V."""
    total, opened = collections.Counter(), collections.Counter()
    first_moment, second_moment = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for toks in lines:
        n = len(toks)
        opened[toks[0][0]] += 1
        for letter, k in collections.Counter(t[0] for t in toks).items():
            total[letter] += k
            first_moment[letter][n] += k
            second_moment[letter][n] += k * (n - k)
    return {c: (total[c], opened[c],
                sum((Fraction(k, n) for n, k in first_moment[c].items()), Fraction()),
                sum((Fraction(k, n * n) for n, k in second_moment[c].items()), Fraction()))
            for c in sorted(total)}


def zscore(o, e, v):
    return float(o - e) / math.sqrt(float(v)) if v > 0 else math.nan


def calls(o, e, v):
    ratio = 'high' if o >= Fraction(12, 5) * e else 'low' if o <= Fraction(2, 5) * e else '-'
    sd = ('high' if o > e else 'low') if v > 0 and (o - e) ** 2 >= 25 * v else '-'
    return ratio, sd, ratio if ratio == sd else '-'


def eligible(st):
    return [c for c in st if st[c][0] >= 100]


def called(st, side):
    return [c for c in eligible(st) if calls(*st[c][1:])[2] == side]


def plant_options(lines, st):
    """lines: initials per line. {letter: (target, z)} for feasible low and high plants."""
    only = collections.Counter(line[0] for line in lines if len(set(line)) == 1)
    holds = collections.Counter(c for line in lines for c in set(line))
    low, high, low_any = {}, {}, {}
    for c in eligible(st):
        _, _, e, v = st[c]
        if v <= 0:
            continue
        down = math.floor(Fraction(2, 5) * e)
        if down >= only[c]:
            low_any[c] = zscore(down, e, v)
            if down < e and (down - e) ** 2 >= 25 * v:
                low[c] = (down, zscore(down, e, v))
        up = math.ceil(Fraction(12, 5) * e)
        if up <= holds[c] and up > e and (up - e) ** 2 >= 25 * v:
            high[c] = (up, zscore(up, e, v))
    return low, high, low_any


def choose(low, high, st):
    pairs = [(c, d) for c in sorted(low, key=lambda c: (-st[c][2], c))
             for d in sorted(high, key=lambda d: (-st[d][2], d)) if c != d]
    return pairs[0] if pairs else None


def plant(lines, low, high, low_target, high_target):
    lines = [list(line) for line in lines]
    n_low = sum(line[0] == low for line in lines)
    for line in lines:
        if n_low <= low_target:
            break
        if line[0] == low:
            other = next((i for i, c in enumerate(line) if c != low), None)
            if other is not None:
                line[0], line[other] = line[other], line[0]
                n_low -= 1
    n_high = sum(line[0] == high for line in lines)
    for line in lines:
        if n_high >= high_target:
            break
        if line[0] != high and high in line:
            i = line.index(high)
            line[0], line[i] = line[i], line[0]
            n_high += 1
    return lines


def controls(lines):
    """lines: token lists. T641/T652 power check on lines sorted within themselves."""
    base = [sorted(t[0] for t in toks) for toks in lines]
    st = stats(base)
    low, high, low_any = plant_options(base, st)
    pair = choose(low, high, st)
    rng = random.Random(641)
    false = found = 0
    for _ in range(20):
        shuffled = [list(line) for line in base]
        for line in shuffled:
            rng.shuffle(line)
        s = stats(shuffled)
        false += bool(called(s, 'low') and called(s, 'high'))
        if pair:
            c, d = pair
            planted = stats(plant(shuffled, c, d, low[c][0], high[d][0]))
            found += c in called(planted, 'low') and d in called(planted, 'high')
    return {'eligible': len(eligible(st)), 'low_options': len(low), 'high_options': len(high),
            'best_low': max((abs(z) for z in low_any.values()), default=math.nan),
            'low': pair[0] if pair else '', 'high': pair[1] if pair else '',
            'low_z': low[pair[0]][1] if pair else None, 'high_z': high[pair[1]][1] if pair else None,
            'false': false, 'found': found}


def later_lines(cleaned):
    return [r[4] for block in cleaned for r in block if r[1] and r[4]]


def adjacency(cleaned):
    same, expected = 0, Fraction()
    for block in cleaned:
        openers = [r[4][0][0] for r in block if r[4]]
        m = len(openers)
        same += sum(a == b for a, b in zip(openers, openers[1:]))
        if m > 1:
            pairs = sum(k * (k - 1) // 2 for k in collections.Counter(openers).values())
            expected += Fraction(2 * pairs, m)
    return same, expected


def t641_tables(data, pooled):
    rows = []
    for w in L.ALTO:
        r = controls(later_lines(L.clean(w, data[w], pooled[w])))
        rows.append([w, r['eligible'], r['low_options'], r['high_options'], f"{r['best_low']:.3f}",
                     r['low'] or '-', r['high'] or '-', r['false'], r['found']])
    table('t641_power.csv', ['id', 'eligible', 'low_options', 'high_options', 'best_low_abs_z',
                             'low', 'high', 'false_pairs', 'recovered'], rows)


def screen(data, pooled):
    rows = []
    for w in L.ORDER:
        cleaned = L.clean(w, data[w], pooled[w])
        recs = [r for block in cleaned for r in block]
        reasons = collections.Counter(r[2] for r in recs)
        later = later_lines(cleaned)
        r = controls(later)
        power = bool(r['low']) and r['false'] <= 1 and r['found'] >= 18
        rows.append([w, len(recs), sum(not x[1] for x in recs), len(later), reasons['marked'],
                     reasons['joined'] + reasons['rare'],
                     f"{100 * (len(recs) - reasons['keep']) / len(recs):.2f}%", sum(not x[4] for x in recs),
                     r['eligible'], r['low'] or '-', f"{r['low_z']:+.3f}" if r['low'] else '-',
                     r['high'] or '-', f"{r['high_z']:+.3f}" if r['high'] else '-', r['false'], r['found'],
                     'yes' if power else 'no', 'yes' if power and len(later) >= 1000 else 'no'])
    table('screen.csv', ['id', 'physical', 'first', 'later', 'marked', 'guessed', 'removed', 'empty',
                         'eligible', 'low', 'low_z', 'high', 'high_z', 'false', 'found', 'power', 'admit'], rows)
    return [r[0] for r in rows if r[-1] == 'yes']


def openings(data, pooled):
    rows, adj = [], []
    for w in L.ADMITTED:
        cleaned = L.clean(w, data[w], pooled[w])
        for name, lines in (('Later', later_lines(cleaned)),
                            ('First', [r[4] for b in cleaned for r in b if not r[1] and r[4]])):
            st = stats(lines)
            for c in eligible(st):
                total, o, e, v = st[c]
                rows.append([w, name, c, total, o, f'{float(e):.3f}', f'{float(o / e):.3f}',
                             f'{zscore(o, e, v):+.3f}'])
        same, expected = adjacency(cleaned)
        adj.append([w, same, f'{float(expected):.3f}', f'{float(same / expected):.3f}'])
    table('openings.csv', ['id', 'lines', 'letter', 'total', 'open', 'expected', 'ratio', 'z'], rows)
    table('adjacency.csv', ['id', 'same', 'expected', 'ratio'], adj)


def transitions(data, pooled, own):
    counts, changes, summary = collections.Counter(), [], []
    for w in L.ADMITTED:
        native = L.clean(w, data[w], pooled[w])
        mine = L.clean(w, data[w], own[w])
        c = collections.Counter()
        for b, (bn, bo) in enumerate(zip(native, mine), 1):
            for n, o in zip(bn, bo):
                if not n[1]:
                    continue
                ns, os_, nr, or_ = n[3], o[3], n[2], o[2]
                counts[w, ns, os_, nr, or_] += 1
                c['total'] += 1
                c['before'] += ns != 0
                c['after'] += os_ != 0
                c['moved'] += ns != os_
                c['first_to_second'] += (ns, os_) == (1, 2)
                c['second_to_first'] += (ns, os_) == (2, 1)
                c['loss'] += ns != 0 and os_ == 0
                c['recovery'] += ns == 0 and os_ != 0
                c['reclassified'] += ns == os_ and nr != or_
                c['marked'] += nr == 'marked'
                for reason in ('joined', 'rare'):
                    c['old_' + reason] += nr == reason
                    c['own_' + reason] += or_ == reason
                if ns != os_ or nr != or_:
                    changes.append([w, b, n[0], ns, os_, nr, or_, int(ns != os_)])
        summary.append([w, L.pool_of(w)] + [c[k] for k in SUMMARY] +
                       [f"{c['moved'] / c['total']:.6f}", int((c['before'] >= 1000) != (c['after'] >= 1000)),
                        int(20 * c['moved'] <= c['total'])])
    table('transitions.csv', ['id', 'native_slot', 'own_slot', 'native_reason', 'own_reason', 'lines'],
          [[*k, n] for k, n in counts.items()])
    table('t929_changes.csv', ['id', 'block', 'line', 'native_slot', 'own_slot', 'native_reason',
                               'own_reason', 'moved'], changes)
    table('t929_summary.csv', ['id', 'pool', *SUMMARY, 'share', 'crossing', 'within_limit'], summary)


SUMMARY = ['total', 'before', 'after', 'moved', 'first_to_second', 'second_to_first', 'loss', 'recovery',
           'reclassified', 'marked', 'old_joined', 'own_joined', 'old_rare', 'own_rare']


def score(data, pooled, own):
    gate, witnesses, letters, changes = [], [], [], []
    for w in L.ADMITTED:
        lines = {s: later_lines(L.clean(w, data[w], v[w])) for s, v in (('pooled', pooled), ('own', own))}
        r = controls(lines['own'])
        ok = len(lines['own']) >= 1000 and r['false'] <= 1 and r['found'] >= 18
        gate.append([w, len(lines['own']), r['eligible'], r['low'], r['high'], r['false'], r['found'], int(ok)])
        st = {s: stats(lines[s]) for s in SIDES}
        row = [w]
        for s in SIDES:
            low, high = called(st[s], 'low'), called(st[s], 'high')
            row += [len(lines[s]), len(eligible(st[s])), ''.join(low), ''.join(high), int(bool(low and high))]
        witnesses.append(row)
        for c in sorted(set(eligible(st['pooled'])) | set(eligible(st['own']))):
            row, bars = [w, c], {}
            for s in SIDES:
                if c in eligible(st[s]):
                    total, o, e, v = st[s][c]
                    bars[s] = calls(o, e, v)
                    row += [total, o, f'{float(e):.6f}', f'{float(v):.6f}', f'{float(o / e):.6f}',
                            f'{zscore(o, e, v):+.6f}', *bars[s]]
                else:
                    bars[s] = ('out', 'out', 'out')
                    row += [''] * 6 + list(bars[s])
            letters.append(row)
            if bars['pooled'] != bars['own']:
                changes.append([w, c, *bars['pooled'], *bars['own']])
    table('gate.csv', ['id', 'later', 'eligible', 'low', 'high', 'false_pairs', 'recovered', 'pass'], gate)
    table('witnesses.csv', ['id'] + [f'{s}_{k}' for s in SIDES for k in ('lines', 'eligible', 'low', 'high', 'both')],
          witnesses)
    fields = ('tokens', 'open', 'expected', 'variance', 'ratio', 'z', 'ratio_bar', 'sd_bar', 'call')
    table('letters.csv', ['id', 'letter'] + [f'{s}_{k}' for s in SIDES for k in fields], letters)
    bars = ('ratio_bar', 'sd_bar', 'call')
    table('changes.csv', ['id', 'letter'] + [f'{s}_{k}' for s in SIDES for k in bars], changes)
    both = sum(r[-1] for r in witnesses)
    if not all(g[-1] for g in gate):
        decision = 'control-failed'
    else:
        decision = 'supported' if both == 0 else 'refuted' if both >= 6 else 'undecided'
    table('call.csv', ['witnesses', 'both', 'decision'], [[len(witnesses), both, decision]])


def main(steps):
    os.makedirs(OUT, exist_ok=True)
    data = L.load(L.default_dl(), RESULTS)
    pooled, own = L.vocabularies(data)
    if 't641' in steps:
        t641_tables(data, pooled)
    if 'screen' in steps:
        admitted = screen(data, pooled)
        print('admitted', len(admitted), 'as listed', admitted == L.ADMITTED)
    if 'openings' in steps:
        openings(data, pooled)
    if 'transitions' in steps:
        transitions(data, pooled, own)
    if 'score' in steps:
        score(data, pooled, own)


if __name__ == '__main__':
    main(sys.argv[1:] or ['t641', 'screen', 'openings', 'transitions', 'score'])
