"""Reconcile the two reader inventories by script and input path."""
import csv
import hashlib
import io
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PIN = "3c519b5f28068afdcb36954f7b6cd5395a0df2e5"
MARKS = ("<->", "<~>", ",", "<$>")
KEYS = ("readers", "any", "drawing_or_comma", "drawing", "comma", "nonzero")


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def indicators(paths):
    codes = {code for code, moved in paths}
    drawing = any("j" in c[:2] for c in codes)
    comma = any(c[2]=="j" for c in codes)
    return (bool(codes), any("j" in c for c in codes), drawing or comma,
            drawing, comma, any(moved for code, moved in paths))


def totals(readers):
    return tuple(sum(values) for values in zip(*(indicators(v) for v in readers.values())))


def fixture(mutate):
    probe="ab<->cd.ef<~>gh.ij,kl.mn<$>op"
    for name,(_,codes) in ADDITIONS.items():
        for code in codes.split():
            require(count_fields(name,probe,code)==8-code.count("j"),name+" fixture")
    require(count_fields("t960_recount",probe,"jjsj")==5,"drawing option")
    require(count_fields("t960_recount",probe,"ssjj")==6,"comma option")
    toy = {"both":[("sjss",True),("ssjs",False),("sjss",True)],
           "terminal":[("sssj",False)], "drop":[("dddd",False)], "absent":[]}
    if mutate:
        toy["both"][1] = ("ssds",False)
    require(totals(toy)==(3,2,1,1,1,1),"union of reader paths")
    require(indicators([("jsss",False)])==(1,1,1,1,0,0),"drawing")
    require(indicators([("ssds",False)])==(1,0,0,0,0,0),"discard")




# Parser span, invoking or qualifying spans, decision.
NOTES = """
chant_match|28-39|t883_early.py:14-18,82-101 t043_tallies.py:31|The replay executes the tallies helper on paragraph text.
fold|26-43|t926_probe.py:148-149 t883_later.py:82-84|Both callers invoke the paragraph reader.
repeat_screen|66-79|t883_early.py:14,27-35,82-101|The retained prefix builds words by layout.
t072_uncertain|23-31|t883_early.py:14,82-101|The replay splits commas before forming pairs and words.
t086_087_line_shape|12-23|t883_early.py:15,82-101|The replay yields word lists with line starts.
t088_labels|12-16|t883_early.py:15,82-101|Label words only. No tilde break reaches this frame.
t127_129_092|32-45|t883_early.py:15,36-37,82-101|The retained paragraph call splits words.
t201_205|163-173|t883_early.py:16,42-44,82-101|The replay keeps the fixed layout reader.
t338_339|18-38|t821_small.sh:18-19 t883_early.py:16,48-58,82-101|The flag reader isolates gaps and commas.
t414_load|20-33,44-71|t972_run.sh:13 t414_p12.py:8,125-128|The default variant list explicitly installs ZL-join and the split reading.
t418c_short_line_end|33-56|t802_audit.py:20,197-201|The audit invokes full_lines and extracts gap positions.
t434_load|17-38|t802_audit.py:18,185-194 t883_later.py:54-57|The callers use the all-locus word reader.
t621_forms|17-35,87-92|t883_early.py:17,59-61,82-101|The replay reads rare and ordinary tokens.
t729_marks|8-23,26-40|t821_small.sh:21-22|The shell replay counts paragraph words in paired records.
t732_transfer|33-63|t821_small.sh:23-28|The replay builds locus tokens and indices.
t742_pairs|52-89,146-148|t811_mapcheck.py:16,68-83|The alignment reads ZL as well as the served text.
t762_rerun|53-82,85-94|t883_later.py:70-75|The check calls both returned readers.
t793_gaps|15,32-46|t866_gate.py:106-108,189-206|The executed parse separates both drawing marks. The audit replays expressions for samples, without running that reader.
t093_094_145_146_148|62-68|t904_core.py:29-38 t193_200.py:13|The imported label_words function belongs to T093.
t726_labels|35-51,92-94,163-164|t883_later.py:109-115 t904_repaired.py:103-115|The first-class function builds a word list before selecting a glyph. Use the label frame.
t788_forms|42-50|t930_forms.py:17,88|The GC loader splits commas. Use the audit files for its boundary rule.
t802_audit|136-139,153-156||Both eligibility scans tokenize, even though they return locus IDs.
t895_lags|15-23,26-28|t895_run.py:15 t865_alternation.py:38-40|Explicit comma removal precedes delegated parsing.
t968_compare|218-230,235,260||The f115r comparison sets drop_comma and counts the unsplit field.
t763_units|43-51,121-125||The index path strips the arrow that the paragraph path isolates.
t807_findings|57-61||Only one branch protects the arrow before removing tags.
t808_order|141-149||Readability strips the arrow. Length splits it.
t857_recount|28-44,118||V3 removes commas. V4 joins arrows. The combined V4V7V8 path also spaces tilde.
t815_gate|1-3,38-56|t866_gate.py:17-21|Keep the original exclusion. Count only the transcription path for sensitivity.
t957_examples|9-15,29-30||The only call leaves the comma switch at its split default.
t960_recount|10-13,16-37,41-54|t960_sens.py:6,10-26|The sensitivity caller explicitly changes both gap and comma settings in separate arms.
t855_recount|20-29,109||comma_keep rejects the unsplit field inside clean. Record a drop on that path.
t924_recount|30,39-47,77-82||V3 returns one comma-bearing field from words. The caller drops that field later.
t914_recount|32-59,91-96|t760_heads.py:32-35|Prefix inspection after stripping leading marks never produces word fields. Exclude.
t760_heads|32-35||Splitting precedes first-word selection. The tilde changes the list only.
t451_label_names|20-21,50-61,166-177|t866_gate.py:173-175|The actual in-range call requests Lz with default comma fusion. Native types and split option are separate.
t790_phrase|9,14-27|t883_later.py:164-168|Adapt the probe to reach the page floor. Keep the floor on real pages.
t1003_recount|31-46,232-238||Empty settings split both drawings. The join setting removes both.
t384_ring_junction|16-35,79|t999_run.sh:8-11,18-20|Word splitting precedes pairing by edge glyphs. The runner invokes both transcriptions.
t456_replicate|13-22|t883_later.py:76-81|The replay takes paragraph word lists from loci.
t638_marks|41-64|t883_later.py:102-108|The replay parses words and checks them against the loader in addition to measuring width.
t754_join|35-47,51-75,223-232|t883_later.py:122-136 t734_joined.py:48-51 t711_gaps.py:25-35|The expanded replay calls original and all. Only all merges comma pieces.
t779_lead|56-82,91-115,119-121,429-433|t883_later.py:146-153|The replay tokenizes labels and ring text plus untagged paragraphs. No A/B paragraph tilde reaches either path.
""".strip()


