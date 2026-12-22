"""T892: compare the recount with results/t867/score.json. usage: t892_compare.py DL_IVTFF OUTDIR"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t892_recount as T

ivtff, out = sys.argv[1], sys.argv[2]
ref = json.load(open('results/t867/score.json'))
rows = []
BESIDE = {'e runs': 'e runs', 'i runs': 'i runs', 'Currier A': 'Currier A', 'paragraph-final B': 'paragraph-final lines'}


def add(variant, tag, name, key, theirs, mine, decisive, nd=3):
    if isinstance(theirs, int) and not isinstance(theirs, bool):
        ok = theirs == mine
    else:
        ok = round(theirs, nd) == round(mine, nd)
    rows.append([variant, tag, name, key, theirs, mine, abs(theirs - mine), 'pass' if ok else 'FAIL',
                 'decisive' if decisive else 'secondary'])


for variant, ch in (('primary', {}), ('V7 apostrophe dropped', dict(apos_drop=True))):
    o = dict(T.PRIMARY); o.update(ch)
    for tag, fn in (('ZL', T.ZL), ('IT', T.IT)):
        path = os.path.join(ivtff, fn)
        r = T.full(T.collect(T.read_pages(path, o), o), o)
        m = ref['main'][tag]
        add(variant, tag, 'input', 'sha256 equal (1=yes)', 1, int(T.sha(path) == ref['input'][tag]['sha256']), True)
        for part, rp in (('line end', 'end'), ('placebo', 'placebo')):
            for k in ('runs', 'pages', 'D', 'SE', 'p'):
                add(variant, tag, part, k, m[part][k], r[rp][k], True)
        add(variant, tag, 'line end', 'all line-end runs', m['line-end runs'], r['end']['total'], False)
        add(variant, tag, 'line end', 'unseen frame', m['line-end runs'] - m['line end']['runs'], r['end']['unseen'], False)
        add(variant, tag, 'line end', 'share of 2+', m['line end']['share of 2+'], r['end']['share'], False)
        add(variant, tag, 'line end', 'share expected', m['share expected from the frames'], r['end']['expected'], False)
        add(variant, tag, 'line end', 'lower bound', m['lower bound'], r['end']['lower'], False)
        add(variant, tag, 'call', 'supported', int(m['supported']), int(r['supported']), False)
        add(variant, tag, 'call', 'refuted', int(m['refuted']), int(r['refuted']), False)
        for bn, rn in BESIDE.items():
            for k in ('runs', 'pages', 'D', 'SE', 'p'):
                add(variant, tag, 'beside ' + bn, k, ref['beside'][tag][rn][k], r['beside'][bn][k], False)
        # exact difference at full precision
with open(os.path.join(out, 'checks.csv'), 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['variant', 'reading', 'part', 'quantity', 't867', 'recount', 'abs diff', 'result(3 dec)', 'class'])
    w.writerows(rows)
for v in ('primary', 'V7 apostrophe dropped'):
    sel = [r for r in rows if r[0] == v]
    for cl in ('decisive', 'secondary'):
        c = [r for r in sel if r[8] == cl]
        print(v, cl, 'pass', sum(r[7] == 'pass' for r in c), 'of', len(c), 'max abs diff', max(r[6] for r in c))
    for r in sel:
        if r[7] == 'FAIL':
            print('  FAIL', r[1:6])
