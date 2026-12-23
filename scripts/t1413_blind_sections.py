import sys, re
sys.path.insert(0, 'scripts')
import t1413_recount as r
pgs = r.pages(sys.argv[1])
def fol(p):
    m = re.match(r'f(\d+)', p['page'])
    return int(m.group(1)) if m else -1
ranges = {'herb': (1, 66), 'bath': (75, 84), 'pharma': (87, 102), 'stars': (103, 116)}
for brace, filt in (("keep", "az"), ("delete", "az"), ("keep", "noat")):
    for pt in (("P",), ("P", "L", "R", "C", "S")):
        acc = {}
        for p in pgs:
            f = fol(p); L = p['tags'].get('$L', '?')
            for k, (a, b) in ranges.items():
                if a <= f <= b:
                    n = sum(len(r.words(t, brace=brace, filt=filt)) for ty, t in p['lines'] if ty[0] in pt)
                    acc[(k, L)] = acc.get((k, L), 0) + n
        print(brace, filt, ''.join(pt), sorted(acc.items()))
