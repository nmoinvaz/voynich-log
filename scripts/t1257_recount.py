"""Recount of T660. Usage: t1257_recount.py DL WT OUT [--batches N] [--set key=value]"""
import argparse, csv, ctypes, json, random, re, sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

CONV = {
    'pages': 'rv',        # all | rv (only f<n>r/v pages, so fRos is skipped)
    'start': 'at_or_pct', # at_or_pct | pct
    'carry': '0',         # 1: a dropped line's paragraph start passes to the next kept line
    'gaps': 'split',      # split | join  (<->)
    'tilde': 'join',      # split | join  (<~>)
    'apos': 'keep',       # drop | keep
    'zl_word': 'az',      # az | noq (readable unless it holds '?')
    'roles': 'only-first-last-second',  # or only-first-second-last
    'draw_p': 'le',       # le | lt
    'gc_space': 'remove', # remove | keep  (whitespace inside a GC word)
    'adjacent': 'kept',   # kept | file  (file: no pair over a dropped line)
    'benched': 'yes',     # yes | no  (no: only k t p f count as gallows)
}
GLYPH = re.compile(r'cth|ckh|cph|cfh|ch|sh|.')
UNIT = re.compile(r'@\d+;|.')
GALLOWS = {'k', 't', 'p', 'f', 'ckh', 'cth', 'cph', 'cfh'}
FILES = {'ZL3b': 'ZL3b-n.txt', 'IT2a': 'IT2a-n.txt', 'GC2a': 'GC2a-n.txt'}
BATCH = 2000


def read(path, loader):
    """P lines in file order with raw tokens. loader 'line' builds openings, 'token' counts words."""
    pages, lines, seen = {}, [], set()
    for number, raw in enumerate(path.read_text(encoding='latin-1').splitlines(), 1):
        if not raw or raw.startswith('#'):
            continue
        head = re.match(r'^<(f\w+)>\s*(.*)$', raw)
        if head:
            meta = dict(re.findall(r'\$(\w)=(\w+)', head[2]))
            pages[head[1]] = (meta.get('L', '?'), meta.get('I', '?'))
            continue
        m = re.match(r'^<(f\w+)\.(\d+),(.)(.)(\w*)>\s*(.*)$', raw)
        if not m:
            raise SystemExit(f'unparsed {path.name}:{number}')
        page, num, marker, kind, _, text = m.groups()
        if kind != 'P' or (CONV['pages'] == 'rv' and not re.match(r'^f\d+[rv]\d?$', page)):
            continue
        text = re.sub(r'<!.*?>', '', text)
        pct = '<%>' in text
        if CONV['gaps'] == 'split':
            text = text.replace('<->', '.')
        if loader == 'token' or CONV['tilde'] == 'split':
            text = text.replace('<~>', '.')
        text = re.sub(r'<.*?>', '', text)
        text = re.sub(r'\[([^:\]]*)(?::[^\]]*)?\]', r'\1', text)
        text = text.replace('{', '').replace('}', '')
        if CONV['apos'] == 'drop':
            text = text.replace("'", '')
        if loader == 'token':
            text = re.sub(r'\s+', '', text)
        start = pct or page not in seen or (CONV['start'] == 'at_or_pct' and marker == '@')
        seen.add(page)
        lang, illus = pages[page]
        lines.append({'page': page, 'num': int(num), 'line': number, 'lang': lang, 'illus': illus,
                      'start': start, 'tokens': [t for t in re.split(r'[.,]', text) if t]})
    return lines


def plain(token):
    if CONV['zl_word'] == 'noq':
        return token if '?' not in token else None
    return token if re.fullmatch('[a-z]+', token) else None


def render(token, table):
    if CONV['gc_space'] == 'remove':
        token = re.sub(r'\s+', '', token)
    return ''.join(table.get(u, '?') for u in UNIT.findall(token))


