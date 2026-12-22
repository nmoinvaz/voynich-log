"""Link single-branch events to original input frames without running a finding."""
from collections import defaultdict, Counter
import csv
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t807_branches import OUT, args, check, save
import t763_index as index


def read(name):
    with (OUT/name).open(newline="") as f:
        return list(csv.DictReader(f))


def flag(n,total):
    return total and n*20>total


def tally(changed,lost):
    return len(changed|lost)


def checks(fault):
    seen = {"word-2","word-3"} if fault!="union" else {"word-2"}
    check(tally({"word-1","word-2"},seen)==3,"overlap")
    check(not flag(1,20) and flag(1,19 if fault!="cut" else 20) and not flag(0,0),"strict threshold")



def page_units():
    """Reconstruct T294 page edges and T790 windows from their own input filters."""
    from t807_units import variants
    from t807_branches import choose
    import t294_catchwords as feet
    import t790_phrase as phrase

    path = Path(args[4])/"ivtff/ZL3b-n.txt"
    raw = path.read_text().splitlines()
    known,h,order = feet.loci(Path(args[1]))
    pages = [p for p in order if known.get(p)]
    nxt = dict(zip(pages,pages[1:]))
    prev = {v:k for k,v in nxt.items()}
    tpl = phrase.load(path)
    langs = {p:l for p,l,_ in tpl}
    foot = re.compile(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?(\w+)>\s*(.*)")
    para = re.compile(r"<(f[0-9a-z]+)\.(\d+),[@+*=~&]?(P\w?)>\s*(.*)")
    loc = [defaultdict(dict),defaultdict(dict)]

    def setline(i,s):
        for a,rx in enumerate((foot,para)):
            m = rx.match(s)
            if not m:
                continue
            t = choose(m[4])
            if a:
                t = t.replace("<->",".")
            t = re.sub(r"\{([^}]*)\}",r"\1",re.sub("<[^>]*>","",t)).replace(",",".")
            loc[a][m[1]][i]=(m[3],[(i,j,w) for j,w in enumerate(t.split(".")) if re.fullmatch("[a-z]+",w)])

    for i,s in enumerate(raw):
        setline(i,s)
    for p in order:
        check([(t,[w for _,_,w in ws]) for t,ws in loc[0][p].values() if ws]==known.get(p,[]),"T294 "+p)
    for p,_,ls in tpl:
        check([[w for _,_,w in ws] for _,ws in loc[1][p].values() if ws]==ls,"T790 "+p)

    def edges(p):
        rows = [ws for t,ws in loc[0][p].values() if t.startswith("P") and ws]
        labs = [x for t,ws in loc[0][p].values() if t.startswith("L") for x in ws]
        return [x for ws in rows for x in ws][:3],(rows[-1][-3:] if rows else [])+labs

    def sample(p):
        out = defaultdict(dict)
        if p in langs:
            values = loc[1][p]
            if sum(len(ws) for t,ws in values.values())>=phrase.MINW:
                for i,(_,ws) in values.items():
                    for j in range(len(ws)-2):
                        out["phrase"][p,i,j] = tuple(ws[j:j+3])
        for left in (p,prev.get(p)):
            if left not in nxt:
                continue
            right = nxt[left]
            sides = tuple(tuple(x for x in side if len(x[2])>=4) for side in (edges(left)[1],edges(right)[0]))
            out["foot"][left,right] = sides
            if h[left].get("Q")!=h[right].get("Q"):
                out["foot-quire"][left,right] = sides
        return out

    base = defaultdict(dict)
    for p in sorted(set(pages)|set(langs)):
        for n,v in sample(p).items():
            base[n].update(v)
    check(len(base["foot"])==225 and len(base["foot-quire"])==17,"page transitions")
    check(len(base["phrase"])==sum(len(phrase.grams(phrase.stream(ls))) for _,_,ls in tpl),"windows")
    totals,events=[],[]
    for n,v in sorted(base.items()):
        for scope in (["All","A","B"] if n=="phrase" else ["All"]):
            totals.append(("normal",scope,n,sum(scope=="All" or langs[k[0]]==scope for k in v)))
    for i,(p,_),typ,num,b,new in variants(raw):
        before = sample(p)
        setline(i,new)
        after = sample(p)
        setline(i,raw[i])
        for n in sorted(set(before)|set(after)):
            a,z = before[n],after[n]
            for key in sorted(set(a)|set(z)):
                if a.get(key)==z.get(key):
                    continue
                state = "loss" if key not in z else "gain" if key not in a else "changed"
                scope = langs[p] if n=="phrase" else "-"
                events.append((i+1,num,b,"normal",n,scope,".".join(map(str,key)),"word",state))

    # Keep page pairs fixed. A changed member token exposes the pair's input.
    pairs = [r for r in read("../t783/pairs.csv") if r["scored"]=="1"]
    sets = {"plant-original":pairs,"plant-literal":[r for r in pairs if r["unsupported"]=="none"],
            "plant-no-arum":[r for r in pairs if r["unsupported"]=="none" and r["group"]!="arum"]}
    check([len(v) for v in sets.values()]==[14,13,12],"plant pairs")
    for n,v in sets.items():
        totals.append(("normal","All",n,len(v)))
    touches = set()
    for r in read("events_normal.csv"):
        if r["unit"]=="word" and r["field"]=="word":
            touches.add((int(r["line"]),int(r["group"]),int(r["branch"]),r["key"].split(".")[0]))
    for i,num,b,p in sorted(touches):
        for n,v in sets.items():
            for r in v:
                if p in (r["left"],r["right"]):
                    events.append((i,num,b,"normal",n,"-",r["left"]+"."+r["right"],"word","changed"))

    from t807_branches import U
    rows = U.parse(raw)
    pages = defaultdict(list)
    for row in rows:
        pages[row.key[0]].append(row)
    headers = {m[1]:s for s in raw if (m:=re.match(r"<(f\d+[rv]\d?)>",s))}

    def links(seq):
        found = {}
        prev = None
        for line in seq:
            w = next(U.selected(line,False),None)
            if w is None:
                continue
            if not prev or line.start or prev[0].end:
                depth = 0
            else:
                depth += 1
                if depth>=2 and prev[1]+code(w[1]) in {"yo","yd","oq","dq","sq","qC","qH"}:
                    found[prev[0].key+line.key[1:]] = (prev[2],w[:2])
            prev = line,code(w[1]),w[:2]
        return found

    def code(word):
        g = U.glyphs(word)[0]
        return {"ch":"C","sh":"H"}.get(g,g)

    base = {p:links(seq) for p,seq in pages.items()}
    total = sum(map(len,base.values()))
    check(total==624,"T679 later-line pairs "+str(total))
    totals.append(("normal","All","seven",total))
    for i,(p,j),typ,num,b,new in variants(raw):
        if typ!="P" or p not in pages:
            continue
        alt = U.parse([headers[p],new])
        if not alt:
            continue
        a,z = base[p],links([alt[0] if row.key==(p,j) else row for row in pages[p]])
        for k in sorted(set(a)|set(z)):
            if a.get(k)!=z.get(k):
                state = "loss" if k not in z else "gain" if k not in a else "changed"
                events.append((i+1,num,b,"normal","seven","-",".".join(map(str,k)),"word",state))
    save("base_pages","reader scope unit n",totals)
    save("events_pages","line group branch reader unit language key field state",events)


def matrix():
    totals,changes = {},defaultdict(lambda:defaultdict(set))
    for suffix in ("normal","braceless","pages"):
        mode = "normal" if suffix=="pages" else suffix
        for r in read("base_"+suffix+".csv"):
            totals[mode,r["scope"],r["unit"]] = int(r["n"])
        for r in read("events_"+suffix+".csv"):
            for scope in (["All"] if r["language"]=="-" else ["All",r["language"]]):
                for b in (r["branch"],"any"):
                    changes[mode,scope,r["unit"],r["field"],b][r["state"]].add(r["key"])
    return totals,changes


def count(total,states):
    lost,changed,gain = (states[s] for s in ("loss","changed","gain"))
    affected = tally(changed,lost)
    check(affected<=total and not ((lost|changed)&gain),"frozen keys")
    return (total,len(changed-lost),len(lost),len(gain),affected,
            f"{affected/total:.6f}" if total else "",("yes" if flag(affected,total) else "no") if total else "coverage")


def trace():
    past = {r["id"]:r for r in read("../t763/finding_audit.csv")}
    prefix = {r["id"]:r for r in read("../t792/prefix_findings.csv")}
    p792 = {r["script"][:-3]:r for r in read("../t792/scripts.csv")}
    sources = {p.stem:p.read_text() for p in sorted((index.ROOT/"scripts").rglob("*.py"))
               if not p.name.startswith("t807_")}
    roots = ["vx.lines","t130_133.zl_lines","t328_gap_junction.lines"]
    direct,imports,_,_ = index.index(sources,roots)
    broad,_,_,_ = index.index(sources,index.ROOTS)
    tasks = {t["id"]:t for t in index.read("tasks.csv")}
    ledger = index.read("findings.csv")
    check(len(ledger)==894 and len(prefix)==151 and len(past)==852,"snapshot")
    check(all(past[r["id"]]["result_file"]==r["result_file"] for r in ledger[:852]),"T763 paths")
    scripts = []
    for name in sorted(set(direct)|set(broad)|set(p792)|imports):
        scripts.append((name," ".join(sorted(direct.get(name,[]))),p792.get(name,{}).get("seed",""),
                        " ".join(sorted(broad.get(name,[]))),int(name in imports)))
    save("scripts","script shared_reach archived_reach expanded_reach imports_T328",scripts)
    for r in ledger:
        k,task = r["id"],r["task_id"]
        prior = past.get(k,{})
        pre = prefix.get(k,{})
        candidates = set(prior.get("script_candidates","").split()) | set(pre.get("reaching_scripts","").split())
        candidates |= index.producers(sources,tasks.get(task,{"id":task,"script":""}),r["result_file"])
        shared = candidates & direct.keys()
        archived = candidates & p792.keys()
        expanded = candidates & broad.keys()
        hit = shared or archived or expanded or candidates & imports
        via = "shared" if shared else "T792" if archived else "related" if expanded else "import" if hit else "-"
        if k in ("F790","F833","F855"):
            via = "panel"
        yield r,via,candidates,set(hit),pre.get("tier",""),prior.get("use","")


def frames():
    units = defaultdict(list)
    for r in read("../t763/counts.csv"):
        units[r["id"]].append((r["parser"],r["scope"],r["unit"],r["use"]))
    def add(ids,kinds,role="screen",scope="All"):
        for i in ids:
            for n in kinds.split():
                units[f"F{i:03}"].append(("normal",scope,n,role))
    add([433,454,462,790,833,855,875],"closer-label closer-text","closer")
    add([91,200,201,205,404,407,437,488,491,584,609,612,623,633,638,674,684,694,696,703,821,871],
        "type-L","label-screen")
    add([296],"foot foot-quire","page-input")
    add([874,880],"plant-original","input")
    add([880],"plant-literal plant-no-arum","input")
    add([763],"seven","input")
    add([860,861,863,866],"word","token-screen","B")
    add([873],"first")
    add([892],"gap")
    add([825,858],"type-C type-R","circle-screen")
    add([440,442,448,449,450,480,481,853],"page-head inner-head","screen")
    add([852,859,865,867,872],"marked-head","screen")
    add([851,854],"adjacent-last")
    add([856,857,862,864,865,867,890],"pair")
    add([864,870,888,890],"after")
    add([868,870,871],"later")
    add([869],"ordinary")
    for scope in ("All","A","B"):
        add([884],"phrase","input",scope)
    add([893],"phrase","input","B")
    add([894],"paraend","screen","B")
    for target,parents in [("F887",(50,95,106,112,119,125,138,150)),
                           ("F882",(84,123,124,159,203,296,371,373,380,415,442))]:
        for i in parents:
            for mode,scope,n,_ in units[f"F{i:03}"]:
                if target=="F887":
                    mode = "normal"
                elif i<152:
                    mode = "braceless"
                units[target].append((mode,scope,n,f"reference-F{i:03}"))
    return units


FIRST = set("first marked-head unmarked pf-head tk-head later start-form pair adjacent page-adjacent long-inside "
            "inside opening second-pair last-pair middle-pair pair3 triple post-pair cross on-break-page "
            "page-head inner-head later-head multi-head plant-page plant-later untouched".split())
LAST = set("last three-last adjacent-last paraend continuing end-form before-form".split())
LENGTH = {451,486,495,502,505,508,514,517,758,762,775,778,786,805,806,807,812,816,820,828,894}


def metric(i,n):
    if n=="type-L" and i in (488,491,609,623,633,638) or i==857 and n=="pair":
        return "length"
    if n=="type-L" and i in (200,821) or n in ("type-C","type-R") and i in (825,858):
        return "initial"
    if i in (320,321,322) and n.startswith("distinct-"):
        return "initial"
    if i in (851,854) and n=="adjacent-last" or i==743 and n in ("facing","turned"):
        return "initial"
    if i in LENGTH and n not in ("gap","break","gap-page-break","page-break"):
        return "length"
    if n in ("gap","break","gap-page-break","page-break","ordinary") and i not in (434,430):
        return "junction"
    if i in (873,860,861,124,128,135,137,141,699,715,717,743,808,821,825,298,299,300,319,320,321,323,325,343,350,353,685,705,710,713,714,716,718,727,729,739,740,
             757,760,767,773,774,780,783,787,788,795,800,811,814,822,824,829,837,840,847,856,859,862,864,
             865,867,870,890) and n in FIRST|{"after","head","word"}:
        return "initial"
    if n in ("pf-head","tk-head") or n.startswith("later-") and n[-1].isdigit():
        return "initial"
    if n in LAST and i in (86,87,88,107,110,112,121,127,129,156,188,189,195,196,383,391,395,467,470,779):
        return "final"
    return "word"


def main(fault):
    checks(fault)
    page_units()
    totals,events = matrix()
    mapped = frames()
    inventory,results,unit_table = [],[],[]
    columns = "original changed_only lost gained affected fraction flag"
    for (reader,scope,n),total in sorted(totals.items()):
        fields = ["word"]
        if n not in ("catch","catch-quire","foot","foot-quire","phrase","seven","plant-original","plant-literal","plant-no-arum") and not n.startswith("closer-"):
            fields += (["junction"] if n in ("gap","break","gap-page-break","page-break","ordinary")
                       else ["initial","final","length"])
        for field in fields:
            for b in ("2","3","any"):
                label = "closer" if n.startswith("closer-") else field
                unit_table.append((reader,scope,n,label,b,*count(total,events[reader,scope,n,field,b])))
    save("units","reader scope unit field branch "+columns,unit_table)
    lookup = {r[:5]:r[5:] for r in unit_table}
    for row,via,names,hit,tier,prior in trace():
        k,task = row["id"],row["task_id"]
        i = int(k[1:])
        specs = list(dict.fromkeys(mapped.get(k,[])))
        if i==889:
            via = "GC-only"
            specs = []
        if not specs and via!="GC-only" and via!="-":
            specs = [("normal","All","word","token-screen")]
        if not specs and tier in ("A","B"):
            specs = [("normal","All","word","token-screen")]
        if i<152 and tier in ("A","B"):
            specs = [("braceless" if n not in ("catch","catch-quire") else reader,scope,n,role)
                     for reader,scope,n,role in specs]
        inventory.append((k,task,via,tier," ".join(sorted(hit))," ".join(sorted(names)),prior,
                          len(specs),row["result_file"]))
        for reader,scope,n,role in specs:
            source = int(role[-3:]) if role.startswith("reference-F") else i
            label = "closer" if n.startswith("closer-") else metric(source,n)
            if n in ("catch","catch-quire") and i==296:
                role = "paragraph-screen"
            for b in ("2","3","any"):
                stat = lookup.get((reader,scope,n,label,b))
                if stat is None:
                    check((reader,scope,n) not in totals,"projection "+k+" "+n)
                    stat = count(0,defaultdict(set))
                results.append((k,task,via,role,reader,scope,n,label,b,*stat))
    save("inventory","finding task reach T792_tier hits candidates T763_use samples result",inventory)
    header = "finding task reach role reader scope unit field branch "+columns
    save("counts",header,results)
    check(len(set(results))==len(results),"duplicate finding rows")
    flags = [r for r in results if r[-1]=="yes" and r[8]=="any"]
    save("flagged",header,flags)
    print("Only general screens",len({r[0] for r in results}-{r[0] for r in results if r[3]!="token-screen"}))
    print("Reach",Counter(r[2] for r in inventory))
    print("Findings assigned",len({r[0] for r in results}),"flagged",len({r[0] for r in flags}))
    print("Flags by role",Counter(r[3] for r in flags))


if __name__=="__main__":
    main(args[5] if len(args)>5 else "")
