"""Blind first pass counts. Usage: DL_DIR OUT_CSV"""
import csv, re, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t1350_core import *
from t1350_blind import units, openings

def voynich(path):
    paras, cur = [], None
    for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
        m = re.match(r'<f\w+\.\d+,(.)P\w*>\s+(.*)', line)
        if not m:
            continue
        text = m.group(2)
        if '<%>' in text:
            cur = []
        t = re.sub(r'<![^>]*>|<[^>]*>|\{[^}]*\}|@\d+;', '', text)
        o = re.match(r'[^a-z]*(cth|ckh|cph|cfh|ch|sh|[a-z])', t)
        if cur is not None and o:
            cur.append(o.group(1))
        if '<$>' in text and cur is not None:
            paras.append(cur)
            cur = None
    return paras

def run(name, raw):
    t0 = time.time()
    blocks = code(raw, classes(raw))
    tb = Table(blocks)
    rows, exc, dfc = test(tb, blocks)
    det = gate_common(tb, blocks)
    best = min(rows, key=lambda r: r['p'])
    out = [name, len(blocks), sum(map(len, blocks)), len(tb.pairs), clean(tb, blocks),
           sum(v >= 16 for v in det.values()), len(exc), len(dfc), sum(not r['displaced'] for r in dfc),
           sum(r['p'] < .05 for r in rows), f"{best['p']:.3g}", '>'.join(best['pair']),
           f"{best['obs'] / float(best['mean']):.4f}"]
    print(*out, f'{time.time() - t0:.0f}s', flush=True)
    return out

if __name__ == '__main__':
    dl = Path(sys.argv[1])
    head = 'unit blocks lines eligible clean powered excess deficits kept raw05 min_p pair oe'.split()
    with open(sys.argv[2], 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        for tr in ('ZL3b', 'GC2a', 'IT2a'):
            if tr != 'GC2a':
                w.writerow(run(tr, voynich(dl / f'ivtff/{tr}-n.txt')))
        for k, v in sorted(units(dl).items()):
            o = openings(v)
            if sum(map(len, o)) >= 1000 and k != 'endp':
                w.writerow(run(k, o))
