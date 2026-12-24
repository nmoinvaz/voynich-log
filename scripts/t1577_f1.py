"""T1577: f=1 types per 10k in layout B under tokenization and pick variants (deterministic). Arg: DL"""
import sys,re,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
DL=sys.argv[1]
import t1577_texts as T, t1577_mix as M
ids,bw=T.bible_words(DL+'/bible/Latin.xml')
lat=[w for v in bw for w in v]
lf=set(sorted(M.LATIN_FUNCTION,key=lambda w:-sum(1 for x in lat if x==w))[:190])
def tok(kind):
    def f(t):
        if kind=='ws': return t.split()
        if kind=='lower_ws': return t.lower().split()
        if kind=='strip_case': return [w.strip('.,;:!?()"\'«»“”‘’') for w in t.split() if w.strip('.,;:!?()"\'«»“”‘’')]
        if kind=='lower_strip': return [w.lower().strip('.,;:!?()"\'«»“”‘’') for w in t.split() if w.strip('.,;:!?()"\'«»“”‘’')]
        if kind=='letters_case': return re.findall(r"[^\W\d_]+",t)
        if kind=='letters_lower': return re.findall(r"[^\W\d_]+",t.lower())
        if kind=='apos_split_case': return re.findall(r"[^\W\d_]+",t.replace("'"," "))
    return f
for lang,tg in (('German',1926),('Italian',2129)):
    raw=T.bible(DL+'/bible/%s.xml'%lang)
    for kind in ['ws','lower_ws','strip_case','lower_strip','letters_case','letters_lower']:
        vb={i:tok(kind)(t) for i,t in raw}
        for pick in ['prop','prop2']:
            out=[]
            for vid,lw in zip(ids,bw):
                vc=vb.get(vid,[]); cidx=[k for k,w in enumerate(lw) if w not in lf]
                n,m=len(cidx),len(vc); pos={k:j for j,k in enumerate(cidx)}
                for k,w in enumerate(lw):
                    if k in pos and m:
                        j=pos[k]
                        out.append(vc[j*m//n] if pick=='prop' else vc[min(m-1,int((j+.5)*m/n))])
                    else: out.append(w)
            print(lang,kind,pick,len(set(out[30000:40000])),tg)
