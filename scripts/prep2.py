import re, json, zipfile, random, unicodedata, xml.etree.ElementTree as ET
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
DL = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/dl/'
R = '/Users/nathan/Source/voynich-research/'
LAT = "abcdefghilmnopqrstuxyz"; LAT23 = "abcdefghiklmnopqrstuxyz"
GRC = "αβγδεζηθικλμνξοπρστυφχψω"; NUM27 = "αβγδεϛζηθικλμνξοπϙρστυφχψωϡ"
HEB = "אבגדהוזחטיכלמנסעפצקרשת"; HNUM27 = HEB + "#####"   # 1-9, 10-90, 100-400, then 500-900 empty
FIN = str.maketrans("ךםןףץ", "כמנפצ")
def strip(t): t = unicodedata.normalize('NFD', t.lower()); return ''.join(c for c in t if unicodedata.category(c) != 'Mn')
def norm_lat(t):
    t = strip(t).replace('æ','ae').replace('œ','oe').replace('w','uu').replace('j','i').replace('k','c').replace('v','u')
    return ''.join(c for c in t if c in LAT)
def norm_grc(t): t = strip(t).replace('ς','σ').replace('ϲ','σ').replace('ϐ','β'); return ''.join(c for c in t if c in GRC)
def tei(path):
    x = open(path, encoding='utf-8').read(); x = x[x.find('<body'):x.rfind('</body>')]
    x = re.sub(r'<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>', ' ', x, flags=re.S); return re.sub(r'<[^>]+>', ' ', x)
def capped(words, n):
    out, k = [], 0
    for w in words:
        out.append(w); k += len(w)
        if k >= n: break
    return out
# Hebrew: WLC books; notes (qere etc.) removed; final forms folded
books = {}
with zipfile.ZipFile(DL + 'oshb/oshb.zip') as z:
    for f in sorted(x for x in z.namelist() if re.search(r'/wlc/[0-9A-Za-z]+\.xml$', x) and not x.endswith('/VerseMap.xml')):
        root = ET.fromstring(z.read(f))
        for p in root.iter():
            for c in list(p):
                if c.tag.endswith('}note'): p.remove(c)
        books[f.split('/')[-1][:-4]] = [t for t in (re.sub('[^א-ת]', '', ''.join(w.itertext())).translate(FIN) for w in root.iterfind('.//{*}w')) if t]
assert len(books) == 39 and 'Ps' in books
model = ''.join(''.join(ws) for b, ws in books.items() if b != 'Ps')
open(W + 'lm_heb.txt', 'w').write(model); open(W + 'lm_hebr.txt', 'w').write(model[::-1])
heb_words = capped(books['Ps'], 100000); open(W + 'plain_heb.txt', 'w').write(''.join(heb_words))
lat_words = [w for w in (norm_lat(t) for t in re.split(r'\s+', ' '.join(l.rstrip('\n').split('\t')[-1] for l in list(open(R + 'research/2026-11-18-opcheor-paralleles/latin/vers.tsv'))[1:]))) if w]
grc_words = capped([w for w in (norm_grc(t) for t in re.split(r'\s+', tei(DL + 'dioscorides/dioscorides.xml'))) if w], 120000)

rng = random.Random(23)
def by_order(lines): k = int(len(lines) * 0.8); return ['train'] * k + ['test'] * (len(lines) - k)
def per_letter(words, slot, m, bases, p_null=0.02):
    out = []
    for w in words:
        s = []
        for ch in w:
            q, r = divmod(slot(ch), m)
            if rng.random() < p_null: s.append('s')
            s += ['e'] * q + [bases[r]]
        out.append(s)
    return [out[i:i+8] for i in range(0, len(out), 8)]
RB = ['o', 'd', 'a', 'ch', 'k', 't', 'sh', 'e', 'i']; TAGS = ['y', 'n', 'l', 'r']
def row_runs(words, slot, m, p_null=0.02):  # each plaintext word split into runs of one row; tag written last
    out = []
    for w in words:
        run, qr = [], None
        for ch in w:
            q, r = divmod(slot(ch), m)
            if qr is not None and q != qr: out.append(run + [TAGS[qr]]); run = []
            qr = q
            if rng.random() < p_null: run.append('s')
            run.append(RB[r])
        if run: out.append(run + [TAGS[qr]])
    return [out[i:i+10] for i in range(0, len(out), 10)]
B9 = ['o','y','d','a','l','r','k','t','ch']
T = json.load(open(W + 'texts.json'))
new = {'heb_m6': per_letter(heb_words, HEB.index, 6, B9), 'heb_m7': per_letter(heb_words, HEB.index, 7, B9),
       'hnum': per_letter(heb_words, HNUM27.index, 9, B9)}
for lang, words, slots in (('lat', lat_words, LAT23), ('grc', grc_words, GRC), ('num', grc_words, NUM27), ('heb', heb_words, HEB), ('hnum', heb_words, HNUM27)):
    for m in ((9,) if lang in ('num', 'hnum') else (6, 7)):
        new[f'rw_{lang}{m}'] = row_runs(words, slots.index, m)
for k, v in new.items():
    T[k] = {'lines': v, 'split': by_order(v)}
    print(f'{k:10s} lines {len(v):5d} signs {sum(len(w) for l in v for w in l):7d} words {sum(len(l) for l in v):6d}')
json.dump(T, open(W + 'texts.json', 'w'))
print('hebrew model letters', len(model), ' psalms control letters', sum(map(len, heb_words)), ' sample', ' '.join(heb_words[:5]))
