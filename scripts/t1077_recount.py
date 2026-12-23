"""Rebuild the paragraph-room power gate on synthetic final words only."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import hashlib
import io
import math
import os
from pathlib import Path
from random import Random
import re
from statistics import fmean, median, pstdev

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'results'/'t1077'
GLYPH = re.compile(r'c[tkpf]h|[cs]h|[a-z]|@\d+;|.')
HEADER = re.compile(r'<(f\d+[rv]\d?)>\s*<!(.*)>')
ENTRY = re.compile(r'<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)P\w?>\s*(.*)')


def parse_line(text):
    text = re.sub(r'\[([^]]*)\]', lambda m: m[1].partition(':')[0], text)
    text = re.sub(r'<[!@][^>]*>', '', text)
    text = re.sub(r'\{([^}]*)\}', r'\1', text)
    text = re.sub(r'<[-~]>', '.', text)
    text = re.sub(r'<[^>]*>|\s', '', text)
    pieces = [s for s in re.split('[.,]', text) if s]
    width = sum(len(GLYPH.findall(s.replace("'", ''))) for s in pieces)+len(pieces)-1
    return width, [s if re.fullmatch('[a-z]+', s) else None for s in pieces]


def paragraphs(lines):
    result = {'A': [], 'B': []}
    tags = {}
    previous = None
    for line in lines:
        header = HEADER.match(line)
        if header:
            tag = re.search(r'\$L=([AB])', header[2])
            if tag:
                tags[header[1]] = tag[1]
            continue
        m = ENTRY.match(line)
        if not m or m[1] not in tags:
            continue
        page, marker, text = m.groups()
        group = result[tags[page]]
        if page != previous or marker == '@' or '<%>' in text:
            group.append((page, []))
        group[-1][1].append(parse_line(text))
        previous = None if '<$>' in text else page
    return result


def quantile(ordered, q):
    pos = q*(len(ordered)-1)
    k = int(pos)
    return ordered[k]+(pos-k)*(ordered[min(k+1, len(ordered)-1)]-ordered[k])


def bins(room):
    ranked = sorted(room)
    lo, hi = quantile(ranked, 1/3), quantile(ranked, 2/3)
    return [(int(r >= hi), int(r <= lo)) for r in room]


def difference(values, membership, mutate=False):
    high = fmean(v for v, (top, _) in zip(values, membership) if top)
    low = fmean(v for v, (_, bottom) in zip(values, membership) if bottom)
    return low-high if mutate else high-low


def pick(edges, u):
    return 1 + bisect_right(edges, u*edges[-1])


def weights(counts, slope):
    edges = []
    center = (len(counts)+1)/2
    total = 0.
    for size, n in enumerate(counts, start=1):
        total += n*math.exp((size-center)*slope)
        edges.append(total)
    return edges


def toy(mutate):
    lines = """<f1r> <! $L=A>
<f1r.1,@P0> aa.bb
<f1r.2,+P0> cc.dd
<f1r.3,+P0> ee.ff<$>
<f1r.4,+P0> aa
<f1r.5,+P0> <%>yy
<f1v> <! $L=B>
<f1v.1,+P0> aa""".splitlines()
    data = paragraphs(lines)
    rooms = [0, 1, 1, 2, 3, 3, 4]
    sides = bins(rooms)
    picks = [pick(weights([1, 0, 1], top-bottom), .5) for top, bottom in sides]
    tests = {
        'blocks': [[len(b) for _, b in data[k]] for k in ('A', 'B')] == [[3, 1, 1], [1]],
        'two prior lines': [p for p, b in data['A'] if len(b) >= 3] == ['f1r'],
        'physical units': parse_line("c'h<->@123;,?")[0] == 5,
        'terciles': sides == [(0, 1)]*3 + [(0, 0)] + [(1, 0)]*3,
        'overlap': bins([1, 1, 1]) == [(1, 1)]*3,
        'positive plant': difference(picks, sides, mutate) == 2,
    }
    failed = [k for k, ok in tests.items() if not ok]
    if failed:
        raise SystemExit('Toy failed: '+str(failed))
    return [('check', 'status')] + [(k, 'pass') for k in tests]


def emit(name, rows, verify):
    buf = io.StringIO()
    csv.writer(buf, lineterminator='\n').writerows(rows)
    data = buf.getvalue().encode()
    path = OUT/(name+'.csv')
    if verify:
        if path.read_bytes() != data:
            raise SystemExit('Mismatch in '+name)
    else:
        path.write_bytes(data)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--verify', action='store_true')
    p.add_argument('--mutate', action='store_true')
    opts = p.parse_args()
    emit('toy', toy(opts.mutate), opts.verify)
    print("Toy passed")
