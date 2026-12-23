import re, csv, collections

def words(t):
    t = re.sub(r'<[^>]*>', '.', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
    t = re.sub(r'[{}\']', '', t)
    return [w for w in re.split(r'[.,]', t) if w]

def load(path):
    pages = []
    for ln, line in enumerate(open(path, encoding='latin-1'), 1):
        m = re.match(r'<(f[0-9a-z]+)>\s+<!(.*)>', line)
        if m:
            pages.append({'f': m.group(1), 'a': dict(re.findall(r'\$(\w)=(\S+)', m.group(2))),
                          'lines': [], 'n': len(pages), 'ln': ln})
            continue
        m = re.match(r'<(f[0-9a-z]+)\.(\d+)[a-z]?,([@+*=&-])(\w+)>\s+(.*)', line)
        if m and pages and pages[-1]['f'] == m.group(1):
            pages[-1]['lines'].append((m.group(3), m.group(4), words(m.group(5))))
    for p in pages:
        paras = []
        for fl, ty, w in p['lines']:
            if not ty.startswith('P'):
                continue
            if fl in '@*' or not paras:
                paras.append([])
            paras[-1].append(w)
        p['paras'] = paras
        p['pw'] = sum(len(x) for q in paras for x in q)
    return pages

def foldout(f):
    return re.match(r'f\d+[rv]\d', f) is not None

def folnum(f):
    return int(re.match(r'f(\d+)', f).group(1))

def order_pages(pages, leaves):
    names = {p['f']: p for p in pages}
    first = pages[0]['f']
    m_idx = [i for i, p in enumerate(pages) if p['a'].get('Q') == 'M']
    new = list(pages)
    seq = []
    for lf in leaves:
        seq += [names['f%dr' % lf], names['f%dv' % lf]]
    assert len(seq) == len(m_idx)
    for i, p in zip(m_idx, seq):
        new[i] = p
    return new