def paragraphs(lines, word):
    """Runs of kept lines; each kept line gets its first readable word's gallows flag."""
    paras, pending, dropped, page, last = [], False, False, None, None
    for ln in lines:
        if ln['page'] != page:
            page, pending, dropped = ln['page'], False, False
        first = next((w for w in map(word, ln['tokens']) if w), None)
        if first is None:
            pending, dropped = pending or (ln['start'] and CONV['carry'] == '1'), True
            continue
        opening = GLYPH.match(first)[0]
        if CONV['benched'] == 'no' and len(opening) > 1:
            opening = ''
        entry = dict(ln, word=first, gallows=opening in GALLOWS, after_drop=dropped)
        if ln['start'] or pending or last != ln['page']:
            paras.append([])
        paras[-1].append(entry)
        pending, dropped, last = False, False, ln['page']
    return paras


def role(i, n):
    if n == 1:
        return 'only'
    if i == 0:
        return 'first'
    if CONV['roles'] == 'only-first-second-last' and i == 1:
        return 'second'
    if i == n - 1:
        return 'last'
    return 'second' if i == 1 else 'middle'


def section_lines(paras, sec):
    out = []
    for para in paras:
        if para[0]['lang'] != sec:
            continue
        out += [dict(ln, role=role(i, len(para)), head=i == 0) for i, ln in enumerate(para)]
    pairs = {'within': [], 'across': []}
    for i in range(len(out) - 1):
        if out[i]['page'] == out[i + 1]['page'] and not (CONV['adjacent'] == 'file' and out[i + 1]['after_drop']):
            pairs['across' if out[i + 1]['head'] else 'within'].append((i, i + 1))
    return out, pairs


def pools_of(lines, pool):
    pools = {}
    for i, ln in enumerate(lines):
        key = (ln['illus'], ln['role']) if pool == 'type' else (ln['page'], ln['role'])
        pools.setdefault(key, []).append(i)
    return list(pools.values())


def expectation(lines, pairs, pools):
    where = {i: k for k, members in enumerate(pools) for i in members}
    count = [(sum(lines[i]['gallows'] for i in m), len(m)) for m in pools]
    total = Fraction(0)
    for i, j in pairs:
        (g1, n1), (g2, n2) = count[where[i]], count[where[j]]
        total += Fraction(g1 * (g1 - 1), n1 * (n1 - 1)) if where[i] == where[j] else Fraction(g1 * g2, n1 * n2)
    return total


def draw(lines, pairs, pools, observed, seed, batches):
    """Per batch, the number of draws with O at or below (or below) the observed O."""
    n = len(lines)
    below = {}
    for kind, items in pairs.items():
        below[kind] = [n] * n
        for i, j in items:
            below[kind][i] = j
    fixed, random_pools = [], []
    for members in pools:
        g = sum(lines[i]['gallows'] for i in members)
        if g == len(members):
            fixed += members
        elif g:
            random_pools.append((members, g))
    hits = {kind: [] for kind in pairs}
    for b in range(batches):
        sample = random.Random(f'{seed}:{b}').sample
        count = dict.fromkeys(pairs, 0)
        for _ in range(BATCH):
            chosen = list(fixed)
            for members, g in random_pools:
                chosen += sample(members, g)
            flags = bytearray(n + 1)
            for i in chosen:
                flags[i] = 1
            for kind, nxt in below.items():
                o = sum([flags[nxt[i]] for i in chosen])
                count[kind] += o <= observed[kind] if CONV['draw_p'] == 'le' else o < observed[kind]
        for kind in pairs:
            hits[kind].append(count[kind])
    return hits


