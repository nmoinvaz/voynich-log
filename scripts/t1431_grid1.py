import sys,itertools,random,collections,math
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import t1431_recount as R
path=sys.argv[1] if len(sys.argv)>1 else 'dl/ivtff/ZL3b-n.txt'
def info(paras,which,places,excess,rng,unit):
    xs=[]
    for para in paras:
        for ln in para:
            n=len(ln)
            for i,w in enumerate(ln):
                if unit=='chars': w=list("".join(w))
                if places=='fml': pl=0 if i==0 else (2 if i==n-1 else 1)
                elif places=='fl': pl=0 if i==0 else (2 if i==n-1 else 1)
                g=w[0] if which=='first' else w[-1]
                xs.append((pl,g))
    H=R.H(collections.Counter(g for _,g in xs))
    m=R.mi(xs)
    if excess:
        ex=[]
        for _ in range(20):
            ys=[g for _,g in xs]; rng.shuffle(ys); ex.append(R.mi([(a,y) for (a,_),y in zip(xs,ys)]))
        m-=sum(ex)/len(ex)
    return 100*m/H
rng=random.Random(1)
for brace,gap,comma in itertools.product(['delete'],['join','split'],['split','join']):
    pages=R.load(path,brace=brace,gap=gap,comma=comma)
    for lang in 'AB':
        paras=[para for p in pages if p['lang']==lang for para in p['paras']]
        for minw in (1,3):
            f=[p for p in R.filt(paras,minw) if p]
            nl=sum(len(p) for p in f); nw=sum(len(l) for p in f for l in p)
            out=[]
            for unit in ('lig','chars'):
                for ex in (0,1):
                    out.append("%.2f/%.2f"%(info(f,'last','fml',ex,rng,unit),info(f,'first','fml',ex,rng,unit)))
            print(gap,comma,lang,minw,nl,round(nw/nl,2),' '.join(out))
