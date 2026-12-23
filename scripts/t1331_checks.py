"""T1331: compare the recount tables with T707's published tables. Standard library only.
Usage: python3 -I -B t1331_checks.py T707_RESULTS_DIR T1331_STAGE_DIR OUT_CSV LABEL
Tolerances are the ones in results/t1331/plan.md."""
import csv
import math
import sys

K = 4 * math.sqrt(2)


def parse(path):
    """Yield (lineno, section, row dict) for each markdown table row."""
    header = None
    section = ''
    with open(path, encoding='utf-8') as fh:
        for n, line in enumerate(fh, 1):
            line = line.rstrip('\n')
            if line.startswith('#'):
                section = line.lstrip('# ').strip()
                header = None
                continue
            if not line.startswith('|'):
                header = None if not line.strip() else header
                continue
            cells = [c.strip() for c in line.strip('|').split('|')]
            if header is None:
                header = cells
                continue
            if set(cells[0]) <= set('- '):
                continue
            yield n, section, dict(zip(header, cells))


def num(s):
    return float(s.replace('%', '').replace('+', '').replace('−', '-'))


def build(t707, own_dir, reading):
    tp, gp = t707 + '/tables.md', t707 + '/gate.md'
    op = '%s/%s_tables.md' % (own_dir, reading)
    og = '%s/%s_gate.md' % (own_dir, reading)
    return tp, gp, op, og