def evidence():
    notes = {}
    for line in NOTES.splitlines():
        name, spans, also, reason = line.split("|")
        notes[name] = (f"{name}.py:{spans} {also}".rstrip(), reason)
    return notes


def git_text(rev, path):
    return subprocess.check_output(["git", "show", rev+":"+path], cwd=ROOT, text=True)


def audit_rows(name):
    return list(csv.DictReader(io.StringIO(git_text(PIN, "results/t1451/"+name+".csv"))))


def check_sources(notes, later):
    lengths = {}
    for name,(refs,reason) in notes.items():
        rev = "0c2b0cd8" if name in later else "27b5db70"
        for part in refs.split():
            file, spans = part.split(":")
            if (rev,file) not in lengths:
                lengths[rev,file] = len(git_text(rev,"scripts/"+file).splitlines())
            for span in spans.split(","):
                a, b = int(span.split("-")[0]), int(span.split("-")[-1])
                require(1<=a<=b<=lengths[rev,file],part)


DIGESTS = {
    "ZL3b":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
CELLS = tuple(text+"-"+lang for text in DIGESTS for lang in "AB")
ADDITIONS = {
    "t384_ring_junction": ("all", "sjsj"),
    "t456_replicate": ("P", "sjsj"),
    "t638_marks": ("P", "sjsj"),
    "t754_join": ("P", "sjsj sjjj"),
    "t779_lead": ("LRC", "sjsj"),
}


def inputs(data,extended=False):
    rows = []
    for text,sha in DIGESTS.items():
        raw = (data/"ivtff"/(text+"-n.txt")).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==sha,text)
        langs = {}
        for s in raw.decode().splitlines():
            h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])",s)
            if h:
                langs[h[1]]=h[2]
            pattern = (r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&/!]?(P\w*)>\s*(.*)" if extended
                       else r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?([A-Z]\w?)>\s*(.*)")
            m = re.match(pattern,s)
            if m and m[1] in langs:
                rows.append((text+"-"+langs[m[1]],m[3],m[4]))
    return rows


