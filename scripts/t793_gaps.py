"""Compare drawing gap positions on frozen ZL loci. No study scores."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
import re
import sys

args = sys.argv[:]
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import t442_ivtff as iv
import t783_comments as manifest

OUT = here.parent / "results/t793"
MARK = re.compile(r"(<[-~]>)")
LOC = re.compile(r"^<(f\w+)\.(\d+),([^>]+)>\s*(.*)")
DASH = "<->"


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def save(name, header, data):
    with (OUT / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(data)


def parse(raw):
    words, marks, glyphs = [], [], []
    for part in MARK.split(iv.clean_text(raw)):
        if MARK.fullmatch(part):
            marks.append((len(words), part, len(glyphs)))
        else:
            for word in re.split("[.,]", re.sub(r"<[^>]*>|\s", "", part)):
                if word:
                    words.append(word)
                    glyphs.extend(iv.UNIT.findall(word))
    toks, seps, *_ = iv.tokens(raw)
    check(words == ["".join(w) for w in toks], "token check")
    check({i for i, m, g in marks if i < len(words)} ==
          {i for i, sep in enumerate(seps) if sep == "-"}, "T442 offset check")
    return words, marks, tuple(glyphs)


def lines(path):
    p, other = {}, []
    for s in path.read_text(errors="replace").splitlines():
        if not s.startswith("<"):
            continue
        m = LOC.match(s)
        if not m:
            check(not MARK.search(s), "unparsed gap "+s[:18])
            continue
        k = m[1], int(m[2])
        rec = (m[3], *parse(m[4]))
        if re.fullmatch(r"[@+*=&~/!]?P\w?", m[3]):
            check(k not in p, "duplicate P "+str(k))
            p[k] = rec
        elif rec[2]:
            other.append((k, rec))
    return p, other


def offsets(rec, mode="literal"):
    if not rec:
        return []
    return [i for i, m, g in rec[2] if 0 < i < len(rec[1]) and (mode == "both" or m == DASH)]


def align(a, b):
    same = Counter(a) & Counter(b)
    x, y = [sorted((Counter(t) - same).elements()) for t in (a, b)]
    return ([(i, i, "same") for i in sorted(same.elements())] +
            [(i, j, "moved") for i, j in zip(x, y)] +
            [(i, None, "lost") for i in x[len(y):]] +
            [(None, j, "extra") for j in y[len(x):]])


def outcome(unit, status):
    seen = {status.get(site, "missing") for site in unit}
    return next((s for s in ("missing", "lost", "moved") if s in seen), "same")


def sites(a, b):
    states = {i:s for i, j, s in align(a, b) if i is not None}
    states["first"] = "lost" if not b else "same" if a and a[0] == b[0] else "moved"
    states["none"] = "lost" if b else "same"
    states["any"] = "same" if b else "lost"
    states["line"] = "same" if a == b else "lost" if not b else "moved"
    states["covered"] = "same"
    return states


def flag(moved, n):
    return moved * 20 > n


def fixtures(fault):
    r = parse("a,[b:c].<->?.{xy}<~>@123;<!note.x>")
    check(r[1] == [(2,DASH,2), (4,"<~>",5)] and offsets(("P", *r)) == [2], "slot check")
    check(parse("ab<->?")[2] == parse("a.b<->?")[2], "spacing")
    check(align([2,4,7], [4,5]) == [(4,4,"same"),(2,5,"moved"),(7,None,"lost")], "ordered")
    a = sites([3], [1,3] if fault != "first" else [3])
    check(a[3]=="same" and a["first"]=="moved" and a["none"]=="lost", "first split")
    check(outcome([3,7], a)=="missing" and outcome(["first","none"],a)=="lost", "coverage")
    check(not flag(1,20) and flag(1,19 if fault!="cut" else 20), "threshold")


def samples(ref, path, repo, dl, fault):
    sys.argv = args[:5]
    import t732_transfer as transfer
    import t763_units as audit
    import t434_load as clean
    sys.argv = args[:5] + [str(OUT), "audit"]
    import t772_restart as upper
    sys.argv = args[:5]
    import t738_gaps as seg
    import t778_restart as lead
    sys.argv = args[:]
    samples = defaultdict(list)
    add = lambda name, *sites: samples[name].append(sites)
    for k, rec in ref.items():
        if offsets(rec):
            add("marked", (k,"any"))
        for i in offsets(rec):
            add("all-P", (k,i))
    check(len(samples["marked"]) == 616, "T729 marked P")
    raw = path.read_text().splitlines()
    rows = audit.parse(raw)
    recs = transfer.zl_records(path)
    L = audit.legacy.lines(path)
    check(audit.standard(rows,False)==L==[r["line"] for r in recs], "T328 inputs")
    lang = {r.key:r.lang for r in rows}
    hand = {r.key:r.hand for r in rows}
    section = {r.key:r.section for r in rows}

    # Link the loader's flags to their raw marker ordinals, including skipped tokens.
    ids = {}
    for s in raw:
        m = LOC.match(s)
        if not m:
            continue
        k = m[1], int(m[2])
        if k not in lang:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace(DASH, ".GAP.")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        js = [j for j,x in enumerate(re.split("[.,]", t)) if x=="GAP"]
        ids[k] = dict(zip(js, offsets(ref[k]), strict=True))
    frozen = {}
    for rare in (False,True):
        frozen[rare] = {}
        for line in rows:
            k = line.key
            active = list(audit.selected(line, rare))
            keep = [(j, ids[k][mark]) for j, (_,_,mark) in enumerate(active) if j and mark is not None]
            frozen[rare][k] = keep
            for j,i in keep:
                add("numeric" if rare else "junction", (k,i))
    check(len(set(samples["junction"]) | set(samples["numeric"]))==733, "T763 union")
    check(len(samples["junction"]) == (731 if fault=="junction" else 732), "T328 gaps")
    for a, r in zip(L,recs):
        k = r["key"]
        check([j for j,i in frozen[False][k]] == [j for j,x in enumerate(a[3]) if x],"flag keys")
        for j in range(1,len(a[2])):
            if not a[3][j]:
                add("ordinary",(k,"clear"+str(r["idx"][j])))
                if j<len(a[2])-1 and not a[3][j+1] and len(a[2][j])>=2:
                    unit = ((k,"clear"+str(r["idx"][j])),(k,"clear"+str(r["idx"][j+1])))
                    add("inner",*unit)
                    if a[2][j][0] in ("ch","sh"):
                        add("inner-ch-sh",*unit)
        for j,i in frozen[False][k]:
            for side,word in (("before",a[2][j-1]),("after",a[2][j])):
                if len(word)>=2:
                    add(side+"-form",(k,i))
                    if word[0] in ("ch","sh"):
                        add(side+"-ch-sh",(k,i))
    check([len(samples[s+"-ch-sh"]) for s in ("after","before")]==[181,144],"T778 targets")
    for side, kind in (("after","restart"),("before","before")):
        got = lead.corpus(L,kind)["units"]
        check([u[0][0][0] for u in samples[side+"-ch-sh"]]==[p for _,p,w,label in got if label],"T778 pages")
    for a,b in zip(recs,recs[1:]):
        x,y = a["key"],b["key"]
        if x[0]!=y[0] or a["line"][5] or b["line"][4]:
            continue
        if not any(b["line"][3]):
            if not any(a["line"][3]):
                for word in b["line"][2][1:]:
                    add("unsplit-words",(x,"unsplit"),(y,"unsplit"))
            continue
        if any(a["line"][3]):
            add("double",(x,"usable"),(y,"usable"))
        else:
            add("unsplit",(x,"unsplit"),(y,"usable"))
    check((len(samples["double"]),len(samples["unsplit"]))==(452,47),"T721 and T730")
    data = transfer.load(dl,repo)
    pairs = data[0]
    check([((p["ka"],"usable"),(p["kb"],"usable")) for p in pairs]==samples["double"],"T732 keys")
    for name, subset, n in zip(("mapped","mapped-three"),transfer.subsets(*data)[2:],(172,120)):
        check(len(subset)==n,"T732 "+name)
        samples[name] = [samples["double"][i] for i in subset]

    written = upper.W.loader("written")(path)
    marked = upper.H.marked(path)
    check(len(marked)==len(rows)==len(written),"T772 loci")
    for para in upper.T.paragraphs(marked):
        if marked[para[0]][4]:
            for pos,line in enumerate(para):
                ws,flags = written[line][2:4]
                for j in range(1,len(ws)):
                    if not flags[j] and len(ws[j-1])>=2 and "?" not in ws[j-1] and ws[j][0]!="?":
                        add("later-link" if pos else "first-link",(rows[line].key,"bare"+str(j)))
        for a,b in zip(para,para[1:]):
            ws,flags = written[a][2:4]
            if not any(flags):
                continue
            if "?" in (ws[0][0],ws[flags.index(True)][0],written[b][2][0][0]):
                continue
            x,y = rows[a].key,rows[b].key
            check(offsets(ref[x]),"upper marker")
            add("upper",(x,"first"),(y,"covered"))
    check([len(samples[n+"-link"]) for n in ("first","later")]==[5745,22908],"T777")
    their = upper.units(path)[0]
    check(len(their)==569 and [r["page"] for r in their]==[u[0][0][0] for u in samples["upper"]],"T772")
    for r,(lg,pg,segs) in zip(recs,seg.read(path),strict=True):
        k = r["key"]
        check((lg,pg,*seg.flags(segs)) == r["line"][:4], "T738 line")
        if len(segs)<2:
            continue
        # Unreadable outer pieces are merged by the original segment loader.
        cuts = [sum(map(len,segs[:j])) for j in range(1,len(segs))]
        check(set(cuts)<=set(offsets(ref[k])), "T738 cuts "+str(k))
        for j,s in enumerate(segs):
            if sum(bool(w) for w in s)<3:
                continue
            if j and s[0]:
                add("segment-first",(k,cuts[j-1]))
            if j<len(cuts) and s[-1]:
                add("segment-last",(k,cuts[j]))
    check([sum(lang[u[0][0]]==a for u in samples[t]) for t in ("segment-first","segment-last")
           for a in "AB"]==[197,160,407,176],"T738 units")
    import t418c_short_line_end as margin
    import t422b_stem_squeeze as squeeze
    layouts = margin.full_lines(path)
    for line,row in zip(layouts,rows,strict=True):
        k = row.key
        check(k[0]==line["page"],"margin keys")
        if not line["gap"]:
            add("plain-line",(k,"none"))
        if line["gap"] and not line["plast"]:
            target = Counter(r[1] for r in squeeze.held([line]))
            for i in range(target["k1m"]):
                add("margin",(k,"any"))
            t = line["toks"]
            cuts = dict(zip([j for j,(sep,_) in enumerate(t) if sep=="gap"],offsets(ref[k]),strict=True))
            found = [cuts[j+1] for j in range(2,len(t)-1) if j+1 in cuts and t[j][0] in (".",",")
                     and t[j][1] and t[j-1][1]]
            check(len(found)==target["k1s"],"stem targets")
            for cut in found:
                add("stem-space",(k,cut))
    C = clean.vlines(repo,"ZL")
    fit = {}
    for ix,line in enumerate(C):
        if not line["clean"] or line["ltype"] not in ("P0","P1"):
            continue
        k = line["page"],line["num"]
        if not line["gap"]:
            add("no-drawing",(k,"none"))
            continue
        flags = line["gapb"]
        cuts = [j for j,x in enumerate(flags) if x]
        check(len(cuts)==len(offsets(ref[k])), "clean offsets")
        if cuts:
            fit[ix] = k, cuts[0]
        for i,off in zip(cuts,offsets(ref[k])):
            if i < len(flags)-1:
                add("clean-after",(k,off))
            if i>1:
                add("clean-before",(k,off))
                if not flags[i-1]:
                    add("neighbor-pre",(k,off))
            if i+1<len(flags)-1 and not flags[i+1] and not flags[i+2]:
                add("neighbor-second",(k,off))
    for j,(k,n) in fit.items():
        nb = [fit[x][0] for x in (j-1,j+1) if x in fit and fit[x][0][0]==k[0]]
        if n>=2 and nb:
            add("fit",(k,"first"),*((p,"first") for p in nb))
    samples["neighbor"] = samples["neighbor-pre"]+samples["neighbor-second"]
    for name in ("junction","double","segment-first","segment-last","after-ch-sh","before-ch-sh","upper"):
        for a in "AB":
            samples[name+"-"+a] = [u for u in samples[name] if lang[u[0][0]]==a]
    for name in ("junction","double"):
        for label,group in (("hand",hand),("section",section)):
            for tag in sorted(set(group.values())):
                subset = [u for u in samples[name] if group[u[0][0]]==tag]
                if subset:
                    samples[name+"-"+label+"-"+tag] = subset
    check([len(samples["double-hand-"+s]) for s in "1235"]==[314,103,11,24],"hand cells")
    check([len(samples["double-section-"+s]) for s in "HBPC"]==[394,45,12,1],"section cells")
    return samples, frozen[False], {r["key"]:r["idx"] for r in recs}


def findings(S):
    old = {r["id"]: r for r in csv.DictReader(open(OUT.parent/"t763/finding_audit.csv"))}
    ledger = {r["id"]:r for r in csv.DictReader(open(here.parent/"findings.csv"))}
    check((len(ledger),len(old))==(883,852) and
          all(ledger[k]["result_file"]==v["result_file"] for k,v in old.items()),"snapshot")
    groups = defaultdict(list)

    def use(ids,names,role="input"):
        for idx in ids:
            for n in names.split():
                check(n in S and len(S[n]),"missing "+n)
                groups[f"F{idx:03}"].append((n,role))
    use([337,434], "junction junction-A junction-B")
    use([343,350,353,811,814], "double")
    use([350,353],"unsplit-words","control")
    use([387,398,399,400],"ordinary","screen")
    use([392],"inner","control")
    use([430],"ordinary")
    use([451,452],"plain-line","screen")
    use([868,870,871],"inner-ch-sh","control")
    use([869],"first-link later-link","input")
    use([361],"junction-B","screen")
    use([382,383,391],"after-form before-form")
    use([467],"before-form")
    use([389],"junction","screen")
    use([454,462,790,833,855],"junction","panel")
    use([478],"margin stem-space")
    use([494,495,497,500,501,502,503,504,505,506,508,512,515,517],"no-drawing","screen")
    use([496,498,513,516],"clean-after")
    use([498],"clean-before")
    use([507],"clean-after","screen")
    use([513],"neighbor neighbor-pre neighbor-second")
    use([514],"fit")
    use([518],"clean-before","screen")
    use([809],"junction "+" ".join(s for s in S if s.startswith("junction-hand-")))
    use([818],"marked double","reference")
    use([822],"mapped mapped-three")
    use([824]," ".join(s for s in S if s.startswith("double")))
    use([828],"segment-first-A segment-first-B segment-last-A segment-last-B")
    use([829],"double","control")
    use([840],"unsplit")
    use([864],"upper upper-A upper-B")
    use([870],"after-ch-sh after-ch-sh-A after-ch-sh-B")
    use([870],"before-ch-sh","secondary")
    use([871],"after-ch-sh","secondary")
    use([876],"numeric junction","reference")
    inv = []
    for key,f in ledger.items():
        task = f["task_id"]
        producers = old[key]["script_candidates"] if key in old else ""
        if not producers:
            producers = " ".join(sorted(p.stem for p in here.glob(task.lower()+"*.py")
                                        if re.match(task.lower()+r"(?!\d)", p.stem)))
        inv.append((key,task,producers," ".join(n+"/"+r for n,r in groups.get(key,[])),f["result_file"]))
    save("inventory","finding task producers samples result",inv)
    return [(key,ledger[key]["task_id"],role,n) for key in sorted(groups) for n,role in groups[key]]


def fmt(k):
    return f"{k[0]}.{k[1]}"


def usable(cuts, idx):
    # Apply the same frozen readable slots to either set of markers.
    chosen = {}
    for cut in cuts:
        for j,p in enumerate(idx):
            if p >= cut:
                if j:
                    chosen[j] = cut
                break
    return list(chosen.items())


def audit(repo,dl,fault):
    fixtures(fault)
    files = manifest.sources(dl)
    ref, _ = lines(files["3b"][0])
    S, frozen, idx = samples(ref,files["3b"][0],repo,dl,fault)
    for k in idx:
        check(usable(offsets(ref[k]),idx[k]) == frozen[k],"usable "+fmt(k))
    groups = findings(S)
    save("units","sample index requirements",[(s,j," ".join(fmt(k)+"/"+str(rule) for k,rule in u))
         for s in sorted(S) for j,u in enumerate(S[s],1)])
    summary, inventory, events, counts, pro, source_rows, marks = [],[],[],[],[],[],[]
    for src,(path,day,acq,url,sha) in files.items():
        rows, other = lines(path)
        c = Counter(m for rec in rows.values() for _,m,_ in rec[2])
        source_rows.append((src,path.name,day,acq,url,sha,len(rows),c[DASH],c["<~>"],sum(len(r[2]) for k,r in other)))
        for k,r in list(rows.items())+other:
            for i,m,g in r[2]:
                marks.append((src,fmt(k),r[0],m,i,g,len(r[1]),"inside" if 0<i<len(r[1]) else "edge"))
        stats = {"literal":Counter(),"both":Counter()}
        state, spacing, different = {}, set(), set()
        for k in sorted(set(ref)|set(rows)):
            a,b = ref.get(k),rows.get(k)
            cuts = lambda r:" ".join(f"{m}@{i}" for i,m,g in r[2]) if r else ""
            record = [src,fmt(k)]
            for r in (a,b):
                record += [r[0],len(r[1]),cuts(r)] if r else ["","",""]
            for mode in stats:
                x,y = offsets(a,mode),offsets(b,mode)
                counter = stats[mode]
                if not a or not b or not (c[DASH] if mode=="literal" else sum(c.values())):
                    why = "no-marks" if not (c[DASH] if mode=="literal" else sum(c.values())) else "source-only" if not a else "missing"
                    counter[why] += len(x) if a else len(y)
                    record.append(why)
                    continue
                aligned = align(x,y)
                for i,j,label in aligned:
                    counter[label]+=1
                    g = next((g for p,m,g in a[2] if p==i),None)
                    h = next((g for p,m,g in b[2] if p==j),None)
                    glyphs = "different" if a[3]!=b[3] else "same"
                    if label=="moved" and g!=h:
                        counter["shift"]+=1
                    if glyphs=="different" and label=="moved" and g==h:
                        counter["other"]+=1
                    if glyphs=="same" and label=="moved" and g==h:
                        counter["spacing"]+=1
                    events.append((src,mode,fmt(k),i,j,label,g,h,glyphs))
                record.append("same" if x==y else "changed")
                if mode=="literal":
                    st = sites(x,y)
                    def record_move(rule,i,j):
                        left = next(g for p,m,g in a[2] if p==i and m==DASH)
                        right = next(g for p,m,g in b[2] if p==j and m==DASH)
                        if left!=right:
                            different.add((k,rule))
                        elif a[3]==b[3]:
                            spacing.add((k,rule))
                    for i,j,label in aligned:
                        if label=="moved":
                            record_move(i,i,j)
                    if x and y and x[0]!=y[0]:
                        record_move("first",x[0],y[0])
                    for pos in range(1,len(a[1])+1):
                        st["bare"+str(pos)] = "lost" if pos in y else "same"
                    if k in idx:
                        first = [i for _,i in frozen[k]]
                        trial = [i for _,i in usable(y,idx[k])]
                        loader = sites(first,trial)
                        st["usable"] = loader["first"]
                        if first and trial and first[0]!=trial[0]:
                            record_move("usable",first[0],trial[0])
                        for pos in idx[k]:
                            st["clear"+str(pos)] = "lost" if pos in trial else "same"
                        st["unsplit"] = loader["none"]
                    state.update({(k,i):v for i,v in st.items()})
            inventory.append(record)
        for mode,counter in stats.items():
            row = [src,mode]+[counter[s] for s in "same moved lost extra spacing missing no-marks source-only shift other".split()]
            check(sum(row[2:5])+row[7]+row[8]==sum(len(offsets(r,mode)) for r in ref.values()),"conservation")
            summary.append(row)
        cache = {}
        for n in sorted(S):
            outcomes = Counter(outcome(u,state) for u in S[n])
            total = len(S[n])
            missing = outcomes["missing"]
            moved,lost = outcomes["moved"],outcomes["lost"]
            changes = moved+lost
            pure = sum(outcome(u,state)=="moved" and
                       all(site in spacing for site in u if state[site]=="moved") for u in S[n])
            drift = sum(outcome(u,state)=="moved" and any(site in different for site in u) for u in S[n])
            check(pure+drift<=moved and total==sum(outcomes.values()),"unit decomposition")
            ok = total-missing
            check(src!="3b" or not (changes or missing),"self "+n)
            statsrow = (total,ok,missing,outcomes["same"],moved,pure,drift,moved-pure-drift,lost,changes,
                        f"{changes/total:.6f}" if ok else "",f"{changes/ok:.6f}" if ok else "",
                        ("yes" if flag(changes,total) else "no") if ok else "coverage")
            cache[n]=statsrow
            pro.append((src,n,*statsrow))
        for key,task,role,n in groups:
            counts.append((key,task,role,src,n,*cache[n]))
    save("sources","edition file date acquired url sha256 P_lines dash tilde non_P_marks",source_rows)
    save("marks","edition locus type mark word_offset glyph_offset words position",marks)
    save("lines","edition locus ZL_type ZL_words ZL_marks type words marks literal both",inventory)
    save("alignment","edition scope locus ZL_word word status ZL_glyph glyph stream",events)
    save("summary","edition scope same moved lost extra same_glyph_cut missing no_marks source_only glyph_offset_changed same_offset_other_stream",summary)
    cols = "original comparable missing same moved spacing_only glyph_offset_changed same_offset_other_stream lost changed share comparable_share flag"
    save("samples","edition sample "+cols,pro)
    cols = "finding task role edition sample "+cols
    save("counts",cols,counts)
    save("flagged",cols,[r for r in counts if r[-1]=="yes"])
    print("Findings",len({r[0] for r in counts}),"flags",len({r[0] for r in counts if r[-1]=="yes"}))
    for row in summary:
        if row[1]=="literal":
            print(*row)


if __name__ == "__main__":
    audit(Path(args[1]),Path(args[4]),args[5] if len(args)>5 else "")
