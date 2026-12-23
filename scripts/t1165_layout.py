"""T1165 blind pass, step 1: B layout from ZL (stdlib only)."""
import re, sys, statistics

PAGE = re.compile(r'^<(f\d+[rv]\d?)>\s*<!(.*)>')
LOCUS = re.compile(r'^<(f\d+[rv]\d?)\.(\d+)[a-z]?,([@+*=\-&~])(\w)(\w?)>\s*(.*)$')


def read_pages(path, lang='B', conv=None):
    conv = conv or {}
    pages = []
    cur = None
    for raw in open(path, encoding='utf-8'):
        raw = raw.rstrip('\n')
        m = PAGE.match(raw)
        if m:
            attrs = dict(a.split('=', 1) for a in re.findall(r'\$\w=\S+', m.group(2)) if False) or \
                {a[1]: a[3:] for a in re.findall(r'\$\w=\S+', m.group(2))}
            cur = {'name': m.group(1), 'attrs': attrs, 'rows': []}
            pages.append(cur)
            continue
        if cur is None or raw.startswith('#'):
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        cur['rows'].append((m.group(1) + '.' + m.group(2), m.group(4), m.group(6)))
    return [p for p in pages if p['attrs'].get('L') == lang]


def clean_words(text, conv):
    t = re.sub(r'<![^>]*>', '', text)
    start = '<%>' in t
    end = '<$>' in t
    t = re.sub(r'<[^>]*>', lambda m: conv.get('tag_sub', '.') if m.group(0) == '<->' or m.group(0) == '<~>' else '', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = re.sub(r'@\d+;', 'X', t)
    if conv.get('brace', 'keep') == 'keep':
        t = t.replace('{', '').replace('}', '')
    else:
        t = re.sub(r'\{[^}]*\}', '', t)
    seps = conv.get('seps', '.,')
    words = [w for w in re.split('[' + re.escape(seps) + r'\s]+', t) if w]
    return words, start, end


def layout(path, conv=None):
    conv = conv or {}
    out = []
    for p in read_pages(path):
        paras = []
        curp = None
        for loc, typ, text in p['rows']:
            if typ != 'P':
                continue
            words, start, end = clean_words(text, conv)
            if start or curp is None:
                curp = []
                paras.append(curp)
            curp.append(words)
            if end:
                curp = None
        out.append((p['name'], paras))
    return out


if __name__ == '__main__':
    path = sys.argv[1]
    lay = layout(path)
    n_par = sum(len(ps) for _, ps in lay)
    sizes = [sum(len(l) for l in para) for _, ps in lay for para in ps]
    print('pages', len(lay), 'paragraphs', n_par, 'tokens', sum(sizes), 'median', statistics.median(sizes), 'max', max(sizes))
