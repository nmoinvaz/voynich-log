import re, sys, random, collections
path = sys.argv[1]
loci = []
for line in open(path, encoding='latin-1'):
    m = re.match(r'^<(f\d+[rv]\d*)\.(\d+),(.)(\w)(\w)>\s*(.*)$', line.rstrip('\n'))
    if not m: continue
    fol, n, sym, typ, sub, txt = m.groups()
    fnum = int(re.match(r'f(\d+)', fol).group(1))
    t = re.sub(r'<![^>]*>', '', txt); t = re.sub(r'<[^>]*>', '', t)
    t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t); t = re.sub(r'\{[^}]*\}', '', t)
    lab = re.sub(r'[.,\s]+', '', t)  # whole label as one unit
    loci.append((fol, fnum, typ, sub, lab))
def labs(sub, lo=0, hi=999):
    return [l[4] for l in loci if l[2]=='L' and l[3]==sub and lo<=l[1]<=hi and l[4]]
zod = labs('z'); ph = labs('f') + labs('c', 87, 102)
print('zod', len(zod), len(set(zod)), 'ph', len(ph), len(set(ph)))
sh = set(zod)&set(ph); print('shared', len(sh), sorted(sh))
u = zod+ph; c = collections.Counter(u)
print('combined tokens', len(u), 'types', len(set(u)), 'hapax', sum(v==1 for v in c.values()))
cz=collections.Counter(zod); cp=collections.Counter(ph)
print('zod hapax', sum(v==1 for v in cz.values()), 'ph hapax', sum(v==1 for v in cp.values()))
random.seed(2)
ov=lambda a,b: len(set(a)&set(b))
pool=u[:]; r=[]
for _ in range(5000):
    random.shuffle(pool); r.append(ov(pool[:len(zod)], pool[len(zod):]))
r.sort(); print('pooled null mean', sum(r)/len(r), '95% interval', r[125], r[4875])
for name,s in [('zod',zod),('ph',ph)]:
    r=[]
    for _ in range(5000):
        x=s[:]; random.shuffle(x); h=len(x)//2; r.append(ov(x[:h],x[h:]))
    print(name,'within-set half split overlap mean', sum(r)/len(r))
for sub,lo,hi in [('s',0,999),('n',0,999),('t',0,999),('a',0,999),('0',0,999),('p',0,999)]:
    s=labs(sub,lo,hi)
    if not s: continue
    T=len(set(s))
    print('L'+sub, 'tok',len(s),'types',T,'share w zod',ov(s,zod), '(%.1f%%)'%(100*ov(s,zod)/T), 'share w pharma',ov(s,ph),'(%.1f%%)'%(100*ov(s,ph)/T))
