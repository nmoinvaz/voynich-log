"""T1579 parser and statistics for the independent recount of T762. Standard library only."""
import re

HDR = re.compile(r'^<(f[^>\s,]*)>\s+<!(.*)>\s*$')
LINE = re.compile(r'^<(f[^>\s,]*)\.(\d+)[a-z]*,([^>]*)>\s*(.*)$')
UNIT = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
CODE = re.compile(r"@\d+;")


def hdr_fields(s):
    return dict(m.groups() for m in re.finditer(r'\$(\w)=(\S+)', s))


def load(path):
    """pages in file order: dict(name, f(header fields), lines=[dict(n, loc, raw)])"""
    pages, cur = [], None
    with open(path, encoding='latin-1') as fh:
        for ln in fh:
            ln = ln.rstrip('\n')
            if not ln or ln[0] == '#':
                continue
            m = HDR.match(ln)
            if m:
                cur = dict(name=m.group(1), f=hdr_fields(m.group(2)), lines=[])
                pages.append(cur)
                continue
            m = LINE.match(ln)
            if m and cur is not None and m.group(1) == cur['name']:
                cur['lines'].append(dict(n=int(m.group(2)), loc=m.group(3), raw=m.group(4)))
    return pages


def clean(raw, brace='keep', comma_splits=True, gap='split'):
    """returns (is_head, list of word strings with @NNN; codes kept as tokens)"""
    head = '<%>' in raw
    s = re.sub(r'<!.*?>', '', raw)
    s = s.replace('<%>', '').replace('<$>', '')
    s = s.replace('<->', '.' if gap == 'split' else '').replace('<~>', '.' if gap == 'split' else '')
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r'\[([^\[\]:]*):[^\[\]]*\]', r'\1', s)
    if brace == 'keep':
        s = s.replace('{', '').replace('}', '')
    else:
        s = re.sub(r'\{[^}]*\}', '', s)
    s = re.sub(r'<[^>]*>', '', s)
    seps = r'[.,]' if comma_splits else r'[.]'
    if not comma_splits:
        s = s.replace(',', '')
    words = [w for w in re.split(seps, s) if w]
    return head, words


def units(w):
    return UNIT.findall(w)


def dropped_logged(w):
    return bool(CODE.search(w)) or '?' in w or "'" in w


def line_words(raw, reader='written', brace='keep', comma_splits=True, gap='split'):
    head, words = clean(raw, brace, comma_splits, gap)
    if reader == 'logged':
        words = [w for w in words if not dropped_logged(w)]
    return head, words


def paragraphs(page, reader='written', brace='keep', comma_splits=True, lead=False, gap='split'):
    """list of paragraphs, each a list of word lists (one per line); only P loci"""
    out, cur = [], None
    for L in page['lines']:
        if len(L['loc']) < 2 or L['loc'][1] != 'P':
            continue
        head, words = line_words(L['raw'], reader, brace, comma_splits, gap)
        if head:
            cur = []
            out.append(cur)
        elif cur is None:
            if not lead:
                continue
            cur = []
            out.append(cur)
        cur.append(words)
    return out


def share(words, kinds=('p', 'f')):
    u = [x for w in words for x in units(w)]
    if not u:
        return None
    return sum(1 for x in u if x in kinds) / len(u)


def mlen(words):
    if not words:
        return None
    return sum(len(units(w)) for w in words) / len(words)
