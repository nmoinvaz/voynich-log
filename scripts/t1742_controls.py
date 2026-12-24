"""T1742 controls for the flag counter. usage: t1742_controls.py OUT_DIR"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1742_census as c

ZL = """#=IVTFF Eva- 2.0 M 5
<f1r>      <! $Q=A $P=A $L=A $H=1>
<f1r.1,@P0>       <%>daiin.chol,shol.[o:a]kal.ol{ch}ar.@221;taiin
<f1r.2,+P0>       qokedy.dar.shol<->dy.ol.cthy<$>
<f1r.3,+P0>       okaiin.chedy.qol.daiin
<f1r.4,=Lz>       qqq.label.skipped
"""
IT_SAME = """#=IVTFF EvaT 2.0 M 3
<f1r>      <! $Q=A $P=A $L=A $H=1>
<f1r.1,@P0>       <%>daiin.chol.shol.okal.olar.@221;taiin
<f1r.2,+P0>       qokedy.dar.sholdy.ol.cthy<$>
<f1r.3,+P0>       okaiin.chedy.qol.daiin
<f1r.4,=Lz>       qqq.label.skipped
"""
# IT changes: line 1 'okal' -> 'okol' (one differs, alt), line 2 gets split 'sholdy' -> 'shol.dy' (split)
IT_CHANGED = IT_SAME.replace('okal', 'okol').replace('sholdy', 'shol.dy')

# word flags expected in ZL (words after parse, in order):
# line1: daiin | chol(space) | shol(space) | okal(alt) | olar(lig) | ?taiin(rare)
# line2: qokedy dar sholdy ol cthy      line3: okaiin chedy qol daiin
EXPECT = {'words': 15, 'alt': 1, 'lig': 1, 'rare': 1, 'space': 2}


def write(d, name, text):
    p = os.path.join(d, name)
    open(p, 'w').write(text)


def run(d, zl, it):
    write(d, 'ZL3b-n.txt', zl)
    write(d, 'IT2a-n.txt', it)
    return c.build(d)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    log = []
    ok = True

    def check(name, got, want):
        nonlocal ok
        good = got == want
        ok &= good
        log.append('%s,%s,%s,%s' % (name, got, want, 'pass' if good else 'FAIL'))

    with tempfile.TemporaryDirectory() as d:
        w, nl, sk = run(d, ZL, IT_SAME)
        check('P lines read', nl, 3)
        check('words', len(w), EXPECT['words'])
        for k in ('alt', 'lig', 'rare', 'space'):
            check('flag ' + k, sum(x[k] for x in w), EXPECT[k])
        check('rare word text', [x['word'] for x in w if x['rare']], ['?taiin'])
        check('lig word text (letters deleted)', [x['word'] for x in w if x['lig']], ['olar'])
        check('it_diff vs identical IT', sum(x['it_diff'] for x in w), 0)
        check('split vs identical IT', sum(x['split'] for x in w), 0)
        w, nl, sk = run(d, ZL, IT_CHANGED)
        check('it_diff planted', sum(x['it_diff'] for x in w), 2)
        check('it_diff planted words', [x['word'] for x in w if x['it_diff']], ['okal', 'sholdy'])
        check('split planted words (line 2 has 5 words)', sum(x['split'] for x in w), 5)
        w, nl, sk = run(d, ZL, IT_SAME)
        w2 = [x for x in w]
        c.score(w2, 'pooled')
        r = c.census(w2, 0.2)
        check('odd set size 20% of 15', r['n_odd'], 3)
        # negative control: ZL against itself written as IT gives no IT flags
        zl_as_it = '\n'.join(l if (not l.strip() or l.startswith(('#', '<f1r>'))) else l.split('>', 1)[0] + '>' + l.split('>', 1)[1].replace(',', '.') for l in ZL.split('\n'))
        zl_as_it = zl_as_it.replace('[o:a]', 'o').replace('{ch}', '')
        w, nl, sk = run(d, ZL, zl_as_it)
        check('negative control it_diff (ZL text as IT)', sum(x['it_diff'] for x in w), 0)
    # glyph units
    check('glyph units', c.glyphs('cthckhchsho'), ['cth', 'ckh', 'ch', 'sh', 'o'])
    open(os.path.join(out, 'controls.csv'), 'w').write('check,got,want,result\n' + '\n'.join(log) + '\n')
    print('\n'.join(log))
    print('ALL PASS' if ok else 'CONTROL FAILED')
    sys.exit(0 if ok else 1)


main()
