import re, sys, collections

HDR = re.compile(r'^<(f[0-9a-zA-Z]+)>\s+<!(.*)>')
LINE = re.compile(r'^<(f[0-9a-zA-Z]+)\.(\d+)[a-z]?,([^>]*)>\s*(.*)$')

DEFAULT = dict(comma='space', apos='keep', branch=0, gaps='space', q='readable', fros='exclude')

def words_of(text, o):
    gap = {'space': '.', 'join': ''}[o['gaps']]
    text = text.replace('<->', gap).replace('<~>', gap)
    text = re.sub(r'<[^>]*>', '', text)
    text = re.sub(r'\[([^\[\]:]*):([^\[\]]*)\]', lambda m: m[1 + o['branch']], text)
    text = text.replace('{', '').replace('}', '')
    if o['apos'] == 'drop': text = text.replace("'", '')
    c = o['comma']
    text = text.replace(',', {'space': '.', 'join': '', 'drop': ''}[c])
    return [w for w in text.split('.') if w]

def cells(path, o=None):
    """{ 'A': [(page,line,word)...], 'B': [...] } P lines only, by page $L."""
    o = {**DEFAULT, **(o or {})}
    lang, out = {}, {'A': [], 'B': []}
    page = None
    for ln, raw in enumerate(open(path, encoding='utf-8'), 1):
        raw = raw.rstrip('\n')
        m = HDR.match(raw)
        if m:
            page = m[1]; lang[page] = dict(re.findall(r'\$(\w)=([^\s>]+)', m[2])).get('L'); continue
        m = LINE.match(raw)
        if not m: continue
        if not re.match(r'^[@+*=&\-]?P', m[3]):
            continue
        if o['fros'] == 'exclude' and m[1] == 'fRos': continue
        if lang.get(m[1]) not in ('A', 'B'): continue
        for w in words_of(m[4], o):
            if o['q'] == 'dropword' and '?' in w: continue
            if o['q'] == 'readable' and not w.isalpha(): continue
            out[lang[m[1]]].append((m[1], ln, w))
    return out

if __name__ == '__main__':
    d = sys.argv[1]
    for f in ('ZL3b-n.txt', 'IT2a-n.txt'):
        c = cells(f'{d}/{f}')
        print(f, {k: len(v) for k, v in c.items()})
