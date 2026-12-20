import re, json, random, collections
W = '/private/tmp/claude-501/-Users-nathan-Source-voynich-research/2ace9ce2-a3cc-4371-a6d4-0c9e9dc07c2f/scratchpad/work/'
R = '/Users/nathan/Source/voynich-research/'
SIGN = re.compile(r'cth|ckh|cph|cfh|ch|sh|[a-z]')
lang_of, lines = {}, collections.defaultdict(list)
for line in open(R + 'voynich_20261028/data/ZL3b-n.txt', encoding='latin-1'):
    h = re.match(r'<(f\w+)>\s+<!(.*)>', line)
    if h:
        l = re.search(r'\$L=(\w)', h.group(2)); lang_of[h.group(1)] = l.group(1) if l else '?'; continue
    m = re.match(r'<(f\w+)\.', line)
    if not m: continue
    b = re.sub(r'\{[^}]*\}|<[^>]*>', '', line.split('>', 1)[1]); b = re.sub(r'\[([^:\]]*)[^\]]*\]', r'\1', b)
    if re.search(r'[?*@]', b): continue
    ws = [SIGN.findall(w) for w in re.split(r'[^a-z]+', b) if w]
    if ws: lines[m.group(1)].append(ws)
T = json.load(open(W + 'texts.json'))
def blocks(n, size=20): return ['h1' if (i // size) % 2 == 0 else 'h2' for i in range(n)]
for cur in ('A', 'B'):
    pages = [p for p in lines if lang_of.get(p) == cur]
    L, S = [], []
    for i, p in enumerate(pages):
        for l in lines[p]: L.append(l); S.append('h1' if i % 2 == 0 else 'h2')
    T['v' + cur] = dict(lines=L, split=S)
    chains = collections.defaultdict(collections.Counter)
    for ws in L:
        s = '^^^' + '.'.join(''.join(w) for w in ws) + '$'
        for i in range(3, len(s)): chains[s[i-3:i]][s[i]] += 1
    rng = random.Random(31 if cur == 'A' else 37); sur = []
    while len(sur) < len(L):
        ctx, s = '^^^', ''
        while True:
            c = chains[ctx]; ch = rng.choices(list(c), weights=list(c.values()))[0]
            if ch == '$' or len(s) > 200: break
            s += ch; ctx = ctx[1:] + ch
        ws = [SIGN.findall(w) for w in s.split('.') if w]
        if ws: sur.append(ws)
    T['s' + cur] = dict(lines=sur, split=blocks(len(sur)))
nA = sum(len(w) for l in T['vA']['lines'] for w in l)
LAT23 = "abcdefghiklmnopqrstuxyz"; GRC = "αβγδεζηθικλμνξοπρστυφχψω"; HEB = "אבגדהוזחטיכלמנסעπצקרשת".replace('π', 'פ')
B5 = ['o', 'y', 'd', 'a', 'l']; rng = random.Random(41)
def enc5(letters, slots):
    out, n = [], 0
    for ch in letters:
        q, r = divmod(slots.index(ch), 5)
        w = (['s'] if rng.random() < 0.02 else []) + ['e'] * q + [B5[r]]; out.append(w); n += len(w)
        if n >= nA: break
    words = [sum(out[i:i+4], []) for i in range(0, len(out), 4)]  # 4 letters per written word
    ls = [words[i:i+8] for i in range(0, len(words), 8)]
    return dict(lines=ls, split=blocks(len(ls)))
T['c5_lat'] = enc5(open(W + 'plain_lat.txt').read(), LAT23)
T['c5_grc'] = enc5(open(W + 'plain_grc.txt', encoding='utf-8').read(), GRC)
T['c5_heb'] = enc5(open(W + 'plain_heb.txt', encoding='utf-8').read(), HEB)
json.dump(T, open(W + 'texts.json', 'w'))
for k in ('vA', 'vB', 'sA', 'sB', 'c5_lat', 'c5_grc', 'c5_heb'):
    t = T[k]; print(f'{k:7s} lines {len(t["lines"]):5d}  signs {sum(len(w) for l in t["lines"] for w in l):7d}  h1 lines {t["split"].count("h1")}  h2 lines {t["split"].count("h2")}')
