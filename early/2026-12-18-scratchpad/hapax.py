import re, sys
from collections import Counter
path = sys.argv[1]
pages = {}
cur = None; curI = None
lz = []; cz = []; pharma = []
for line in open(path, encoding='latin-1'):
    line = line.rstrip('\n')
    if line.startswith('#') or not line.strip(): continue
    m = re.match(r'^<(f[0-9]+[rv][0-9]*)>\s*<!(.*)>', line)
    if m:
        cur = m.group(1); hdr = m.group(2)
        mi = re.search(r'\$I=(\w)', hdr); curI = mi.group(1) if mi else None
        continue
    m = re.match(r'^<(f[0-9]+[rv][0-9]*)\.(\d+),(.)(\w\w)>\s*(.*)$', line)
    if not m: continue
    loc = m.group(4); txt = m.group(5)
    txt = re.sub(r'<![^>]*>', '', txt)
    txt = re.sub(r'<[^>]*>', '', txt)
    txt = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', txt)
    txt = re.sub(r'\{([^}]*)\}', r'\1', txt)
    txt = txt.replace(',', '')
    if loc == 'Lz':
        lz.append(txt.replace('.', ''))
    elif loc in ('Cc',) and curI == 'Z':
        cz.extend([w for w in txt.split('.') if w])
    elif loc in ('Lf','L0') and curI == 'P':
        pharma.append(txt.replace('.', ''))
def hp(toks):
    c = Counter(toks); h = sum(1 for v in c.values() if v == 1)
    return len(toks), h, 100*h/len(toks)
print('Lz labels', hp(lz))
print('Cz words', len(cz))
for a,b in [(0,299),(300,599),(600,899)]:
    print('Cz', a+1, b, hp(cz[a:b]))
print('pharma labels', len(pharma), hp(pharma) if pharma else None)
print('Lz first 234', hp(lz[:234]))
lw = [w for l in labels for w in l.split('.') if w]
print('split labels first 299 words', hap(lw[:299]))
multi = [l for l in labels if '.' in l]
print('multiword labels', len(multi))
# paragraph-initial words in herbal pages
pinit = [words(txt)[0] for (p,n,s,t,txt) in lines if s=='@' and t.startswith('P') and '$I=H' in meta.get(p,'') and words(txt)]
print('herbal para starts', len(pinit), hap(pinit[:234]))
# line-initial words in stars pages
