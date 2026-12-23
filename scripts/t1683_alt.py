"""T1683 sensitivity: two unstated steps changed one at a time. python3 -I -B scripts/t1683_alt.py <dl>"""
import inspect, os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1683 as T

dl = sys.argv[1]
base = inspect.getsource(T)


def variant(name, subs):
    src = base
    for a, b in subs:
        assert a in src, a
        src = src.replace(a, b)
    m = types.ModuleType(name)
    m.__file__ = T.__file__
    exec(compile(src, name, 'exec'), m.__dict__)
    pages = m.keep(m.load(dl))
    R = [p for p in pages if p['side'] == 'r']; V = [p for p in pages if p['side'] == 'v']
    pl, ty, al, W = m.frame(pages)
    tot = ws = 0.0
    row = []
    for g in m.PAIRS:
        D = {}
        for side, pg in (('r', R), ('v', V)):
            nn, ss = m.side_cols(pg, al)
            n = {t: sum(nn[t]) for t in al}; s = {t: sum(ss[t]) for t in ty[g]}
            D[side] = m.dstat(pl[g], n, s)
        tot += W[g] * (D['v'] - D['r']); ws += W[g]
        row.append('%s %d pairs D %+.4f/%+.4f' % (g, len(pl[g]), D['r'], D['v']))
    print(name, 'lines', sum(len(p['lines']) for p in R), sum(len(p['lines']) for p in V), '; '.join(row), 'pooled %+.4f' % (tot / ws))


variant('base', [])
variant('bang_kept_as_sh', [("u in ('?', '!')", "u == '?'")])
variant('t_without_cth', [("if x in ('t', 'cth'):", "if x == 't':"), ("'t' in g or 'cth' in g", "'t' in g")])
