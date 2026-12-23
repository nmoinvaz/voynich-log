"""Recount T365's paragraph-edge word shares from ZL3b.

usage: t1361_recount.py DLDIR OUTDIR [--set key=value ...]
"""
import json
import os
import re
import sys
from collections import Counter
from fractions import Fraction

DEFAULTS = {
    'alt': 'first',        # first|second reading of [a:b]
    'bad': 'skip',         # skip to the next readable word | drop the line
    'comma': 'split',      # split|join
    'gap': 'split',        # split|join at <-> and <~>
    'rare': 'drop',        # @nnn; makes the word unreadable | is deleted from it
    'brace': 'keep',       # keep|drop the letters inside braces
    'other': 'edge',       # edge: not starting (ending) a paragraph | inner: neither
    'para': 'marks',       # marks: <%>..<$> | unit: each run of =P-closed loci
    'loci': 'P',           # P|all
}

HEADER = re.compile(r'^<(f\w+)>\s*(?:<!(.*)>)?\s*$')
LOCUS = re.compile(r'^<(f\w+)\.(\w+),(.)(.)([^>;]?)(?:;\w)?>\s*(.*)$')
ROWS = [('A', 'H'), ('A', 'P'), ('B', 'B'), ('B', 'H'), ('B', 'S')]


def low_priority():
    if os.name == 'nt':
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def words(text, o):
    text = re.sub(r'<![^>]*>', '', text)
    text = re.sub(r'<[-~]>', '.' if o['gap'] == 'split' else '', text)
    text = re.sub(r'<[^>]*>', '', text)
    group = 1 if o['alt'] == 'first' else 2
    text = re.sub(r'\[([^\]:]*):([^\]:]*)[^\]]*\]', lambda m: m.group(group), text)
    if o['brace'] == 'keep':
        text = text.replace('{', '').replace('}', '')
    else:
        text = re.sub(r'\{[^}]*\}', '', text)
    if o['rare'] == 'delete':
        text = re.sub(r'@\d+;', '', text)
    else:
        text = re.sub(r'@(\d+);', r'@\1', text)
    if o['comma'] == 'join':
        text = text.replace(',', '')
    return [w for w in re.split(r'[.,\s]+', text) if w]


def edge(ws, i, o):
    """First (i=0) or last (i=-1) word of a line, or None."""
    good = [w for w in ws if re.fullmatch('[a-z]+', w)]
    if not good:
        return None
    if o['bad'] == 'drop' and ws[i] != good[i]:
        return None
    return good[i]


def read(path):
    pages = []
    with open(path, encoding='utf-8', errors='replace') as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip('\r\n')
            if line.startswith('#') or not line.strip():
                continue
            m = LOCUS.match(line)
            if m:
                page, num, mark, typ, _, text = m.groups()
                assert pages and pages[-1]['page'] == page, line
                pages[-1]['lines'].append(
                    {'n': n, 'locus': f'{page}.{num}', 'mark': mark, 'type': typ, 'text': text})
                continue
            m = HEADER.match(line)
            assert m, (n, line)
            pages.append({'page': m.group(1), 'vars': dict(re.findall(r'\$(\w)=(\w+)', m.group(2) or '')),
                          'lines': []})
    return pages


def paragraphs(lines, o, odd):
    """Lists of line records; lines outside every paragraph come back alone, flagged."""
    out, cur = [], None
    for ln in lines:
        start = '<%>' in ln['text']
        end = '<$>' in ln['text']
        if o['para'] == 'unit':
            start = cur is None
        if start:
            if cur:
                odd.append(('start inside an open paragraph', ln['n'], ln['locus']))
                out.append((True, cur))
            cur = []
        if cur is None:
            odd.append(('line outside a paragraph', ln['n'], ln['locus']))
            out.append((False, [ln]))
            continue
        cur.append(ln)
        if end:
            out.append((True, cur))
            cur = None
    if cur:
        odd.append(('paragraph open at page end', cur[-1]['n'], cur[-1]['locus']))
        out.append((True, cur))
    return out


