# Build every text as lines of words of signs, with a train/test label per line.
import re, sys, json, random, unicodedata, collections
R = '/Users/nathan/Source/voynich-research/'
D = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/dl/'
OUT = sys.argv[1]
LAT = "abcdefghilmnopqrstuxyz"; LAT23 = "abcdefghiklmnopqrstuxyz"  # k kept as an alphabet slot, never used
GRC = "αβγδεζηθικλμνξοπρστυφχψω"
NUM27 = "αβγδεϛζηθικλμνξοπϙρστυφχψωϡ"  # Greek numerals 1-9, 10-90, 100-900
def strip_marks(t):
    t = unicodedata.normalize('NFD', t.lower()); return ''.join(c for c in t if unicodedata.category(c) != 'Mn')
def norm_lat(t):
    t = strip_marks(t).replace('æ','ae').replace('œ','oe').replace('w','uu').replace('j','i').replace('k','c').replace('v','u')
    return ''.join(c for c in t if c in LAT)
def norm_grc(t):
    t = strip_marks(t).replace('ς','σ').replace('ϲ','σ').replace('ϐ','β')
    return ''.join(c for c in t if c in GRC)
def tei_text(path):
    x = open(path, encoding='utf-8').read(); x = x[x.find('<body'):x.rfind('</body>')]
    x = re.sub(r'<note\b.*?</note>|<bibl\b.*?</bibl>|<head\b.*?</head>', ' ', x, flags=re.S)
    return re.sub(r'<[^>]+>', ' ', x)

def words_of(text, norm):
    return [w for w in (norm(t) for t in re.split(r'\s+', text)) if w]

# language-model training texts and control plaintexts
lat_model = open(R+'voynich_phase2/data/latin_train.txt').read() + ' ' + open(R+'voynich_phase28/data/source_texts/latin.txt').read()
macer = ' '.join(l.rstrip('\n').split('\t')[-1] for l in list(open(R+'research/2026-11-18-opcheor-paralleles/latin/vers.tsv'))[1:])
grc_model = tei_text(D+'herodotus/herodotus.xml'); dios = tei_text(D+'dioscorides/dioscorides.xml')
open(OUT+'/lm_lat.txt','w').write(norm_lat(lat_model)); open(OUT+'/lm_grc.txt','w').write(norm_grc(grc_model))
lat_words = words_of(macer, norm_lat); grc_words = words_of(dios, norm_grc)
gw = []; n = 0
for w in grc_words:
    gw.append(w); n += len(w)
    if n >= 120000: break
open(OUT+'/plain_lat.txt','w').write(''.join(lat_words)); open(OUT+'/plain_grc.txt','w').write(''.join(gw))

rng = random.Random(7)
def encode(words, slot_of, m, bases, mark='e', null='s', p_null=0.06):
    out = []
    for w in words:
        signs = []
        for ch in w:
            q, r = divmod(slot_of(ch), m)
            if rng.random() < p_null: signs.append(null)
            signs += [mark] * q + [bases[r]]
        out.append(signs)
    return [out[i:i+8] for i in range(0, len(out), 8)]
lat_ctrl = encode(lat_words, LAT23.index, 6, ['o','y','d','a','l','r'])
grc_ctrl = encode(gw, NUM27.index, 9, ['o','y','d','a','l','r','k','t','ch'])

# Voynich, ZL, lines with unreadable or rare signs dropped; benches read as single signs
SIGN = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
vlines, vpages = [], []
for line in open(R+'voynich_20261028/data/ZL3b-n.txt', encoding='latin-1'):
    m = re.match(r'<(f\w+)\.', line)
    if not m: continue
    b = re.sub(r'\{[^}]*\}|<[^>]*>', '', line.split('>', 1)[1]); b = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', b)
    if re.search(r'[?*@]', b): continue
    ws = [SIGN.findall(w) for w in re.split(r'[^a-z]+', b) if w]
    if ws: vlines.append(ws); vpages.append(m.group(1))
pages = list(dict.fromkeys(vpages)); test_pages = set(pages[4::5])
vsplit = ['test' if p in test_pages else 'train' for p in vpages]

# meaningless surrogate: order-3 Markov chain over Voynich characters, same number of lines
chains = collections.defaultdict(collections.Counter)
for ws in vlines:
    s = '^^^' + '.'.join(''.join(w) for w in ws) + '$'
    for i in range(3, len(s)): chains[s[i-3:i]][s[i]] += 1
srng = random.Random(11); sur = []
for _ in vlines:
    ctx = '^^^'; s = ''
    while True:
        c = chains[ctx]; ch = srng.choices(list(c), weights=list(c.values()))[0]
        if ch == '$' or len(s) > 200: break
        s += ch; ctx = ctx[1:] + ch
    ws = [SIGN.findall(w) for w in s.split('.') if w]
    if ws: sur.append(ws)
def by_order(lines): k = int(len(lines) * 0.8); return ['train'] * k + ['test'] * (len(lines) - k)
B7 = ['o','y','d','a','l','r','k']
lat7 = encode(lat_words, LAT23.index, 7, B7)
grc6 = encode(gw, GRC.index, 6, B7[:6]); grc7 = encode(gw, GRC.index, 7, B7)
texts = {'voynich': (vlines, vsplit), 'surrogate': (sur, by_order(sur)),
         'latin_m6': (lat_ctrl, by_order(lat_ctrl)), 'latin_m7': (lat7, by_order(lat7)),
         'greek_m6': (grc6, by_order(grc6)), 'greek_m7': (grc7, by_order(grc7)),
         'greek_num': (grc_ctrl, by_order(grc_ctrl))}
json.dump({k: {'lines': v[0], 'split': v[1]} for k, v in texts.items()}, open(OUT+'/texts.json', 'w'))
for k, (l, s) in texts.items():
    print(f'{k:14s} lines {len(l):5d}  signs {sum(len(w) for x in l for w in x):7d}  train lines {s.count("train")}')
print('lm_lat letters', len(norm_lat(lat_model)), ' lm_grc letters', len(norm_grc(grc_model)), ' plain_lat', len(''.join(lat_words)), ' plain_grc', sum(map(len, gw)))
print('greek control sample:', ' '.join(gw[:6]), '->', ' '.join(''.join(w) for w in grc_ctrl[0][:3]))
