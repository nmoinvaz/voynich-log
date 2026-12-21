import re, sys, random
from collections import Counter
path = sys.argv[1]
comma_space = len(sys.argv) > 2 and sys.argv[2] == 'comma'
lang = None
lines = {'A': [], 'B': [], 'all': []}
for raw in open(path, encoding='latin-1'):
    if raw.startswith('#'): continue
    m = re.match(r'<(f[^>.]+)>\s*<!(.*)>', raw)
    if m:
        lm = re.search(r'\$L=(\w)', m.group(2)); lang = lm.group(1) if lm else None; continue
    m = re.match(r'<[^>]+>\s*(.*)', raw)
    if not m: continue
    t = m.group(1)
    t = re.sub(r'<![^>]*>', '', t); t = re.sub(r'<->', '.', t); t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'@\d+;', '?', t); t = re.sub(r"[{}']", '', t)
    seps = r'[.,]' if comma_space else r'\.'
    if not comma_space: t = t.replace(',', '')
    ws = [w for w in re.split(seps, t) if w and '?' not in w and re.fullmatch(r'[a-z]+', w)]
    if not ws: continue
    lines['all'].append(ws)
    if lang in ('A','B'): lines[lang].append(ws)
def toks(w):
    return re.findall(r"cth|ckh|cph|cfh|ch|sh|aiin|ain|iin|ir|ee|.", w)
def es(ls, classes=None, shuffle=False):
    if classes is None:
        ini = Counter(toks(w)[0] for l in ls for w in l); fin = Counter(toks(w)[-1] for l in ls for w in l)
        S = {g for g in set(ini)|set(fin) if ini[g] >= 2*fin[g] and ini[g] > 0}
        E = {g for g in set(ini)|set(fin) if fin[g] >= 2*ini[g] and fin[g] > 0}
    else: S, E = classes
    if shuffle:
        allw = [w for l in ls for w in l]; random.shuffle(allw); it = iter(allw)
        ls = [[next(it) for _ in l] for l in ls]
    n = h = 0
    for l in ls:
        for a, b in zip(l, l[1:]):
            n += 1; h += (toks(a)[-1] in E and toks(b)[0] in S)
    return h/n*100, n, (S, E)
random.seed(1)
for k in ('all','A','B'):
    r, n, cl = es(lines[k])
    rs = sum(es(lines[k], cl, True)[0] for _ in range(5))/5
    print(f"{k}: words={sum(map(len,lines[k]))} pairs={n} E->S={r:.1f}% shuffled={rs:.1f}% S={sorted(cl[0])} E={sorted(cl[1])}")
_,_,clall = es(lines['all'])
for k in ('A','B'):
    print(k, 'with pooled classes', round(es(lines[k], clall)[0],1))
