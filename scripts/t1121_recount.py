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


# General PCG64 arithmetic from my standard-library T1031 recount.
MASK = (1 << 32) - 1


def stream(seed):
    """PCG64 XSL-RR with a four-word SeedSequence pool for 64-bit integer seeds."""
    a = 0x43b0d7e5

    def absorb(x):
        nonlocal a
        x ^= a
        a = (a * 0x931e8875) & MASK
        x = (a * x) & MASK
        return x ^ (x >> 16)

    pool = [absorb((seed >> shift) & MASK) for shift in (0, 32, 64, 96)]
    for i in range(4):
        for j in range(4):
            if i != j:
                x = (0xca01f9dd * pool[j] - 0x4973f715 * absorb(pool[i])) & MASK
                pool[j] = x ^ (x >> 16)
    b, words = 0x8b51f9dd, []
    for v in pool * 2:
        x = v ^ b
        b = (b * 0x58f38ded) & MASK
        x = (x * b) & MASK
        words.append(x ^ (x >> 16))
    pairs = [lo + (hi << 32) for lo, hi in zip(words[::2], words[1::2])]
    init = pairs[0] << 64 | pairs[1]
    inc = (pairs[2] << 65 | pairs[3] << 1 | 1) % (1 << 128)
    mul = 47026247687942121848144207491837523525
    mask = (1 << 128) - 1
    low = (1 << 64) - 1
    state = ((inc + init) * mul + inc) & mask
    while True:
        state = (state * mul + inc) & mask
        x = (state ^ (state >> 64)) & low
        r = state >> 122
        yield ((x >> r) | (x << (64-r))) & low


def exchange(x, cells):
    bits = stream(random.Random('823 null ZL line break').getrandbits(64))
    for _ in range(999):
        ranks = [(next(bits)>>11)*2.0**-53 if v is not None else None for v in x]
        out = x.copy()
        for ids in cells:
            destinations = sorted(ids, key=ranks.__getitem__)
            for src,dst in zip(ids,destinations):
                out[dst] = x[src]
        yield out


def run(verify):
    path = Path(os.environ['DATA']) / 'ivtff/ZL3b-n.txt'
    x,cells,triples = assemble(read(path.read_text(encoding='latin1').splitlines()))
    squares = [fmean(x[i]**2 for i in group) for group in zip(*triples)]
    observed = products(x,triples)
    null = [products(draw,triples) for draw in exchange(x,cells)]
    checks=[('quantity','published','recount','three_mc_se','pass')]

    def add(key, goal, actual, limit):
        checks.append((key,goal,actual,limit,abs(goal-actual)<=limit))

    add('units',1693,len(triples),0)
    diagnostics=[('quantity','null mean scaled','sd scaled','upper count','agrees to 1e-12','tail agrees','pass')]
    for j,(key,goal,tail,stored,stored_p) in enumerate([
            ('W',.011,.34,.01112937786462002,.343),
            ('X',-.008,.64,-.008478106673854263,.638)]):
        scale = sqrt(squares[1]*squares[j*2])
        values = [v[j]/scale for v in null]
        se = stdev(values)/sqrt(len(null))
        effect = observed[j]/scale-fmean(values)
        upper = sum(v[j]>=observed[j]-1e-12 for v in null)
        p = (1+upper)/(len(null)+1)
        add(key,goal,effect,3*se)
        add('p'+key,tail,p,3*sqrt(p*(1-p)/len(null)))
        if j==0:
            add('untestable',True,p>.05,0)
        diagnostics.append((key,fmean(values),stdev(values),upper,abs(effect-stored)<1e-12,p==stored_p,
                            len(values)==999))
    emit('draws',diagnostics,verify)
    emit('checks',checks,verify)
    print('supported')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--toy', action='store_true')
    parser.add_argument('--mutate', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    emit('toy', toy(args.mutate), args.verify or not args.toy)
    if not args.toy:
        run(args.verify)
