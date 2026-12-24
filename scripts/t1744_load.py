"""T1744 loaders: IVTFF lines, words, GC2a to EVA, twin list. Standard library only."""
import json
import re

LOC = re.compile(r'^<([^>]*?)(?:,([^>]*))?>\s?(.*)$')


def read_ivtff(path):
    """Return (lines, lang). lines: list of (page, num, locator, typ, text) in file order."""
    lines = []
    lang = {}
    with open(path, encoding='latin-1') as fh:
        for raw in fh:
            raw = raw.rstrip('\n')
            if not raw.strip() or raw.startswith('#'):
                continue
            m = LOC.match(raw)
            if not m:
                continue
            head, loc, text = m.groups()
            if loc is None:
                mm = re.search(r'\$L=(\S)', text)
                if mm and head not in lang:
                    lang[head] = mm.group(1)
                continue
            p, _, n = head.rpartition('.')
            mn = re.match(r'(\d+)', n)
            if not p or not mn:
                continue
            lines.append((p, int(mn.group(1)), loc[:1], loc[1:], text))
    return lines, lang


def first_reading(s):
    """Replace every [a:b] by a, depth aware (braces may sit inside)."""
    out = []
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == '[':
            depth = 0
            j = i + 1
            first = []
            seen = False
            while j < n:
                c = s[j]
                if c == '{':
                    depth += 1
                elif c == '}':
                    depth -= 1
                elif c == ']' and depth == 0:
                    break
                elif c == ':' and depth == 0:
                    seen = True
                if not seen:
                    first.append(c)
                j += 1
            out.append(''.join(first))
            i = j + 1
        else:
            out.append(ch)
            i += 1
    return ''.join(out)


def load_gc_table(path):
    return json.load(open(path))['GC']


def words_of(text, brace='keep', gc=None, hi='?', bang_bad=False):
    """Split a text field into words; unreadable words contain '?'."""
    t = re.sub(r'\s+', '', text)
    t = re.sub(r'<->|<~>', '.', t)
    t = re.sub(r'<[^>]*>', '', t)
    t = first_reading(t)
    if brace == 'keep':
        t = t.replace('{', '').replace('}', '')
    else:
        t = re.sub(r'\{[^}]*\}', '', t)
    t = t.replace("'", '').replace('-', '').replace('=', '')
    t = re.sub(r'@\d+;', hi, t)
    out = []
    for w in re.split(r'[.,]', t):
        if not w:
            continue
        if bang_bad and '!' in w:
            w = '?'
        if gc is not None:
            w = ''.join(gc.get(c, '?') if c != '#' else c for c in w)
        if '!' in w or re.search(r'[^a-z?#]', w):
            w = '?'
        out.append(w)
    return out


def readable(w):
    return '?' not in w


def parse_pairs(path):
    """IT2a table of t1639_pairs.md: e twins then i twins, (long, short)."""
    sec = None
    cls = None
    e, i = [], []
    for ln in open(path):
        if ln.startswith('## '):
            sec = ln[3:].strip()
        elif ln.startswith('### e runs'):
            cls = 'e'
        elif ln.startswith('### i runs'):
            cls = 'i'
        elif sec == 'IT2a' and ln.startswith('| `'):
            a = re.findall(r'`([a-z]+)`', ln)
            (e if cls == 'e' else i).append((a[0], a[1]))
    i = [p for p in i if p != ('aiiin', 'aiin')]
    return e, i
