"""T1240: words and 4+ letter tokens per poured A page, to check the README's "about 66 tokens". Run from the worktree root."""
import sys,os
sys.path.insert(0,'scripts')
import t812_far as f
d=os.path.expanduser('~/Source/voynich-log/dl')
for rd in f.READINGS:
    p=f.get_pages(d+'/ivtff',rd,'A','base'); W=f.latin_words(d); r=f.rng_for(rd,'A','base','latin')
    print(rd,'words/page',sum(len(l) for _,_,ls in p for l in ls)/len(p))
    for n,w in W.items():
        q=f.pour(p,w,r); c=f.cell_of(q,latin=True); S,N=f.stats(c,r); f.stats(c,r,matched=True)  # pour position only
        # the pour start differs from the gate's (it draws shuffle bases between pours); page totals barely depend on it
        print(n,'4+ tokens/page',sum(len(x) for x in c.line)/len(p),'far/page',N.sum()/len(p))