def adapter(out, dl, wt, table):
    md = (wt / 'results/t442/t442b_map.md').read_text(encoding='utf-8')
    section = md.split('### GC (', 1)[1].split('\n### ', 1)[0]
    zl_tab, it_tab = {}, {}
    for line in section.splitlines():
        m = re.match(r'^\| `(.+?)` \|(.*)$', line)
        if m:
            cells = [c.strip() for c in m[2].split('|')]
            zl_tab[m[1]], it_tab[m[1]] = cells[4], cells[5]
    files = {k: read(dl / 'ivtff' / v, 'token') for k, v in FILES.items()}
    for ref, column, tab in (('ZL3b', 'IT2a', it_tab), ('IT2a', 'ZL', zl_tab)):
        other = {(l['page'], l['num']): l['tokens'] for l in files[ref]}
        same = total = 0
        for ln in files['GC2a']:
            r = other.get((ln['page'], ln['num']))
            if r is None or len(r) != len(ln['tokens']):
                continue
            total += len(r)
            same += sum(render(a, tab) == b for a, b in zip(ln['tokens'], r))
        out.append(('adapter', ref, '-', '-', column, 'tokens', str(total)))
        out.append(('adapter', ref, '-', '-', column, 'identity', f'{same / total:.3f}'))
    tokens = [t for ln in files['GC2a'] for t in ln['tokens']]
    out.append(('adapter', 'GC2a', '-', '-', '-', 'tokens', str(len(tokens))))
    out.append(('adapter', 'GC2a', '-', '-', '-', 'lost', str(sum('?' in render(t, table) for t in tokens))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dl', type=Path)
    ap.add_argument('wt', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('--batches', type=int, default=20)
    ap.add_argument('--set', action='append', default=[])
    args = ap.parse_args()
    for item in args.set:
        key, value = item.split('=')
        if key not in CONV:
            raise SystemExit(f'unknown convention {key}')
        CONV[key] = value
    if sys.platform == 'win32':
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        if not k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000):
            raise SystemExit('could not lower priority')

    table = json.loads((args.wt / 'results/t442/t442b_tables.json').read_text(encoding='utf-8'))['GC']

    def gc_word(t):
        r = render(t, table)
        return None if '?' in r else r

    out, flags = [], []
    adapter(out, args.dl, args.wt, table)
    for reading, name in FILES.items():
        paras = paragraphs(read(args.dl / 'ivtff' / name, 'line'), gc_word if reading == 'GC2a' else plain)
        for sec in 'AB':
            lines, pairs = section_lines(paras, sec)
            for field, value in (('lines', len(lines)), ('paragraphs', sum(l['head'] for l in lines)),
                                 ('gallows', sum(l['gallows'] for l in lines))):
                out.append(('size', reading, sec, '-', '-', field, str(value)))
            flags += [(reading, sec, l['page'], l['num'], l['line'], l['role'], int(l['gallows']), l['word'])
                      for l in lines]
            observed = {k: sum(lines[i]['gallows'] and lines[j]['gallows'] for i, j in v) for k, v in pairs.items()}
            for pool in ('type', 'page'):
                pools = pools_of(lines, pool)
                movable = sum(len(m) for m in pools if len(m) > 1) / len(lines)
                out.append(('cell', reading, sec, pool, '-', 'movable', f'{movable * 100:.2f}%'))
                hits = draw(lines, pairs, pools, observed, f't1257:{reading}:{sec}:{pool}', args.batches)
                for kind in ('within', 'across'):
                    e = expectation(lines, pairs[kind], pools)
                    total = sum(hits[kind])
                    for field, value in (('line_pairs', len(pairs[kind])), ('O', observed[kind]),
                                         ('E', f'{float(e):.3f}'),
                                         ('O/E', f'{float(observed[kind] / e):.3f}'),
                                         ('hits', total), ('draws', args.batches * BATCH),
                                         ('p_first_batch', f'{(1 + hits[kind][0]) / (BATCH + 1):.5f}'),
                                         ('p_pooled', f'{(1 + total) / (args.batches * BATCH + 1):.5f}')):
                        out.append(('cell', reading, sec, pool, kind, field, str(value)))

    args.out.mkdir(parents=True, exist_ok=True)
    for name, header, rows in (
            ('values.csv', ('table', 'reading', 'section', 'pool', 'pairs', 'field', 'value'), out),
            ('lines.csv', ('reading', 'section', 'page', 'locus', 'file_line', 'role', 'gallows', 'word'), flags)):
        with open(args.out / name, 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh, lineterminator='\n')
            w.writerow(header)
            w.writerows(rows)


if __name__ == '__main__':
    main()