def count_fields(name,raw,code):
    if name=="t960_recount":
        if code[0]=="s":
            raw=raw.replace("<->",".").replace("<~>",".")
        text=re.sub(r"<[^>]*>","",raw)
        for turn in range(4):
            text=re.sub(r"\[([^\[\]:]*):[^\[\]]*\]",r"\1",text)
            if turn<3:
                text=re.sub(r"\{([^{}]*)\}",r"\1",text)
        return sum(bool(w) for w in re.split(r"[.,]" if code[2]=="s" else r"\.",text))
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]",r"\1",raw)
    if name=="t754_join":
        text = text.replace("<->","\x01")
    else:
        text = text.replace("<->","." if code[0]=="s" else "")
    if code[1]=="s":
        text = text.replace("<~>",".")
    text = re.sub(r"\{([^}]*)\}",r"\1",re.sub(r"<[^>]*>","",text))
    if name=="t754_join":
        # A merged group survives only when every component is readable.
        return sum(all(re.fullmatch("[a-z]+",w) for w in group.split(","))
                   for group in re.split("[.\x01]" if code[2]=="j" else "[.,\x01]",text))
    if name=="t451_label_names":
        text=text.strip()
        if not re.fullmatch("[a-z.,]+",text) or not re.search("[a-z]",text):
            return 0
    words = text.replace(",", "." if code[2]=="s" else "").split(".")
    if name in ("t451_label_names","t779_lead","t760_heads"):
        return sum(bool(w) for w in words)
    return sum(bool(re.fullmatch("[a-z]+",w)) for w in words)


def net(rows,name,frame,code):
    change = dict.fromkeys(CELLS,0)
    for cell,kind,raw in rows:
        if frame!="all" and not (kind in frame if isinstance(frame,tuple) else kind[0] in frame):
            continue
        if not any(c=="j" and m in raw for c,m in zip(code,MARKS[:3])):
            continue
        change[cell] += count_fields(name,raw,"sssj")-count_fields(name,raw,code)
    return tuple(change.values())


def table_paths(rows):
    out = defaultdict(list)
    for r in rows:
        name = r["script"].split("#")[0]
        code = "".join(r[k][0] for k in ("arrow","tilde","comma","para_end"))
        out[name].append((code,bool(int(r["nonzero"]))))
    return dict(out)


def original():
    paths, cites, later, shared = defaultdict(list),defaultdict(list),set(),set()
    with (ROOT/"results/t1017/combined.csv").open() as f:
        for r in csv.DictReader(f):
            name = Path(r["script"]).stem
            paths[name].append((r["code"],any(int(r[k]) for k in CELLS)))
            cites[name].append(r["file:line"])
            if r["snapshot"]=="later":
                later.add(name)
            if r["snapshot"]=="shared":
                shared.add(name)
    return dict(paths),cites,later,shared


def marks(paths):
    if not paths:
        return ("absent",)*4
    labels = dict(j="join",s="space",d="drop")
    return tuple("+".join(sorted({labels[code[j]] for code,nz in paths})) for j in range(4))


def combined_rows(old,blind,post,comparison):
    # Preserve the archived comparison even where its agreement flag tests only join status.
    archived = defaultdict(dict)
    for row in comparison:
        name = row["script"]
        archived[name][row["mark"]] = row
    require(set(archived)==set(old)|set(blind)|set(post),"reader universe")
    for name,by_mark in archived.items():
        for label,paths in (("blind",blind),("t1017",old)):
            require(tuple(by_mark[m][label] for m in MARKS)==marks(paths.get(name,[])),
                    f"{name} {label} classification")
    return archived


def reviewed(rows):
    paths = defaultdict(list)
    for r in rows:
        name = r["script"].split("#")[0]
        option = r["config"]
        if name=="t815_gate" or (name in ("t957_examples","t960_recount") and option.startswith("option")):
            continue
        code = "".join(r[k][0] for k in ("arrow","tilde","comma","para_end"))
        if name=="t855_recount" and option=="option comma_keep":
            code="sjdj"
        nz = bool(int(r["nonzero"]))
        if name=="t451_label_names":
            nz=False
        if name=="t760_heads":
            nz=True
        paths[name].append((code,nz))
    return dict(paths)


