"""T1562: line and word totals of the Voynich under alternative page and locus filters."""
import re, sys
import t1562_recount as R

for f in ('ZL3b-n.txt', 'IT2a-n.txt'):
    head, rows = {}, []
    for raw in open(sys.argv[1] + '/ivtff/' + f, encoding='latin-1'):
        h = re.match(r'<(f\w+)>\s+<!(.*)>', raw)
        if h:
            head[h.group(1)] = dict(re.findall(r'\$(\w)=(\w)', h.group(2)))
        m = re.match(r'<(f\w+)\.[^,>]+,.(..?)[^>]*>\s*(.*)', raw.rstrip('\n'))
        if m and m.group(2)[0] == 'P':
            rows.append((m.group(1), m.group(2), R.clean(m.group(3))))
    keep = {
        'all P': lambda p, t: True,
        'lang A or B': lambda p, t: head[p].get('L') in ('A', 'B'),
        'P0 only': lambda p, t: t == 'P0',
        'no Pt': lambda p, t: t != 'Pt',
        'r/v pages': lambda p, t: re.fullmatch(r'f\d+[rv]\d?', p),
        'P0, P1': lambda p, t: t in ('P0', 'P1'),
        'P0, Pb': lambda p, t: t in ('P0', 'Pb'),
    }
    for name, ok in keep.items():
        ws = [w for p, t, w in rows if w and ok(p, t)]
        print(f, name, len(ws), sum(map(len, ws)))
