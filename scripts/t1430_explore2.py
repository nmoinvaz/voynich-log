import sys, re, itertools
sys.argv=[sys.argv[0]]
exec(open('scripts/t1430_recount.py').read().replace("\nmain()\n","\n"))
data={'A':[], 'B':[]}
cur=None
for raw in open('dl/ivtff/ZL3b-n.txt',encoding='latin-1'):
    raw=raw.rstrip('\n')
    if raw.startswith('#') or not raw.strip(): continue
    m=re.match(r"<(f\w+)>\s+<!(.*)>",raw)
    if m:
        lm=re.search(r"\$L=(\S)",m.group(2)); cur=lm.group(1) if lm else None; continue
    m=re.match(r"<f[^.>]+\.[^>]*,([^>]*)>\s*(.*)",raw)
    if m and cur in data: data[cur].append((m.group(1),m.group(2)))
res=[]
for alt,bk,cs in itertools.product((0,1),(0,1),(1,0)):
  for locs in ("P","PL","PC","PLC"):
    for dq,da,dbr in itertools.product((0,1),(0,1),(0,1)):
      cnt={}
      for L in 'AB':
        n=0
        for loc,t in data[L]:
            if loc[1] not in locs: continue
            for w in clean(t,alt,bk,cs):
                if dq and '?' in w: continue
                if da and '@' in w: continue
                if dbr and ('{' in w or '[' in w): continue
                if glyph_len(w,0)>0: n+=1
        cnt[L]=n
      res.append((abs(cnt['A']-11232)+abs(cnt['B']-23039),cnt['A'],cnt['B'],alt,bk,cs,locs,dq,da,dbr))
res.sort()
for r in res[:12]: print(r)