def changes(rows,old,review,blind,extended):
    corrected = dict(old)
    for name in set(review)-set(old)-{"t914_recount"}:
        corrected[name]=review[name]
    corrected["t855_recount"] = old["t855_recount"]+[("sjdj",True)]
    corrected["t857_recount"] = old["t857_recount"]+[("jssj",True)]
    corrected["t1003_recount"] = old["t1003_recount"]+[("sssj",False)]
    detail = {}
    for name, (frame,codes) in {**ADDITIONS,"t960_recount":("P","sssj jjsj ssjj")}.items():
        corrected[name]=[]
        parts=[]
        for code in codes.split():
            delta=net(extended if name=="t960_recount" else rows,name,frame,code)
            parts.append(code+" "+" ".join(map(str,delta)))
            corrected[name].append((code,any(delta)))
        detail[name]=" / ".join(parts)
    require(set(corrected["t960_recount"])==set(blind["t960_recount"]),"active settings")
    for name,frame,code in (("t451_label_names",("Lz",),"jjjj"),("t760_heads","P","sjsj")):
        delta=net(rows,name,frame,code)
        require(any(delta)==indicators(corrected[name])[-1],name)
        detail[name]=code+" "+" ".join(map(str,delta))
    return corrected,detail


def variants(rows,primary,old,blind,review,whole,shared):
    def omit(*names):
        return {k:v for k,v in primary.items() if k not in names}

    def change(**updates):
        return {**primary,**updates}

    yield "primary",primary
    yield "comparison_only",omit(*ADDITIONS)
    yield "original_shared_list",omit(*(primary.keys()-old.keys()))
    yield "range_only",omit(*shared)
    yield "include_unset",change(t957_examples=blind["t957_examples"])
    yield "before_filter",change(t855_recount=blind["t855_recount"])
    yield "after_filter",change(t924_recount=[("sssj",False),("ssdj",False)])
    yield "include_prefix",change(t914_recount=review["t914_recount"])
    yield "exclude_first_word",omit("t760_heads")
    yield "selected_net",change(t760_heads=[("sjsj",False)])
    native=("Lp","Lf","Ls")
    yield "native_labels",change(t451_label_names=[
        (c,any(net(rows,"t451_label_names",native,c))) for c in ("jjjj","jjsj")])
    yield "include_excluded",change(t815_gate=blind["t815_gate"])
    # Hold the separately tested first-word and caller choices fixed.
    alternative=dict(primary)
    for k in primary.keys() & whole.keys():
        if k not in ("t451_label_names","t760_heads","t957_examples"):
            nz = indicators(whole[k])[-1]
            alternative[k]=[(c,nz and "j" in c) for c,_ in primary[k]]
    yield "whole_cells",alternative
    yield "whole_native", {**alternative, "t451_label_names":whole["t451_label_names"],
                          "t760_heads":whole["t760_heads"]}
    yield "literal_unseen",change(t790_phrase=[])
    yield "literal_keep_reader",change(t790_phrase=[("dddd",True)])


def describe(paths):
    return " ".join(sorted({c for c,n in paths})) or "absent"


