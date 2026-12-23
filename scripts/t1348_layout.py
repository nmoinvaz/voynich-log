"""Line and page layout estimates on all eligible GC paragraph loci."""
from pathlib import Path
import sys
from collections import defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1348_data import *
from t1348_junction import qerr
import t434b_last_word_fill as fit
import t434k_narrow_lines as width
import t434g_split_words as split
import t434i_page_end as last
import t434l_widows as widows


def lines(text):
    for line in text.splitlines():
        m=LOC.match(line)
        if not m or m[4][0]!="P": continue
        t=m[5]
        plain=re.sub(r"<[^>]*>","",t.replace("<->","."))
        tokens=[s for s in re.split("[.,]",plain) if s]
        words=[s for s in tokens if re.fullmatch("[a-z]+",s)]
        if words:
            yield dict(page=m[1],ltype=m[4],words=words,clean=len(tokens)==len(words),
                       gap="<->" in t,pstart=m[3]=="@" or "<%>" in t,pend="<$>" in t)


def interval(r,key,units,stat,bar,seed,count=None,skip=0):
    rng=Random(seed)
    def draw():
        return [rng.choice(units) for _ in units]
    for _ in range(skip*1000): draw()
    bs=sorted(stat(draw()) for _ in range(1000))
    vals=[stat(units),bs[25],bs[974]]
    errs=[0,qerr(bs,25),qerr(bs,974)]
    if count is not None:
        vals.append(count)
        errs.append(0)
    r.put(key,bs[25]>bar if key=="11b" else bs[974]<bar,vals,errs,
          "empirical page bootstrap n=1000",f"pages={len(units)}")


def run(dl,out):
    d=load(dl)
    L=list(lines(d.text))
    pg=[x["page"] for x in L]
    ws=[x["words"] for x in L]
    r=Record(out)
    targets=fit.rows(ws,pg,fit.targets(L))
    mats=fit.A.page_mats(targets,cols=(1,2))
    interval(r,"11b",mats,lambda a:-fit.A.fit(a)[0],.077,4342)
    rows=width.rows(ws,pg,width.lines_set(L))
    grouped=defaultdict(list)
    for p,y,x in rows: grouped[p].append((x,y))
    scale=mean(x for _,y,x in rows)/mean(y for _,y,x in rows)
    sums=[]
    for group in grouped.values():
        if len(group)<2: continue
        a,b=map(mean,zip(*group))
        sums.append((sum((x-a)*(y-b) for x,y in group),sum((x-a)**2 for x,y in group)))
    interval(r,"11c",sums,lambda v:scale*sum(x for x,_ in v)/sum(y for _,y in v),.336,4351)
    lex=split.vocab([x["words"] for x in L if x["clean"]])[0]
    pairs=split.pair_list(ws,pg,split.A.eligible(L))
    scores=split.page_sums(pairs,lex,split.hit)
    interval(r,"11d",[scores[p] for p in sorted(scores)],
             lambda a:sum(x-y for n,x,y in a)/sum(n for n,x,y in a),.016,4347)
    groups=defaultdict(list)
    for p,para in widows.paras(L): groups[p].append(len(para[-1])==1)
    total=sum(map(len,groups.values()))
    interval(r,"11e",[groups[p] for p in sorted(groups)],
             lambda a:sum(map(sum,a))/sum(map(len,a)),.037,4352,total,7)
    fills=last.fills(L,last.paragraphs(L))
    interval(r,"11f",[a-mean(b) for p in sorted(fills) for a,b,_ in [fills[p]]],mean,.087,4349,skip=3)
    r.finish("layout")


def verify(mutate):
    row=next(lines("<f1r.1,@P0> a.?.e<->"))
    require(row["gap"] and row["pstart"] and row["clean"]==mutate,"eligibility")


if __name__=="__main__":
    cli(run,verify)
