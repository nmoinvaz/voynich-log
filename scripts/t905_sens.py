import sys, re, csv
sys.path.insert(0, '/home/sprite/w508/scripts')
import t905_recount as R

rows_out = []
def run(label, reading, setup):
    undo = setup()
    r = R.analyse(R.load(reading, dict(alt='first', brace='inner')))
    if undo: undo()
    rows_out.append([label, reading, r['targets'], r['controls'], r['target_flags'], r['control_flags'],
                     r['informative'], r['matched_targets'], r['matched_controls'], r['matched_target_flags'],
                     r['matched_control_flags'], '%.4f' % r['expected'], '%.4f' % r['MH'], '%.4g' % r['upper_p']])

def units(u):
    def f():
        old = R.UNITS; R.UNITS = u
        def undo(): R.UNITS = old
        return undo
    return f
def sign(pat):
    def f():
        old = R.LINE; R.LINE = re.compile(pat)
        def undo(): R.LINE = old
        return undo
    return f
base = R.LINE.pattern
for rd in R.FILES:
    run('as T898 (six units, ! locus sign)', rd, lambda: None)
    run('no digraph units (every letter one)', rd, units([]))
    run('ch sh only', rd, units(['ch', 'sh']))
    run('locus sign without !', rd, sign(base.replace('!', '')))
    # question mark ignored in length
    old = R.glyphs
    def g0(w, old=old): return old(w.replace('?', ''))
    R.glyphs = g0
    run('? adds no unit to length (pilot margins)', rd, lambda: None)
    R.glyphs = old
    # label = L plus R lines
with open('/home/sprite/w508/results/t905/sensitivity.csv', 'w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['variant', 'reading', 'targets', 'controls', 'target_flags', 'control_flags', 'informative',
                'matched_targets', 'matched_controls', 'matched_target_flags', 'matched_control_flags',
                'expected', 'MH', 'upper_p'])
    w.writerows(rows_out)
for r in rows_out: print(r)
