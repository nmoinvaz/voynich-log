"""Compare paragraph annotations with ZL3b, preserving the reference units."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import re
import sys

args = sys.argv[:]
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import t783_comments as manifest

OUT = here.parent / "results/t794"
P = re.compile(r"^<(f\w+)\.(\d+),([@+*=~&/!-]?)P\w?>\s*(.*)")
MODES = ("explicit","locator","start-only")


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def save(name,cols,rows):
    with (OUT/(name+".csv")).open("w",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(cols.split())
        w.writerows(rows)


def parse(rows):
    out = {}
    for s in rows:
        m = P.match(s)
        if not m:
            check(not re.match(r"^<f\w+\.\d+,.?P",s), "missed P "+s[:20])
            continue
        k = m[1],int(m[2])
        check(k not in out,"duplicate "+str(k))
        out[k] = ("<%>" in m[4],"<$>" in m[4],m[3]=="@")
    return out


def role(i,n):
    if n==1:
        return "only"
    if not i:
        return "first"
    if i==n-1:
        return "last"
    return "second" if i==1 else "middle"


class Layout:
    def __init__(self,rows,mode):
        self.rows = rows
        self.mode = mode
        self.support = tuple(any(r[i] for r in rows.values()) for i in range(3))
        self.cover = self.support[0] if mode=="start-only" else any(self.support[:2])
        self.pages = defaultdict(list)
        self.starts, self.ends, self.loc = set(),set(),{}
        self.parts, self.idx, self.piece, self.roles = [],{},{},{}
        self.adj, self.pairs = set(),set()
        self.multiple = set()
        self.size_parts = defaultdict(list)
        for k,(start,end,at) in rows.items():
            if start or (mode!="explicit" and at):
                self.starts.add(k)
            if end and mode!="start-only":
                self.ends.add(k)
            self.loc[k] = len(self.pages[k[0]])
            self.pages[k[0]].append(k)
        for pg,keys in self.pages.items():
            opened = False
            for i,k in enumerate(keys):
                if not i or k in self.starts or keys[i-1] in self.ends:
                    self.parts.append([])
                self.parts[-1].append(k)
                if i:
                    self.adj.add((keys[i-1],k))
                if rows[k][0]:
                    self.size_parts[pg].append([])
                    opened = True
                if opened:
                    self.size_parts[pg][-1].append(k)
                if k in self.ends:
                    opened = False
        self.multiple = {pg for pg,n in Counter(p[0][0] for p in self.parts).items() if n>1}
        for p in self.parts:
            self.pairs.update(zip(p,p[1:]))
            for i,k in enumerate(p):
                self.idx[k],self.piece[k],self.roles[k] = i,p,role(i,len(p))

    def window(self,k,left=2,right=1):
        if k not in self.loc:
            return None
        i = self.loc[k]
        return self.pages[k[0]][max(0,i-left):i+right+1]

    def bin(self,k):
        j = self.idx[k]
        if j<3:
            return ("head","one-two","two-three")[j]
        return "last" if self.roles[k]=="last" else "middle"


def span(a,b,x,y):
    if x not in b.loc or y not in b.loc:
        return False
    return (a.pages[x[0]][a.loc[x]:a.loc[y]+1]==b.pages[x[0]][b.loc[x]:b.loc[y]+1])


def status(a,b,unit):
    kind,*keys = unit
    x,y = keys[0],keys[-1]
    if (not b.cover and kind not in ("marked","end","at")) or any(k not in b.rows for k in keys):
        return "missing"
    if kind in ("start","end","at","marked"):
        field = {"start":0,"end":1,"at":2,"marked":0}[kind]
        if kind=="start" and b.mode=="locator":
            if not b.support[0]:
                return "missing"
            same = (x in a.starts)==(x in b.starts)
        else:
            if not b.support[field]:
                return "missing"
            same = a.rows[x][field]==b.rows[x][field]
    elif kind in ("pair","cross","adjacent-role","bin","later-pair","first-two"):
        if (x,y) not in b.adj:
            return "missing"
        same = ((x,y) in a.pairs)==((x,y) in b.pairs)
        if kind in ("bin","adjacent-role","later-pair","first-two"):
            near = [y] if kind=="bin" else [x,y]
            if any(a.window(k)!=b.window(k) for k in near):
                return "missing"
            if kind=="bin":
                same = same and a.bin(y)==b.bin(y)
            elif kind=="adjacent-role":
                same = same and all(a.roles[k]==b.roles[k] for k in near)
            elif kind=="first-two":
                if not b.support[0]:
                    return "missing"
                same = same and b.rows[x][0]
            else:
                same = same and b.idx[x]>0
    elif kind=="on-break-page":
        if (x,y) not in b.adj or a.window(y)!=b.window(y):
            return "missing"
        if x[0] not in b.multiple and a.pages[x[0]]!=b.pages[x[0]]:
            return "missing"
        same = x[0] in b.multiple and b.bin(y)=="one-two"
    elif kind=="role":
        if a.window(x)!=b.window(x):
            return "missing"
        same = a.roles[x]==b.roles[x]
    elif kind in ("member","sizes","heads","jump","position"):
        if kind!="member" and not b.support[0]:
            return "missing"
        if not span(a,b,x,y):
            return "missing"
        if kind=="heads":
            between = b.pages[x[0]][b.loc[x]:b.loc[y]+1]
            same = [k for k in between if b.rows[k][0]]==[x,y]
        elif kind=="position":
            same = b.rows[x][0] and b.piece[y][0]==x and (keys[1],y) in b.pairs
        elif kind=="jump":
            if any(a.window(k)!=b.window(k) for k in keys):
                return "missing"
            z = keys[1]
            same = b.rows[z][0] and b.idx[x]>0 and b.roles[x]=="last" and (z,y) in b.pairs
        else:
            if a.window(x,1,0)!=b.window(x,1,0) or a.window(y,0,1)!=b.window(y,0,1):
                return "missing"
            if kind=="member":
                same = a.piece[x]==b.piece[x]
            else:
                z = keys[1]
                groups = b.size_parts[x[0]]
                same = any(p[0]==x and q[0]==z and q[-1]==y and b.loc[p[-1]]==a.loc[keys[2]]
                           for p,q in zip(groups,groups[1:]))
    else:
        raise ValueError(kind)
    return "same" if same else "changed"


def flag(n,total):
    return n*20>total


def fixture(fault):
    ks = [("f1r",i) for i in range(6)]
    def toy(text,mode="explicit"):
        return Layout({k:("s" in t,"e" in t,"@" in t) for k,t in zip(ks,text) if t!="X"},mode)
    a = toy(["s","","","","e","se"])
    check(list(a.roles.values())==["first","second","middle","middle","last","only"],"precedence")
    b = toy(["s","e","s","","e","se"] if fault!="split" else ["s","","","","e","se"])
    check(b.roles[ks[1]]=="last" and status(a,b,("pair",ks[1],ks[2]))=="changed","split")
    check(status(b,a,("cross",ks[1],ks[2]))=="changed","join")
    c = toy(["s","X","","","e","se"])
    check(status(a,c,("role",ks[2]))==status(c,a,("pair",ks[0],ks[2]))=="missing","coverage")
    d = toy(["","@","","","e","e"])
    check(status(a,Layout(d.rows,"locator"),("start",ks[0]))=="missing","absent field")
    check(status(a,d,("marked",ks[0]))=="missing" and status(a,d,("role",ks[0]))=="same","partial")
    check(len(Layout(d.rows,"locator").parts)==3 and len(d.parts)==2,"locator")
    check(status(a,toy(["@"]*6),("pair",ks[0],ks[1]))=="missing","no explicit marks")
    check(not flag(1,20) and flag(1,19 if fault!="cut" else 20),"threshold")


def baseline(path,raw,fault):
    sys.argv = args[:5]+[str(OUT),"audit"]
    import t774_jump as J
    import t770_second as second
    import t772_restart as restart
    import t784_pairsize as sizes
    import t707_position as pos
    import t328_gap_junction as old
    sys.argv = args[:]
    H,T = J.H,J.T
    marked,words,paras = J.read(path)
    records = old.lines(path)
    hdr = pos.headers(path)
    lang = {k:hdr.get(k[0],{}).get("L") for k in raw}
    keys = [k for k in raw if lang[k] in ("A","B")]
    import t763_units as old_units
    drop = {l.key for l in old_units.parse(path.read_text().splitlines()) if not list(old_units.selected(l,False))}
    check(len(keys)==len(marked)==4024 and len(records)==4023 and drop=={("f84v",50)},"A/B lines")
    oldkeys = [k for k in keys if k not in drop]
    logged = dict(zip(oldkeys,records,strict=True))
    for k,m in zip(keys,marked):
        check((lang[k],k[0],*raw[k][:2])==(m[0],m[1],*m[4:]),"marked loader")
        if k in drop:
            continue
        r = logged[k]
        check((lang[k],k[0],raw[k][0] or raw[k][2],raw[k][1])==(r[0],r[1],*r[4:]),"T328 flags")
    S = defaultdict(list)
    def add(name,mode,kind,*lines):
        S[name].append((mode,(kind,*lines)))
    A = {mode:Layout({k:v for k,v in raw.items() if k not in drop or mode=="explicit"},mode)
         for mode in MODES}
    for mode,L in A.items():
        name = {"explicit":"E","locator":"L","start-only":"S"}[mode]
        for k in (keys if mode=="explicit" else oldkeys):
            add(name+"-role",mode,"role",k)
            if k in L.starts:
                add(name+"-heads",mode,"marked" if mode=="explicit" else "start",k)
            elif mode=="locator":
                add("later",mode,"start",k)
            if mode=="locator":
                add("ends" if raw[k][1] else "continuing",mode,"end",k)
            if not L.idx[k]:
                add(name+"-membership",mode,"member",k,L.piece[k][-1])
            else:
                x = L.piece[k][L.idx[k]-1]
                add(name+"-pairs",mode,"pair",x,k)
                if mode=="start-only":
                    if L.idx[k]==1 and x[0] in L.multiple:
                        add("on-break-page",mode,"on-break-page",x,k)
                    add("bin-"+L.bin(k),mode,"bin",x,k)
                    add("ordered-role",mode,"adjacent-role",x,k)
                if mode=="locator" and any(logged[x][3]) and any(logged[k][3]):
                    add("double-gap",mode,"pair",x,k)
                if mode=="locator" and not any(logged[x][3]) and any(logged[k][3]):
                    add("unsplit-gap",mode,"pair",x,k)
        for x,y in sorted(L.adj-L.pairs):
            if lang[x] in ("A","B"):
                add(name+"-breaks",mode,"cross",x,y)
    sys.argv = args[:5]
    import t732_transfer as transfer
    data = transfer.load(Path(args[4]),Path(args[1]))
    for name,subset in zip(("mapped","mapped-three"),transfer.subsets(*data)[2:]):
        for j in subset:
            p = data[0][j]
            add(name,"locator","pair",p["ka"],p["kb"])
    sys.argv = args[:]
    check([len(S[s]) for s in ("unsplit-gap","mapped","mapped-three")]==[47,172,120],"gap pairs")
    for p in A["start-only"].parts:
        if hdr.get(p[0][0],{}).get("I")=="S" and lang[p[0]] in ("A","B"):
            add("section-S","start-only","member",p[0],p[-1])
            if lang[p[0]]=="B":
                add("recipe","start-only","member",p[0],p[-1])
    check(len(S["section-S"])==292,"T625")
    for r in csv.DictReader(open(OUT.parent/"t783/stars.csv")):
        page,num = r["locus"].split(".")
        k = (page,int(num))
        add("star-"+r["field"],"explicit","marked",k)
    check([len(S["star-"+n]) for n in ("points","dot")]==[214,191],"T783")
    explicit = A["explicit"]
    allkeys = set(keys)
    check([[keys[i] for i in p] for p in paras]==[p for p in explicit.parts if p[0] in allkeys],"paragraphs")
    check([len(S[n]) for n in ("E-heads","L-heads","ends","L-pairs","E-pairs","double-gap")]==
          [709,712,709,3311,3314,452],"T763 counts")
    opening = pos.load(path)
    lengths = [(lg,p[0][0],len(p)) for lg in "AB" for p in A["start-only"].parts if lang[p[0]]==lg]
    check(lengths==[(lg,page,len(text)) for lg,sec,page,text in opening],"T658 paragraphs")
    check([len(S["bin-"+n]) for n in ("one-two","two-three","middle","last")]==
          [711,649,1459,492],"T707 bins")
    check(len(S["S-breaks"])==516 and len(S["on-break-page"])==669,"T705")
    written = J.W.loader("written")(path)
    known = defaultdict(list)
    for p in paras:
        i = p[0]
        if marked[i][4]:
            cls = H.classify(marked[i][2])
            known[keys[i][0]].append((keys[i],cls))
            if len(p)>1 and cls in T.GALLOWS:
                for opt in ("a","b"):
                    if T.upper(words[i],opt) is not None and words[p[1]][0][0]!="?":
                        add("gallows-"+opt,"explicit","first-two",keys[i],keys[p[1]])
        for j,(x,y) in enumerate(zip(p,p[1:])):
            top = words[x]
            readable = [w for w in top if w[0]!="?"]
            if j and T.classify(top[0][0]) in second.PAIRABLE and len(readable)>=2 and words[y][0][0]!="?":
                add("second-word","explicit","later-pair",keys[x],keys[y])
            if marked[i][4] and J.opener(top) and J.opener(words[y]):
                add("second-line" if not j else "after-second","explicit","position",keys[i],keys[x],keys[y])
            gaps = written[x][3]
            if any(gaps) and "?" not in (top[0][0],top[gaps.index(True)][0],words[y][0][0]):
                add("upper-gap","explicit","pair",keys[x],keys[y])
    for seq in known.values():
        for (x,c),(y,d) in zip(seq,seq[1:]):
            if c and d:
                add("known","explicit","heads",x,y)
    for p,q in zip(paras,paras[1:]):
        i,j = p[-1],q[0]
        if keys[i][0]!=keys[j][0] or not marked[j][4] or len(p)<2 or len(q)<2:
            continue
        if H.classify(marked[j][2]) in T.GALLOWS and J.opener(words[i]) and J.opener(words[q[1]]):
            add("jump","explicit","jump",keys[i],keys[j],keys[q[1]])
    for n,found,total in (("jump",J.units(path)[0],442),("upper-gap",restart.units(path)[0],569),
                          ("second-word",second.units(path)[0],2027)):
        check([u[1][1][0] for u in S[n]]==[row[1] if n=="jump" else row["page"] for row in found]
              and len(found)==total,n)
    check([len(S[n]) for n in ("gallows-a","gallows-b","second-line","after-second")]==[624,623,707,2589],
          "gallows and seconds")
    for page,cell,lengths in sizes.eligible(sizes.load(path)):
        members = explicit.size_parts[page]
        check(lengths==list(map(len,members)),"T784 exact membership "+page)
        for p,q in zip(members,members[1:]):
            for sub in ("all", "1A","2B"):
                if sub=="all" or "".join(cell[:2])==sub:
                    add("sizes-"+sub,"explicit","sizes",p[0],q[0],p[-1],q[-1])
    check([len(S["sizes-"+s]) for s in ("all","1A","2B")]==[251,115,115],"T784 sizes")
    for name in ("E-heads","L-heads","ends","later","continuing","known","L-pairs","L-membership",
                 "E-pairs","S-pairs","S-membership","S-role","L-role","jump","second-word","upper-gap"):
        for lg in "AB":
            S[name+"-"+lg] = [u for u in S[name] if lang[u[1][1]]==lg]
    check([len(S["known-"+lg]) for lg in "AB"]==[120,393],"T760 known")
    check([len(S["L-heads-"+lg]) for lg in "AB"]==[234,478 if fault!="heads" else 475],"T328 heads")
    return S,A,drop


def inventory(S):
    old = {r["id"]:r for r in csv.DictReader(open(OUT.parent/"t763/finding_audit.csv"))}
    ledger = {r["id"]:r for r in csv.DictReader(open(here.parent/"findings.csv"))}
    check(len(old)==852 and len(ledger)==884 and all(ledger[k]["result_file"]==v["result_file"]
          for k,v in old.items()),"ledger coverage")
    groups = defaultdict(list)

    def use(ids,names,role="screen"):
        for idx in ids:
            for name in names.split():
                check(name in S and S[name],name)
                groups[f"F{idx:03}"].append((role,name))
    use([84,151,297,298,299,300,324,355,384,695,709],"L-heads later")
    use([86,127,129,134,136,139,140,170,180,196,385,429,432],"ends continuing")
    use([128,319,320,321,339,351,352,353,354,381,414,464,785,796,804,826],"L-pairs")
    use([359,360,405],"L-membership-B")
    use([373,374],"L-membership-A L-membership-B")
    use([162,163,403,404],"recipe")
    use([698],"section-S","input")
    use([191,198,249,251,257,258,259,260,310,356,394,439,653],"L-membership L-breaks")
    use([323,325,685,710,714,716,739,763],"ordered-role")
    use([337,389,809,851],"L-pairs","input")
    use([343,350,811,814,824,829],"double-gap","input")
    use([382,383,388,391,392,467,779],"continuing later")
    use([440,442,448,449,450,480,481,853],"L-heads L-membership")
    use([451,452,494,495,497,500,501,502,503,504,505,506,508],"L-role L-membership")
    use([512,515,517,524,672],"L-membership-B")
    use([454,462,790,833,855],"L-pairs later continuing","panel")
    use([692,705,707,708,715,736,770,786,801,817,823,868],"later")
    use([692,705,708,717],"E-heads L-heads","reference")
    use([699,700,713,718,727,729,757,760,767,773,774,780,783,787,800,837,847,856],"S-pairs S-membership")
    use([740],"S-pairs S-membership","input")
    use([758,762,775,805,806,807,812,816,820,830,832,834,836,839,843],"ends continuing")
    use([788],"S-breaks","input")
    use([788],"on-break-page","reference")
    use([795],"bin-one-two bin-two-three bin-middle bin-last","input")
    use([818,854,857],"L-pairs")
    use([822],"mapped mapped-three","input")
    use([840],"unsplit-gap","input")
    use([852],"known-A known-B E-heads-A E-heads-B","input")
    use([859],"gallows-a gallows-b","input")
    use([860,861,863,866],"L-pairs-B")
    use([862],"second-word","input")
    use([864],"upper-gap","input")
    use([865],"jump","input")
    use([867],"second-line after-second","input")
    use([869],"E-heads E-membership")
    use([872,878],"star-points star-dot","reference")
    use([876,882,883],"E-heads L-heads L-pairs","reference")
    use([877],"sizes-all sizes-1A sizes-2B","input")
    out = []
    for k,r in ledger.items():
        task = r["task_id"]
        producer = old[k]["script_candidates"] if k in old else ""
        if not producer:
            producer = " ".join(sorted(p.stem for p in here.glob(task.lower()+"*.py")
                                        if re.match(task.lower()+r"(?!\d)",p.stem)))
        labels = " ".join(role+"/"+n for role,n in groups.get(k,[]))
        if k=="F884":
            labels = "outside frozen list"
        out.append((k,task,producer,labels,r["result_file"]))
    save("inventory","finding task producers assignments result",out)
    return [(k,ledger[k]["task_id"],role,n) for k in sorted(groups) for role,n in groups[k]]


def fmt(k):
    return f"{k[0]}.{k[1]}"


def base_comparison(src,a,b):
    lines,links = [],[]
    C = Counter()
    for k in sorted(set(a.rows)|set(b.rows)):
        row = [src,a.mode,fmt(k)]
        for layout in (a,b):
            if k in layout.rows:
                row.extend(map(int,layout.rows[k]))
                row.extend([layout.roles[k],layout.idx[k]+1] if layout.cover else ["",""])
            else:
                row.extend([""]*5)
        for field in ("marked","end","at","role"):
            v = status(a,b,(field,k)) if k in a.rows else "source-only"
            C[field,v]+=1
            row.append(v)
        lines.append(row)
    for x,y in sorted(a.adj|b.adj):
        if (x,y) not in a.adj:
            v = "source-only"
        elif not b.cover:
            v = "no-coverage"
        elif (x,y) not in b.adj:
            v = "missing"
        elif (x,y) in a.pairs:
            v = "kept" if (x,y) in b.pairs else "lost"
        else:
            v = "gained" if (x,y) in b.pairs else "break"
        C["link",v]+=1
        links.append([src,a.mode,fmt(x),fmt(y),int((x,y) in a.pairs) if (x,y) in a.adj else "",
                      int((x,y) in b.pairs) if b.cover and (x,y) in b.adj else "",v])
    check(sum(C["role",s] for s in ("same","changed","missing"))==len(a.rows),"line partition")
    check(sum(C["link",s] for s in ("kept","lost","gained","break","missing","no-coverage"))==len(a.adj),
          "adjacency partition")
    summary = [src,a.mode,len(a.rows),len(b.rows)]
    for field in ("marked","end","at","role"):
        summary += [C[field,s] for s in ("same","changed","missing")]
    summary += [C["link",s] for s in ("kept","lost","gained","break","missing","source-only","no-coverage")]
    return lines,links,summary


def audit(dl,fault):
    fixture(fault)
    files = manifest.sources(dl)
    path = files["3b"][0]
    raw = parse(path.read_text().splitlines())
    S,A,drop = baseline(path,raw,fault)
    assignments = inventory(S)
    save("units","sample mode kind loci",((n,m,u[0]," ".join(map(fmt,u[1:])))
         for n in sorted(S) for m,u in S[n]))
    sources,lines,links,summary,profiles,results = [],[],[],[],[],[]
    for src,(file,day,acq,url,sha) in files.items():
        other = parse(file.read_text(errors="replace").splitlines())
        sources.append([src,file.name,day,acq,url,sha,len(other),*(sum(v[i] for v in other.values()) for i in range(3))])
        B = {}
        for mode in MODES:
            a,b = Layout(raw,mode),Layout(other,mode)
            one,two,row = base_comparison(src,a,b)
            lines.extend(one)
            links.extend(two)
            summary.append(row)
            B[mode] = b if mode=="explicit" else Layout({k:v for k,v in other.items() if k not in drop},mode)
        if src=="1b":
            stress = []
            for n in ("L-heads","L-heads-A","L-heads-B","later","later-A","later-B"):
                available = [u[1] for mode,u in S[n] if u[1] in B["locator"].rows]
                changed = sum((k in A["locator"].starts)!=(k in B["locator"].starts) for k in available)
                stress.append((src,n,len(S[n]),len(available),changed))
            check(stress[0][-1]==479,"raw selector")
            save("stress","source sample original present raw_selector_flips",stress)
        cache,profiles_by_name = {},{}
        for n in sorted(S):
            c = Counter()
            for mode,u in S[n]:
                if (mode,u) not in cache:
                    cache[mode,u] = status(A[mode],B[mode],u)
                c[cache[mode,u]]+=1
            total = len(S[n])
            known = total-c["missing"]
            delta = c["changed"]
            check(c["same"]+delta==known and (src!="3b" or c["same"]==total),"unit check "+n)
            row = [S[n][0][0],total,known,c["missing"],c["same"],delta,
                   f"{delta/total:.6f}" if known else "",f"{delta/known:.6f}" if known else "",
                   ("yes" if flag(delta,total) else "no") if known else "coverage"]
            profiles_by_name[n] = row
            profiles.append([src,n,*row])
        for k,task,role,n in assignments:
            results.append([k,task,role,src,n,*profiles_by_name[n]])
    save("sources","edition file version_date acquired url sha256 P_lines starts ends locators",sources)
    save("lines","edition mode locus Z_start Z_end Z_at Z_role Z_position start end at role position "
         "start_check end_check locator_check role_check",lines)
    save("pairs","edition mode upper lower Z_inside inside comparison",links)
    cols = " ".join(f"{a}_{b}" for a in ("start","end","at","role") for b in ("same","changed","missing"))
    save("summary","edition mode reference native "+cols+" kept lost gained break missing source_only unavailable",summary)
    fields = "edition sample mode original comparable missing same changed fraction comparable_fraction flag"
    save("samples",fields,profiles)
    save("counts","finding task scope "+fields,results)
    flags = [r for r in results if r[-1]=="yes"]
    save("flagged","finding task scope "+fields,flags)
    for scope in ("input","screen","panel","reference"):
        print(scope,len({r[0] for r in results if r[2]==scope}),len({r[0] for r in flags if r[2]==scope}))
    print("Unique findings",len({r[0] for r in results}),"flagged",len({r[0] for r in flags}))
    print("Flags", Counter(r[3] for r in flags))


if __name__=="__main__":
    audit(Path(args[4]),args[5] if len(args)>5 else "")
