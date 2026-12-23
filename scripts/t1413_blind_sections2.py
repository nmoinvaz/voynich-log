import sys, re, itertools
sys.path.insert(0, 'scripts')
import t1413_recount as r
pgs = [p for p in r.pages(sys.argv[1]) if re.match(r'f\d+', p['page'])]
def fol(p): return int(re.match(r'f(\d+)', p['page']).group(1))

def rd(t, brace, gap, tilde, alt, filt):
    t = re.sub(r"<![^>]*>", "", t)
    t = t.replace("<%>", "").replace("<$>", "")
    t = t.replace("<->", "." if gap == "sep" else "")
    t = t.replace("<~>", "." if tilde == "sep" else "")
    t = re.sub(r"<[^>]*>", "", t)
    if alt == "first":
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    elif alt == "second":
        t = re.sub(r"\[[^:\]]*:([^\]]*)\]", r"\1", t)
    if brace == "keep": t = re.sub(r"\{([^}]*)\}", r"\1", t)
    elif brace == "delete": t = re.sub(r"\{[^}]*\}", "", t)
    ws = [w for w in re.split(r"[.,\s]+", t) if w]
    if filt == "az": ws = [w for w in ws if re.fullmatch(r"[a-z]+", w)]
    elif filt == "noat": ws = [w for w in ws if "@" not in w and "?" not in w]
    return ws

targets = {('herb','A'): 4094, ('herb','B'): 2808, ('bath','B'): 6796, ('pharma','A'): 3161, ('stars','B'): 10836}
def sect(p):
    f = fol(p); L = p['tags'].get('$L')
    if f <= 25 and L == 'A': return ('herb','A')
    if 26 <= f <= 57 and L == 'B': return ('herb','B')
    if 75 <= f <= 84 and L == 'B': return ('bath','B')
    if 87 <= f <= 102 and L == 'A': return ('pharma','A')
    if 103 <= f <= 116 and L == 'B': return ('stars','B')
for combo in itertools.product(("keep","delete"),("sep","join"),("sep","join"),("first","second"),("az","noat")):
    acc = {}
    for p in pgs:
        k = sect(p)
        if k is None: continue
        acc[k] = acc.get(k,0) + sum(len(rd(t,*combo)) for ty,t in p['lines'] if ty[0]=='P')
    d = {k: acc.get(k,0)-v for k,v in targets.items()}
    print(combo, sum(1 for v in d.values() if v==0), d)
