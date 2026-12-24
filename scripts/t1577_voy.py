"""T1577: own ZL3b loader (standard library only)."""
import re

UNITS = ('cth', 'ckh', 'cph', 'cfh', 'ch', 'sh')
_UNIT_RE = re.compile('|'.join(UNITS) + '|.')


def signs(word):
    return _UNIT_RE.findall(word)


def clean(body, brace='delete', alt='first', comma='break', gap='break', drop_q=True, ap='drop'):
    """Return list of segments (each a list of words); a gap splits segments."""
    s = body
    s = re.sub(r'<!@?[^>]*>', '', s)          # comments, extended-char notes
    s = s.replace('<%>', '').replace('<$>', '')
    segs = re.split(r'<[-~]>', s) if gap == 'break' else [re.sub(r'<[-~]>', '.', s)]
    out = []
    for sg in segs:
        sg = re.sub(r'<[^>]*>', '', sg)
        if brace == 'delete':
            sg = re.sub(r'\{[^}]*\}', '', sg)
        else:
            sg = re.sub(r'\{([^}]*)\}', r'\1', sg)
        if alt == 'first':
            sg = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', sg)
        else:
            sg = re.sub(r'\[[^:\]]*:([^\]]*)\]', r'\1', sg)
        if ap == 'drop':
            sg = sg.replace("'", '')
        sg = sg.replace(',', '.') if comma == 'break' else sg.replace(',', '')
        sg = re.sub(r'@\d+;', 'X', sg)
        ws = [w for w in sg.split('.') if w]
        if drop_q:
            ws = [w for w in ws if '?' not in w]
        out.append(ws)
    return out


def load(path, loci='P', flags='@+*=&-', sub=None, **kw):
    """Return list of pages: dict(page, lang, hand, lines=[segments]) for pages with $L A or B.
    loci: string of locus-type letters kept (P paragraph, L label, C circular, R radial)."""
    pages = []
    cur = None
    hdr = re.compile(r'^<(f\d+[rv]\d?)>\s+<!(.*)>')
    line = re.compile(r'^<(f\d+[rv]\d?)\.(\d+)[a-z]?,([@+*=&-])([A-Za-z])(\w*)>\s+(.*)$')
    for ln in open(path, encoding='utf-8'):
        ln = ln.rstrip('\n')
        if ln.startswith('#'):
            continue
        m = hdr.match(ln)
        if m:
            attrs = dict(a.split('=', 1) for a in m.group(2).split() if a.startswith('$'))
            cur = {'page': m.group(1), 'lang': attrs.get('$L'), 'hand': attrs.get('$H'),
                   'lines': []}
            pages.append(cur)
            continue
        m = line.match(ln)
        if m and cur is not None and m.group(4) in loci and m.group(3) in flags and (sub is None or m.group(5)[:1] in sub or m.group(5)=='' and '' in sub):
            segs = clean(m.group(6), **kw)
            cur['lines'].append(segs)
    return pages


def layout(pages, lang, split_gap=False):
    """Lines as lists of words for pages of one Currier language."""
    out = []
    for p in pages:
        if p['lang'] != lang:
            continue
        for segs in p['lines']:
            if split_gap:
                for sg in segs:
                    if sg: out.append(sg)
            else:
                ws = [w for sg in segs for w in sg]
                if ws: out.append(ws)
    return out
