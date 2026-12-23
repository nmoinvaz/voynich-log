"""Independent ZL B line-break recount."""
import argparse
import csv
import io
import os
import random
import re
from collections import defaultdict
from pathlib import Path
from statistics import fmean, stdev
from math import sqrt
from fractions import Fraction

OUT = Path(__file__).resolve().parents[1] / 'results/t1121'


def emit(stem, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    path = OUT / (stem+'.csv')
    if stem == 'toy' and any(not r[-1] for r in rows[1:]):
        raise SystemExit(str([r for r in rows[1:] if not r[-1]]))
    if verify:
        if data != path.read_bytes():
            raise SystemExit('changed '+stem)
    else:
        path.write_bytes(data)
    fails = [r for r in rows[1:] if not r[-1]]
    if fails:
        raise SystemExit(str(fails))


def read(lines):
    pages = defaultdict(list)
    key = None
    for row in lines:
        m = re.match(r'<(f\w+)>\s+<!(.*?)>', row)
        if m:
            key = m[1] if '$L=B' in m[2] else None
            continue
        if not key:
            continue
        m = re.match(r'<(f\w+)\.\w+,[@+*=&~/!]P\w?>\s*(.+)', row)
        if not m or m[1] != key:
            continue
        s = m[2]
        cleaned = re.sub(r'<!.*?>','',s)
        plain = re.sub(r'<(?![-~]>)[^>]*>', '', cleaned)
        plain = re.sub(r'\[([^]:]*):[^]]*\]',lambda t:t[1] or "'",plain)
        slots = []
        for j,word in enumerate(re.split(r'((?:[.,\s]|<[-~]>)+)',plain.strip())):
            if j%2 == 0 and word:
                unit = re.sub("[{}']", '',word)
                count = len(re.findall(r'@\d+;|c[kptf]h|ch|sh|.',unit))
                slots.append(count if count and '?' not in unit else None)
        if slots:
            # Isolate the boundary immediately before the final slot.
            inner = re.sub(r'^(?:[.,\s]|<[-~]>)+|(?:[.,\s]|<[-~]>)+$', '',plain)
            div = re.findall(r'(?:[.,\s]|<[-~]>)+',inner)
            pages[key].append((slots,div[-1] if div else '', '<%>' in s, '<$>' in s))
    return pages


def role(j,n):
    if not j:
        return 'first'
    if j==n-1:
        return 'last'
    return 'penult' if j==n-2 else j


def assemble(pages, mutate=False):
    x, triples = [], []
    by_role, cells = defaultdict(list), defaultdict(list)
    for name, text in pages.items():
        readable = [v for slots,*_ in text for v in slots if v is not None]
        if not readable:
            continue
        total, n = sum(readable), len(readable)
        prev = None
        for words, sep, head, end in text:
            i = len(x)
            if prev is not None and not head and len(words)>=2 and words[0] is not None:
                triples.append((*prev,i))
            for j,w in enumerate(words):
                pos = role(j,len(words))
                if w is not None:
                    by_role[pos].append(len(x))
                    cells[name,pos].append(len(x))
                x.append(None if w is None else Fraction(w*n-total,n))
            certain = '<' not in sep and ('.' in sep or mutate)
            prev = None
            if len(words)>=3 and not end and certain and None not in words[-2:]:
                prev = (len(x)-2,len(x)-1)
    for ids in by_role.values():
        center = sum(x[i] for i in ids)/len(ids)
        for i in ids:
            x[i] = float(x[i]-center)
    return x, list(cells.values()), triples


def products(x, triples):
    w = cross = 0.
    for a,b,c in triples:
        w += x[a]*x[b]
        cross += x[b]*x[c]
    return w/len(triples),cross/len(triples)


def toy(mutate):
    rows = [('test','target','actual','pass')]

    def add(label,expected,got):
        rows.append((label,expected,got,expected==got))

    def sample(first,second):
        lines=['<f4v> <! $L=B>', '<f4v.1,@P0> '+first,'<f4v.2,+P0> '+second]
        return assemble(read(lines), mutate)

    for up,lo,n in [('a.bb.aaa','a.aa',1),('a.b,c','a.b',0),('a.b<->c','a.b',0),
                    ('a.b<~>c','a.b',0),('a.b.c<$>','a.b',0),('a.b.c','<%>a.b',0),
                    ('a.b.c','?.b',0),('a.?.c','a.b',0),('a.b.c','a',0),
                    ('a<->b.c','a.b',1)]:
        add(up+' / '+lo,n,len(sample(up,lo)[2]))
    add('short roles',['first','last'],[role(j,2) for j in range(2)])
    add('roles',['first',1,'penult','last'],[role(j,4) for j in range(4)])
    add('residuals',[0,-1,0,0,1,0],sample('ch.aa.b','sh.aaaa.cph')[0])
    add('positive W X',(1.,1.),products([1,1,1,-1,-1,-1],[(0,1,2),(3,4,5)]))
    add('opposite X',(1.,-1.),products([1,1,-1,-1,-1,1],[(0,1,2),(3,4,5)]))
    return rows


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), args.verify or not args.toy)
