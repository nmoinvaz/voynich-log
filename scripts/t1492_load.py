import re, sys

def zl_pages(path, brace='delete', alt='first', comma='split', labels=False, extra_ok=True):
    pages = {}; order = []; cur = None; lang = {}
    for ln in open(path, encoding='utf-8', errors='replace'):
        ln = ln.rstrip('\n')
        if ln.startswith('#') or not ln.strip():
            continue
        m = re.match(r'<(f\w+)>\s+<!(.*)>', ln)
        if m and ',' not in m.group(1):
            cur = m.group(1); order.append(cur)
            mm = re.search(r'\$L=(\w)', m.group(2)); lang[cur] = mm.group(1) if mm else '?'
            pages[cur] = []
            continue
        m = re.match(r'<(f\w+)\.(\d+)[^>]*,([^>]*)>\s+(.*)$', ln)
        if not m:
            continue
        pid, _, loc, txt = m.groups()
        if pid not in pages:
            continue
        if not labels and not loc[:1] in '@+*=&':   # placeholder; loc type is after comma
            pass
        pages[pid].append((loc, txt))
    return pages, order, lang

def clean(txt, brace='delete', alt='first', comma='split'):
    txt = re.sub(r'<![^>]*>', '', txt)
    txt = re.sub(r'<%>|<\$>', '', txt)
    txt = re.sub(r'@\d+;', '', txt)
    if brace == 'delete':
        txt = re.sub(r'\{[^}]*\}', '', txt)
    else:
        txt = re.sub(r'\{([^}]*)\}', r'\1', txt)
    txt = re.sub(r'\[([^:\]]*):([^\]]*)\]', (r'\1' if alt == 'first' else r'\2'), txt)
    txt = re.sub(r'<[^>]*>', '.', txt)
    txt = txt.replace('-', '').replace('=', '')
    txt = txt.replace(',', '.' if comma == 'split' else '')
    words = [w for w in txt.split('.') if w]
    return words
