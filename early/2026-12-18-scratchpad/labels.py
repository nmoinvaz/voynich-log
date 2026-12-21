import re, sys, random, collections
path = sys.argv[1]
page_I = None
labels = collections.defaultdict(list)  # (I, type) -> list of words
for line in open(path, encoding='latin-1'):
    line = line.rstrip('\n')
    m = re.match(r'^<(f\w+)>\s+<!(.*)>', line)
    if m:
        mm = re.search(r'\$I=(\w)', m.group(2)); page_I = mm.group(1) if mm else None
        continue
    m = re.match(r'^<f[\w.]+,[@+*=&~-](L\w)>\s+(.*)$', line)
    if not m: continue
    t, txt = m.group(1), m.group(2)
    txt = re.sub(r'<[^>]*>', '', txt)
    txt = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', txt)
    txt = re.sub(r'[{}]', '', txt)
    txt = txt.replace(',', '')  # uncertain spaces ignored, as in Zandbergen
    w = txt.replace('.', '')    # multiword label -> single label
    labels[(page_I, t)].append(w)
for k in sorted(labels, key=str): print(k, len(labels[k]))
z = labels[('Z','Lz')]
p = [w for (I,t),ws in labels.items() if I=='P' for w in ws]
def stats(a):
    c = collections.Counter(a); return len(a), len(c), sum(1 for v in c.values() if v==1)
print('zodiac tokens/types/hapax', stats(z))
print('pharma tokens/types/hapax', stats(p))
print('combined', stats(z+p))
shared = set(z)&set(p); print('shared types', len(shared), sorted(shared))
# baseline: split zodiac randomly into two halves sized like (zodiac, pharma)?? use halves
random.seed(1)
res=[]
for _ in range(2000):
    zz=z[:]; random.shuffle(zz); a=zz[:150]; b=zz[150:]
    res.append(len(set(a)&set(b)))
res.sort(); print('zodiac random halves shared types: median', res[1000], 'range', res[50], res[1950])
res=[]
for _ in range(2000):
    pp=p[:]; random.shuffle(pp); a=pp[:len(pp)//2]; b=pp[len(pp)//2:]
    res.append(len(set(a)&set(b)))
res.sort(); print('pharma random halves shared types: median', res[1000], 'range', res[50], res[1950])
# pooled split matched sizes
allw=z+p; res=[]
for _ in range(2000):
    aa=allw[:]; random.shuffle(aa); a=aa[:len(z)]; b=aa[len(z):]
    res.append(len(set(a)&set(b)))
res.sort(); print('pooled shuffled split shared types: median', res[1000], '5-95%', res[100], res[1900])