def save(path,rows):
    with path.open("w",newline="") as f:
        w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def run(data):
    rows=inputs(data)
    old,cites,later,shared=original()
    before,after=audit_rows("census"),audit_rows("census_post")
    blind,post=table_paths(before),table_paths(after)
    whole=table_paths(before+after)
    review=reviewed(before+after)
    archived=combined_rows(old,blind,post,audit_rows("compare"))
    for name,paths in review.items():
        require(marks(paths)==tuple(archived[name][m]["ruled"] for m in MARKS),"ruled "+name)
    extended=inputs(data,True)
    primary,detail=changes(rows,old,review,blind,extended)
    shared.update(primary.keys()-old.keys())
    notes=evidence()
    check_sources(notes,later)
    checks,reconciled=[],[]
    fixtures = list(csv.DictReader(io.StringIO(git_text("27b5db70","results/t866/fixtures.csv"))))
    for name in ADDITIONS:
        require(any(r["module"]==name and r["dash"]=="split" and r["tilde"]=="join"
                    for r in fixtures),"drawing fixture "+name)
    for task in (456,638,754,779):
        require(len(git_text("27b5db70",f"results/t883/t{task}_paired.csv").splitlines())>1,
                f"missing paired output {task}")

    def check(scope,basis,name,target,actual,tol=0,deciding=False):
        ok = abs(target-actual)<=tol if isinstance(target,int) else target==actual
        checks.append(dict(scope=scope,basis=basis,name=name,target=target,recount=actual,
                           tolerance=tol,deciding=int(deciding),**{"pass":int(ok)}))

    for name in sorted(archived.keys()|primary.keys()):
        scope="later" if name in later else "filing"
        record=dict(script=name+".py",scope=scope,origin="shared" if name in shared else "range")
        for label,files in (("t1017",old),("blind",blind),("post",post),("ruled",review),("corrected",primary)):
            paths=files.get(name,[])
            record[label]=describe(paths)
            record[label+"_net"]=int(indicators(paths)[-1]) if paths else ""
        refs,reason=notes.get(name,(" ".join(sorted(set(cites[name]))),"Retain matching classification."))
        require(refs,name+" source")
        decisions=marks(primary.get(name,[]))
        disputed=[]
        for i,mark in enumerate(MARKS):
            row=archived.get(name,{}).get(mark,{})
            originals=[row.get(label,"absent") for label in ("t1017","blind","ruled")]
            if len(set(originals+[decisions[i]]))>1:
                disputed.append(mark)
                for label,target in zip(("t1017","blind","ruled"),originals):
                    check(scope,label,name+" "+mark,target,decisions[i])
        if len({record[label+"_net"] for label in ("t1017","blind","ruled","corrected")})>1:
            disputed.append("net")
            for label in ("t1017","blind","ruled"):
                check(scope,label,name+" net","absent"
                      if record[label+"_net"]=="" else str(record[label+"_net"]),
                      str(record["corrected_net"]) if record["corrected_net"]!="" else "absent")
        if record["ruled"]!=record["corrected"]:
            check(scope,"ruled_paths",name,record["ruled"],record["corrected"])
        if disputed:
            require(name in notes,"unreviewed "+name)
        record.update(disputed=" ".join(disputed),source=refs,ruling=reason,
                      measured_net_cells=detail.get(name,""))
        reconciled.append(record)

    native=net(rows,"t451_label_names",("Lp","Lf","Ls"),"jjjj")
    for cell,value in zip(CELLS,native):
        check("filing","native_vs_Lz",cell+" t451 net",0,value)
    for r in audit_rows("cells"):
        if r["script"]!="t960_recount":
            continue
        code={"default":"sssj","option gap join":"jjsj","option no comma split":"ssjj"}[r["config"]]
        cell=r["cell"].replace("_","-")
        delta=net(extended,"t960_recount","P",code)[CELLS.index(cell)]
        check("later","whole_vs_called",cell+" t960 "+code,int(r["net"]),delta)
    targets={"filing":(120,119,86,77,22,78),"full":(124,123,87,77,23,79)}
    original_counts={"filing":(101,100,69,60,21,62),"full":(105,104,70,60,22,63)}
    for scope in targets:
        def count(files):
            return totals({k:v for k,v in files.items() if scope=="full" or k not in later})
        require(count(old)==original_counts[scope],"original "+scope)
        require(count(review)==targets[scope],"review "+scope)
        for label,files in variants(rows,primary,old,blind,review,whole,shared):
            values=count(files)
            print(scope,label,*values)
            for k,target,got,orig in zip(KEYS,targets[scope],values,original_counts[scope]):
                check(scope,label,k,target,got,2,scope=="filing" and label=="primary")
                if label=="primary":
                    check(scope,"change_from_t1017",k,orig,got)
    output=ROOT/"results/t1473"
    save(output/"reconciled.csv",reconciled)
    save(output/"checks.csv",checks)
    failed=[r["name"] for r in checks if r["deciding"] and not r["pass"]]
    print("refuted" if failed else "supported",failed)


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        fixture(sys.argv[1]=="--mutate")
    else:
        require(len(sys.argv)==2,"Supply DATA")
        run(Path(sys.argv[1]))
