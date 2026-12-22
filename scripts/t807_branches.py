"""Inventory alternate readings and validate the shared readers before exposure."""
from collections import Counter,defaultdict
import csv
from pathlib import Path
import re
import sys

args = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import t783_comments as manifest
import t442_ivtff as iv
import t763_units as U
import t130_133 as t130
import vx

OUT = HERE.parent/"results/t807"
LOC = re.compile(r"^<(f\w+)\.(\d+),([^>]+)>\s*(.*)")
GROUP = re.compile(r"\[([^][]*)\]")
NARROW = re.compile(r"\[[a-z]*:")
SENTINEL = "\ue000"


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def save(name,cols,rows):
    with (OUT/(name+".csv")).open("w",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(cols.split())
        w.writerows(rows)


def choose(text,num=None,branch=1,tag=False):
    index = 0
    def replace(m):
        nonlocal index
        index += 1
        choices = m[1].split(":")
        if index==num:
            return (SENTINEL if tag else "") + choices[branch-1]
        return choices[0]
    return GROUP.sub(replace,text)


def cleaned(text,braces=True):
    text = re.sub(r"<[^>]*>","",text.replace("<->",".GAP."))
    return re.sub(r"\{([^}]*)\}",r"\1" if braces else "",text).replace(",",".")


def slots(text):
    result,marker,gaps = {},None,set()
    for j,w in enumerate(cleaned(text).split(".")):
        if SENTINEL in w:
            marker = j
            w = w.replace(SENTINEL,"")
        if w=="GAP":
            gaps.add(len(result))
        elif w.strip():
            result[j] = w.strip()
    return result,marker,gaps


def shape(branch):
    if not branch:
        return "empty"
    flags = [label for c,label in (("?","unreadable"),("@","code"),("{","brace"),("'","apostrophe")) if c in branch]
    return "+".join(flags) or ("plain" if branch.isalpha() else "other")


def records(lines):
    for i,s in enumerate(lines):
        m = LOC.match(s)
        if m:
            yield i,m,(m[1],int(m[2])),m[3].lstrip("@+*=~&/!-")[:1]


def inventory(files):
    catalog,branches,positions,gate = [],[],[],[]
    for code,(path,day,acq,url,sha) in files.items():
        raw = path.read_text().splitlines()
        loci,groups,tags,base,other = Counter(),Counter(),Counter(),Counter(),Counter()
        nshort = total = 0
        for i,m,key,typ in records(raw):
            text = m[4]
            total += 1
            gs = list(GROUP.finditer(text))
            check(text.count("[")==text.count("]")==len(gs), "brackets "+str(key))
            if gs:
                loci[typ] += 1
                nshort += bool(NARROW.search(text))
            first,_,gaps = slots(choose(text))
            touched = set()
            for num,g in enumerate(gs,1):
                choices = g[1].split(":")
                groups[len(choices)] += 1
                if len(choices)<2:
                    continue
                _,j,_ = slots(choose(text,num,tag=True))
                check(j is not None,"unlocated "+str(key))
                offset = sum(s<j for s in first)
                if j in first:
                    touched.add(j)
                for b,word in enumerate(choices,1):
                    lengths = len(iv.UNIT.findall(word.replace("{","").replace("}","")))
                    branches.append((code,i+1,*key,m[3],num,offset,int(j in first),len(choices),b,lengths,shape(word),
                                     int(bool(NARROW.search(text)))))
            for at,j in enumerate(first):
                labels = ["all", "type-"+typ]
                if typ=="P":
                    if at==0:
                        labels.append("first")
                        if "<%>" in text:
                            labels.append("marked-head")
                        if "<%>" in text or m[3].startswith("@"):
                            labels.append("head-or-locator")
                    if at==len(first)-1:
                        labels.append("last")
                    if at in gaps or at+1 in gaps:
                        labels.append("gap-adjacent")
                    if at in gaps:
                        labels.append("after-gap")
                    if at+1 in gaps:
                        labels.append("before-gap")
                base.update(labels)
                if j in touched:
                    other.update(labels)
        non = sum("[" in s and not LOC.match(s) for s in raw)
        check(not any("[" in s and s.startswith("<") and not LOC.match(s) for s in raw),"unparsed locus")
        catalog.append((code,path.name,day,acq,url,sha,total,non,sum(loci.values()),nshort,loci["P"],loci["L"],
                        loci["R"],loci["C"],groups[1],groups[2],groups[3],sum(v for k,v in groups.items() if k>3)))
        if sum(loci.values()):
            for label,n in sorted(base.items()):
                positions.append((code,label,n,other[label],f"{other[label]/n:.6f}"))
        if code=="3b":
            gate = [("original all loci",658,sum(loci.values()),"failed"),
                    ("lowercase first branch",658,nshort,"pass"),("expanded inventory",728,sum(loci.values()),"pass")]
            check((nshort,sum(loci.values()),groups[2],groups[3])==(658,728,814,3),"expanded inventory")
    save("sources","edition file version acquired url sha256 loci non_locus_bracket_lines bracket_loci narrow P L R C "
         "single binary ternary more",catalog)
    save("branches","edition line page locus type group offset occupied branches branch length shape narrow_locus",branches)
    save("positions","edition position slots touched share",positions)
    save("gate","test expected observed status",gate)


def baseline(repo,dl,raw,fault):
    vx.setup(repo,dl)
    a = vx.lines()
    b = t130.zl_lines(repo)
    path = dl/"ivtff/ZL3b-n.txt"
    check(raw==(repo/"voynich_20261028/data/ZL3b-n.txt").read_text().splitlines(),"same archive")
    rows = U.parse(raw)
    check(U.standard(rows,False)==U.legacy.lines(path),"T328")
    z = U.parse(raw,True,True)
    expected = []
    for r in z:
        words = [w for _,w,_ in U.selected(r,False)]
        if words:
            expected.append((None if r.lang=="?" else r.lang,*r.key,words,r.start,r.end))
    check([(r["lang"],r["page"],r["line"],r["words"]) for r in a]==[r[:4] for r in expected],"vx")
    check([(lg,page,[vx.glyphs(w) for w in ws],st,en) for lg,page,_,ws,st,en in expected]==b,"T130")
    flat = [choose(s) if LOC.match(s) else s for s in raw]
    check(U.parse(flat)==rows,"first branches")
    if fault=="original":
        check(sum("[" in s and bool(LOC.match(s)) for s in raw)==658,"original all loci")
    print("Reader lines",len(a),len(b),len(U.standard(rows,False)))


def fixtures(fault):
    t = "a[b:c:d][x:y].a[?:].{ab}<->c"
    check(choose(t)=="abx.a?.{ab}<->c" and choose(t,1,3 if fault!="branch" else 2)=="adx.a?.{ab}<->c","branch")
    check(slots(choose(t,1,tag=True))[1]==slots(choose(t,2,tag=True))[1]==0,"repeat")
    check(slots(choose(t,3,2))[0][1]=="a","empty")
    check(slots(choose(t))[2]=={3},"gap")
    check(NARROW.search("[a:b]") and not NARROW.search("[{ch}:k]"),"narrow")


def run(repo,dl,fault):
    fixtures(fault)
    files = manifest.sources(dl)
    raw = files["3b"][0].read_text().splitlines()
    baseline(repo,dl,raw,fault)
    inventory(files)


if __name__=="__main__":
    run(Path(args[1]),Path(args[4]),args[5] if len(args)>5 else "")