def main():
    t707, own_dir, out_csv, label = sys.argv[1:5]
    rows = []
    fpath = t707.rstrip('/') + '/../../findings.csv'
    fline = next((n for n, l in enumerate(open(fpath, encoding='utf-8'), 1) if l.startswith('F795,')), 0)
    for reading in ('ZL3b', 'IT2a'):
        tp, gp, op, og = build(t707, own_dir, reading)
        T = {}
        for n, sec, r in parse(tp):
            if sec == 'Positions' and r['Reading'] == reading:
                T[('pos', r['Scope'], r['Position'])] = (n, r)
            elif sec == 'Individual pairs' and r['Reading'] == reading:
                T[('pair', r['Scope'], r['Position'], r['Pair'])] = (n, r)
        TG = {(r['Position']): (n, r) for n, _, r in parse(gp) if r['Reading'] == reading}
        O, OG = {}, {}
        for n, sec, r in parse(op):
            if sec.startswith('Opening') and r.get('Reading') == reading:
                O[('pos', r['Scope'], r['Position'])] = (n, r)
            elif sec == 'Individual pairs' and r['Reading'] == reading:
                O[('pair', r['Scope'], r['Position'], r['Pair'])] = (n, r)
        for n, _, r in parse(og):
            if r['Scope'] == 'AB':
                OG[r['Position']] = (n, r)
        tref, oref = 'results/t707/tables.md', '%s/%s_tables.md' % (own_dir, reading)
        gref, ogref = 'results/t707/gate.md', '%s/%s_gate.md' % (own_dir, reading)

        def add(table, scope, pos, pair, q, kind, target, own, tol, tl, ol, tr, orf):
            dec = (reading == 'ZL3b' and scope == 'AB' and pos in ('1→2', '2→3', 'Middle') and not pair
                   and q in ('Edges', 'O', 'E', 'O/E', 'Low', 'High', 'Observed-share',
                             'Expected-share', 'Margin', 'Testable'))
            if kind == 'exact':
                ok = target == own
            else:
                ok = abs(num(own) - num(target)) <= tol
            rows.append(dict(label=label, reading=reading, table=table, scope=scope, position=pos, pair=pair,
                             quantity=q, kind=kind, deciding='Y' if dec else 'N', target=target, own=own,
                             tol='' if tol is None else '%.6f' % tol, result='match' if ok else 'FAIL',
                             target_ref='%s:%d' % (tr, tl), own_ref='%s:%d' % (orf, ol)))

        for key, (tl, tr_) in sorted(T.items()):
            if key not in O:
                continue
            ol, orow = O[key]
            if key[0] == 'pos':
                _, sc, pos = key
                for q in ('Edges', 'O', 'E', 'O/E', 'Observed-share', 'Expected-share', 'Undefined-draws'):
                    add('Positions', sc, pos, '', q, 'exact', tr_[q], orow[q], None, tl, ol, tref, oref)
                for q, se in (('Low', 'Low-SE'), ('High', 'High-SE')):
                    add('Positions', sc, pos, '', q, 'draw', tr_[q], orow[q], K * num(orow[se]) + 5e-6,
                        tl, ol, tref, oref)
                add('Positions', sc, pos, '', 'Upper-p', 'draw', tr_['Upper-p'], orow['Upper-p'],
                    K * num(orow['Upper-p-SE']) + 5e-6, tl, ol, tref, oref)
                if sc == 'AB':
                    add('Positions', sc, pos, '', 'Testable', 'exact', tr_['Testable'], orow['Testable'],
                        None, tl, ol, tref, oref)
            else:
                _, sc, pos, pair = key
                for q in ('O', 'E', 'O/E', 'Observed-share', 'Expected-share'):
                    add('Pairs', sc, pos, pair, q, 'exact', tr_[q], orow[q], None, tl, ol, tref, oref)
        for pos, (tl, tr_) in sorted(TG.items()):
            if pos not in OG:
                continue
            ol, orow = OG[pos]
            sd = num(orow['SD'])
            se_cut = num(orow['Cut-SE'])
            for q in ('Edges', 'Target'):
                add('Gate', 'AB', pos, '', q, 'exact', tr_[q], orow[q], None, tl, ol, gref, ogref)
            add('Gate', 'AB', pos, '', 'Exact-E', 'exact', tr_['Exact-E'], orow['Exact-E'], None, tl, ol, gref, ogref)
            add('Gate', 'AB', pos, '', 'Mean', 'draw', tr_['Mean'], orow['Mean'], K * sd / 100 + 5e-6, tl, ol, gref, ogref)
            add('Gate', 'AB', pos, '', 'SD', 'draw', tr_['SD'], orow['SD'], K * sd / math.sqrt(20000) + 5e-6, tl, ol, gref, ogref)
            add('Gate', 'AB', pos, '', 'Cut', 'draw', tr_['Cut'], orow['Cut'], K * se_cut + 0.5, tl, ol, gref, ogref)
            tm = tr_['Margin']
            add('Gate', 'AB', pos, '', 'Margin', 'draw', tm, '%+d' % int(num(orow['Margin'])), K * se_cut + 0.5, tl, ol, gref, ogref)
            for q in ('Reached', 'False', 'Hits'):
                add('Gate', 'AB', pos, '', q, 'draw', tr_[q], orow[q], K * math.sqrt(20 * .05 * .95) + 0.5, tl, ol, gref, ogref)
            add('Gate', 'AB', pos, '', 'Testable', 'exact', tr_['Testable'], orow['Testable'], None, tl, ol, gref, ogref)
        # F795 printed values and the call (ZL3b only)
        if reading == 'ZL3b':
            f795 = [('1→2', 'Observed-share', '3.24', 2), ('1→2', 'Expected-share', '1.45', 2),
                    ('1→2', 'O/E', '2.23', 2), ('1→2', 'Low', '1.38', 2), ('1→2', 'High', '3.09', 2),
                    ('2→3', 'Observed-share', '25.3', 1), ('2→3', 'O/E', '1.35', 2),
                    ('2→3', 'Low', '1.23', 2), ('2→3', 'High', '1.47', 2),
                    ('Middle', 'Observed-share', '25.6', 1), ('Middle', 'O/E', '1.80', 2),
                    ('Middle', 'Low', '1.67', 2), ('Middle', 'High', '1.92', 2),
                    ('1→2', 'Margin', '-2', 0), ('2→3', 'Margin', '+32', 0), ('Middle', 'Margin', '+57', 0),
                    ('Last', 'O/E', '1.61', 2), ('Last', 'Low', '1.37', 2), ('Last', 'High', '1.81', 2),
                    ('Last', 'Margin', '+9', 0)]
            for pos, q, printed, dp in f795:
                if q == 'Margin':
                    ol, orow = OG[pos]
                    own = '%+d' % int(num(orow['Margin']))
                    tol = K * num(orow['Cut-SE']) + 0.5
                    ok = abs(num(own) - num(printed)) <= tol
                    ref = ogref
                    ow = ol
                    own_s = own
                else:
                    ol, orow = O[('pos', 'AB', pos)]
                    val = num(orow[q])
                    own_s = ('%.' + str(dp) + 'f') % val
                    if q in ('Low', 'High'):
                        se = num(orow[q + '-SE'])
                        tol = K * se + 0.5 * 10 ** (-dp)
                        ok = abs(val - num(printed)) <= tol
                    else:
                        ok = own_s == printed
                        tol = None
                    ref, ow = oref, ol
                rows.append(dict(label=label, reading=reading, table='F795', scope='AB', position=pos, pair='',
                                 quantity=q, kind='printed', deciding='Y' if pos != 'Last' else 'N', target=printed,
                                 own=own_s, tol='' if tol is None else '%.6f' % tol,
                                 result='match' if ok else 'FAIL', target_ref='findings.csv:%d' % fline,
                                 own_ref='%s:%d' % (ref, ow)))
            # call
            bounds = {}
            for pos in ('1→2', '2→3', 'Middle', 'Last'):
                ol, orow = O[('pos', 'AB', pos)]
                if orow['Testable'] == 'yes':
                    bounds[pos] = (num(orow['Low']), num(orow['High']))
            if 'Middle' not in bounds:
                call = 'untestable'
            else:
                lo, hi = bounds['Middle']
                if '1→2' in bounds and bounds['1→2'][0] > hi:
                    call = 'front-loaded'
                elif all(a <= hi and b >= lo for a, b in bounds.values()):
                    call = 'even'
                else:
                    call = 'mixed'
            rows.append(dict(label=label, reading=reading, table='Call', scope='AB', position='', pair='',
                             quantity='decision', kind='exact', deciding='Y', target='mixed', own=call, tol='',
                             result='match' if call == 'mixed' else 'FAIL', target_ref='results/t707/tables.md:12',
                             own_ref='%s (computed from Testable, Low, High)' % oref))
    cols = ['label', 'reading', 'table', 'scope', 'position', 'pair', 'quantity', 'kind', 'deciding', 'target',
            'own', 'tol', 'result', 'target_ref', 'own_ref']
    with open(out_csv, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    n = len(rows)
    fails = [r for r in rows if r['result'] == 'FAIL']
    dfail = [r for r in fails if r['deciding'] == 'Y']
    print('%s: %d checks, %d fail, %d deciding fail (deciding rows %d)' % (
        label, n, len(fails), len(dfail), sum(r['deciding'] == 'Y' for r in rows)))
    for r in dfail:
        print('  DECIDING FAIL', r['reading'], r['table'], r['scope'], r['position'], r['quantity'], r['target'], r['own'], r['target_ref'])


if __name__ == '__main__':
    main()
