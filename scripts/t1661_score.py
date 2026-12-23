"""Score the frozen aligned sample and tabulate where the readings differ."""
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1661_counts import FAMILIES, READINGS, align, index, load, parent, read, save, twins
from t1661_null import N, coefficients, tail


def fifth(j,n):
    return min(4,5*j//(n-1))+1


def call(agreed,all_d,p):
    if p>.05 or (all_d>0 and agreed<.25*all_d):
        return "refuted"
    if p<.01 and all_d>0 and agreed>=.75*all_d:
        return "supported"
    return "mixed"


def means(lines,only_agreed):
    sums = defaultdict(lambda:[0,0.])
    for _,_,slots in lines:
        for j,(it,zl,gc) in enumerate(slots,1):
            if not only_agreed or it==zl==gc:
                sums[it][0] += 1
                sums[it][1] += j/(len(slots)+1)
    return sums


def measure(pairs,sums):
    ns = Counter({w:r[0] for w,r in sums.items()})
    coefs,count = coefficients(pairs,ns)
    val = sum(coefs.get(w,0.)*(s-r*.5) for w,(r,s) in sums.items())
    d,k,_,_ = parent.statistic([(a,b) for g,a,b,*_ in pairs],sums)
    assert d is None or math.isclose(d,val,abs_tol=1e-12)
    return k,count,d


def scores(lines,pairs,ordered,out):
    summary = [("sample","family","twins_all","tokens_all","D_all","twins_agreed",
                "tokens_agreed","D_agreed","share","p","call")]
    details = [("family","first","partner","all_first","all_partner","all_D",
                "agreed_first","agreed_partner","agreed_D")]
    for name,part in (("aligned",lines),("no_drops",[r for r in lines if r[1]])):
        full = means(part,False)
        same = means(part,True)
        for g in ("pooled",*FAMILIES):
            selected = [p for p in pairs if g=="pooled" or p[0]==g]
            a = measure(selected,full)
            b = measure(selected,same)
            share = b[2]/a[2] if a[2] is not None and a[2]>0 and b[2] is not None else ""
            p = result = ""
            if name=="aligned" and g=="pooled":
                assert b[1]==int(read(out/"forecast.csv")[0]["memberships"])
                p = tail(ordered,b[2])
                result = call(b[2],a[2],p)
            summary.append((name,g,*a,*b,share,p,result))
        if name=="aligned":
            for pair in pairs:
                g,u,v = pair[:3]
                cells = []
                for totals in (full,same):
                    cells.extend((totals.get(u,(0,))[0],totals.get(v,(0,))[0],measure([pair],totals)[2]))
                details.append((g,u,v,*cells))
    save(out/"score.csv",summary)
    save(out/"per_twin.csv",details)
    print(*summary[1:],sep="\n")


def diagnostics(lines,pairs,out):
    lookup = index(pairs)
    counts,split,forms,alternatives = Counter(),Counter(),Counter(),Counter()
    for _,_,slots in lines:
        for j,words in enumerate(slots,1):
            matches = lookup.get(words[0],())
            if not matches:
                continue
            f = fifth(j,len(slots)+2)
            votes = Counter(words)
            agree = len(votes)==1
            if agree:
                odd = "equal"
            elif len(votes)==3:
                odd = "three_way"
            else:
                odd = next(reader for reader,w in zip(READINGS,words) if votes[w]==1)
            for family in ["pooled",*sorted({pairs[t][0] for t,_ in matches})]:
                counts[family,f,agree] += 1
                split[family,f,odd] += 1
            if agree:
                continue
            for t,side in matches:
                family,a,b = pairs[t][:3]
                for reader,w in zip(READINGS,words):
                    form = "first" if w==a else "partner" if w==b else "other"
                    role = "split" if odd=="three_way" else "lone" if reader==odd else "majority"
                    forms[family,f,reader,role,form] += 1
                    if role!="majority":
                        alternatives[family,f,reader,role,a,b,words[0],w,form] += 1

    table = [("family","fifth","slots","agree","differ","disagreement_rate",*READINGS,"three_way")]
    for family in ("pooled",*FAMILIES):
        for f in range(1,6):
            yes,no = counts[family,f,True],counts[family,f,False]
            dissent = [split[family,f,k] for k in (*READINGS,"three_way")]
            assert sum(dissent)==no
            table.append((family,f,yes+no,yes,no,no/(yes+no) if yes+no else "",*dissent))
    save(out/"fifths.csv",table)
    assert sum(r[2] for r in table[1:6])==sum(int(read(out/"alignment.csv")[0][c])
                                             for c in ("distinct_agreed","distinct_disagreed"))
    form_table = [("family","fifth","reader","role","first","partner","other")]
    for family in FAMILIES:
        for f in range(1,6):
            for reader in READINGS:
                for role in ("lone","majority","split"):
                    form_table.append((family,f,reader,role,*(forms[family,f,reader,role,k]
                                                              for k in ("first","partner","other"))))
    save(out/"forms.csv",form_table)
    save(out/"alternatives.csv",[("family","fifth","reader","role","first","partner","IT","given","form","n"),
                                 *((*key,n) for key,n in sorted(alternatives.items()))])


def run(data,out):
    assert read(out/"gate.csv")[0]["pass"]=="1" and read(out/"forecast.csv")[0]["pass"]=="1"
    books = load(data)
    pairs = twins(books[0])
    lines = list(align(books))
    ordered = sorted(float(r["null"]) for r in read(out/"null.csv"))
    assert len(ordered)==N
    scores(lines,pairs,ordered,out)
    diagnostics(lines,pairs,out)


def verify(mutate):
    assert [fifth(j,11) for j in range(1,10)]==[1,2,2,3,3,4,4,5,5]
    assert call(.03,.04,.009)=="supported" and call(.01,.04,.05)=="mixed"
    assert call(.009,.04,.001)=="refuted" and call(.01,.02,.01)=="mixed"
    line = [(None,True,[("b","b","b"),("a","a","a"),("a","b","a")])]
    pair = [("test","a","b")]
    assert measure(pair,means(line,False))==(1,3,.375)
    assert measure(pair,means(line,True))==(1,2,.5 if mutate else .25)


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
