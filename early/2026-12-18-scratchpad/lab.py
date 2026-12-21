import re, sys, random, collections
path = sys.argv[1]
loci = []
for line in open(path, encoding='latin-1'):
    m = re.match(r'^<(f\d+[rv]\d*)\.(\d+),(.)(\w)(\w)>\s*(.*)$', line.rstrip('\n'))
    if not m: continue
    fol, n, sym, typ, sub, txt = m.groups()
    fnum = int(re.match(r'f(\d+)', fol).group(1))
    loci.append((fol, fnum, typ, sub, txt))
def clean(t):
    t = re.sub(r'<![^>]*>', '', t)
    t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)  # take first reading
    t = re.sub(r'\{[^}]*\}', '', t)
    return [w for w in re.split(r'[.,\s]+', t) if w and '?' not in w]
def words(sel):
    out = []
    for l in loci:
        if sel(l): out += clean(l[4])
    return out
zod = words(lambda l: l[2]=='L' and l[3]=='z')
ph_lf = words(lambda l: l[2]=='L' and l[3]=='f')
ph_lc = words(lambda l: l[2]=='L' and l[3]=='c' and 87 <= l[1] <= 102)
ph = ph_lf + ph_lc
print('zodiac tokens', len(zod), 'types', len(set(zod)))
print('pharma Lf tokens', len(ph_lf), 'Lc(f87-102) tokens', len(ph_lc), 'types', len(set(ph)))
shared = set(zod) & set(ph)
print('shared types', len(shared), sorted(shared))
print('combined tokens', len(zod)+len(ph), 'types', len(set(zod)|set(ph)))
# hapax within each set
cz = collections.Counter(zod); cp = collections.Counter(ph)
print('zodiac hapax', sum(1 for v in cz.values() if v==1), 'pharma hapax', sum(1 for v in cp.values() if v==1))
# baseline 1: split zodiac labels randomly into two halves of sizes ~ (233, 66)? use equal halves
random.seed(1)
def overlap(a,b): return len(set(a)&set(b))
# baseline: two disjoint random halves of the zodiac set
r=[]
for _ in range(2000):
    z = zod[:]; random.shuffle(z); r.append(overlap(z[:150], z[150:]))
print('zodiac half-vs-half overlap (150 vs 149) mean', sum(r)/len(r))
r=[]
for _ in range(2000):
    p = ph[:]; random.shuffle(p); h=len(p)//2; r.append(overlap(p[:h], p[h:]))
print('pharma half-vs-half overlap mean', sum(r)/len(r))
# baseline: pooled labels, random split into 299 vs 233
pool = zod+ph; r=[]
for _ in range(2000):
    random.shuffle(pool); r.append(overlap(pool[:len(zod)], pool[len(zod):]))
r.sort()
print('pooled random split overlap mean', sum(r)/len(r), '2.5%', r[50], '97.5%', r[1950])
# other label sets as comparators
other = {k: words(lambda l, k=k: l[2]=='L' and l[3]==k) for k in 'stn0'}
for k,v in other.items():
    print('label sub', k, 'tokens', len(v), 'types', len(set(v)), 'overlap w zod', overlap(v,zod), 'w pharma', overlap(v,ph))
# running text by language: tokens from paragraphs
