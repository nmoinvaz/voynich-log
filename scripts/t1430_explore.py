import sys, re, collections
sys.argv=[sys.argv[0]]
src=open('scripts/t1430_recount.py').read().replace("\nmain()\n","\n")
exec(src)
pages=[]
cur=None
loc=collections.defaultdict(lambda: collections.Counter())
for raw in open('dl/ivtff/ZL3b-n.txt',encoding='latin-1'):
    raw=raw.rstrip('\n')
    if raw.startswith('#') or not raw.strip(): continue
    m=re.match(r"<(f\w+)>\s+<!(.*)>",raw)
    if m:
        lm=re.search(r"\$L=(\S)",m.group(2)); im=re.search(r"\$I=(\S)",m.group(2))
        cur=(lm.group(1) if lm else None, im.group(1) if im else None); continue
    m=re.match(r"<f[^.>]+\.[^>]*,([^>]*)>\s*(.*)",raw)
    if m and cur:
        ws=[w for w in clean(m.group(2),0,0,1) if glyph_len(w,0)>0]
        loc[cur[0]][(m.group(1)[0:1]+m.group(1)[1:2], cur[1])]+=len(ws)
for L in 'AB':
    print(L, sum(loc[L].values()))
    for k,v in sorted(loc[L].items()): print('  ',k,v)