def count(pages, o):
    secs, odd = {}, []
    for p in pages:
        key = (p['vars'].get('L'), p['vars'].get('I'))
        lines = [ln for ln in p['lines'] if o['loci'] == 'all' or ln['type'] == 'P']
        if not lines:
            continue
        s = secs.setdefault(key, {'n': 0, 'first': [], 'last': [], 'ofirst': [], 'olast': []})
        for is_par, par in paragraphs(lines, o, odd):
            s['n'] += is_par
            for j, ln in enumerate(par):
                opens = is_par and j == 0
                closes = is_par and j == len(par) - 1
                ws = words(ln['text'], o)
                for i, here, edge_key, other_key in ((0, opens, 'first', 'ofirst'),
                                                     (-1, closes, 'last', 'olast')):
                    if o['other'] == 'inner' and not here and (opens or closes):
                        continue
                    w = edge(ws, i, o)
                    if w is not None:
                        s[edge_key if here else other_key].append((w, ln['n'], ln['locus']))
    return secs, odd


def percent(c, n):
    return round(Fraction(100 * c, n))


def summarize(s):
    out = {'paragraphs': s['n']}
    for key in ('first', 'last', 'ofirst', 'olast'):
        items = s[key]
        c = Counter(w for w, _, _ in items)
        ranked = c.most_common()
        top, k = ranked[0]
        # paragraph shares are over paragraphs, reference shares over the other lines counted
        den = s['n'] if key in ('first', 'last') else len(items)
        top3 = sum(v for _, v in ranked[:3])
        out[key] = {'top': top, 'count': k, 'den': den, 'words': len(items), 'pct': percent(k, den),
                    'top3_count': top3, 'top3_pct': percent(top3, den),
                    'top3_words': ranked[:3], 'ties': [w for w, v in ranked if v == k],
                    'lines': [[n, loc] for w, n, loc in items if w == top]}
    for key in ('first', 'last'):
        d = out[key]
        if 100 * d['count'] >= 25 * d['den']:
            d['call'] = 'consistent'
        elif 10 * d['count'] < d['den'] and 5 * d['top3_count'] < d['den']:
            d['call'] = 'refuted'
        else:
            d['call'] = 'undecided'
    return out


def run(dl, o):
    pages = read(os.path.join(dl, 'ivtff', 'ZL3b-n.txt'))
    secs, odd = count(pages, o)
    big = sorted(k for k, s in secs.items() if k[0] and s['n'] >= 30)
    return {
        'options': o,
        'sections_30_plus': [' '.join(k) for k in big],
        'all_sections': {f'{k[0] or "-"} {k[1] or "-"}': s['n'] for k, s in sorted(secs.items(), key=str)},
        'rows': {' '.join(k): summarize(secs[k]) for k in big if k in secs},
        'oddities': odd,
    }


def table(res):
    out = ['| Row | Paragraphs | First: top, share, top 3 | Last: top, share, top 3 | Other: first / last |',
           '|---|---:|---|---|---|']
    for name, r in res['rows'].items():
        f, l, a, b = r['first'], r['last'], r['ofirst'], r['olast']
        out.append(f"| {name} | {r['paragraphs']} | {f['top']} {f['count']}/{f['den']} ({f['pct']}%), "
                   f"{f['top3_count']} ({f['top3_pct']}%), {f['call']} | {l['top']} {l['count']}/{l['den']} "
                   f"({l['pct']}%), {l['top3_count']} ({l['top3_pct']}%), {l['call']} | {a['top']} "
                   f"{a['count']}/{a['den']} ({a['pct']}%) / {b['top']} {b['count']}/{b['den']} ({b['pct']}%) |")
    return '\n'.join(out) + '\n'


def main():
    low_priority()
    args = sys.argv[1:]
    o = dict(DEFAULTS)
    while '--set' in args:
        i = args.index('--set')
        k, v = args[i + 1].split('=')
        assert k in o, k
        o[k] = v
        del args[i:i + 2]
    dl, outdir = args
    res = run(dl, o)
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, 'recount.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write('\n')
    with open(os.path.join(outdir, 'recount.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(table(res))
    print(table(res), end='')
    print('sections', res['all_sections'])
    print('oddities', Counter(x[0] for x in res['oddities']))


if __name__ == '__main__':
    main()
