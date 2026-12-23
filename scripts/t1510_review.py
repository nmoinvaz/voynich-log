"""Reviewed recount. Use the independent exchange engine on all families."""
import csv
import random
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1510_blind import READINGS, macer, save, test, units


def parse(lines):
    meta,rows = {},{}
    for line in lines:
        header,_,body = line.partition(">")
        if re.fullmatch(r"<f\w+",header):
            meta[header[1:]] = dict(re.findall(r"\$(\w)=(\w+)",body))
            rows[header[1:]] = []
        m = re.match(r"<(f\w+)\.\d+,[@+*=&~/!]P\w",header)
        if m:
            s = re.sub("<![^>]*>","",body)
            s = re.sub("<[~-]>",".",s)
            s = re.sub("<[^>]*>","",s)
            s = re.sub(r"\[([^:\]]*):[^\]]*\]",r"\1",s)
            s = re.sub(r"[{}'\s]","",s)
            rows[m[1]].append(("<%>" in body,list(filter(bool,re.split("[.,]",s)))))
    return meta,rows


def groups(data,tag):
    meta,rows = parse((data/"ivtff"/(tag+"-n.txt")).read_text().splitlines())
    a,b = [],[]
    for name,page in units(rows).items():
        if meta[name].get("L")=="A":
            (a if meta[name].get("I")=="H" else b).append(page)
    return a,b,(tag,len(rows),sum(bool(v) for v in rows.values()),sum(map(len,rows.values())),len(a),len(b))


def plant(pages,key):
    rng = random.Random(key)
    chosen = sorted(rng.sample([i for i,p in enumerate(pages) if p],round(.3*len(pages))))
    target = rng.uniform(.2,.9)
    copy = list(pages)
    actual = []
    for i in chosen:
        page = pages[i].copy()
        h = min((y for y,_ in page),key=lambda y:abs(y-target))
        j = rng.choice([j for j,(y,_) in enumerate(page) if y==h])
        page[j] = (h,"PLANT")
        copy[i] = page
        actual.append(h)
    return copy,target,len(set(actual))


def greek(path):
    body = ET.parse(path).find(".//{*}body")
    def chapter(e):
        return e.tag.endswith("}div") and e.get("subtype")=="chapter"
    chapters = list(filter(chapter,body.iter()))
    for parent in list(body.iter()):
        for child in list(parent):
            if chapter(child) or child.tag.split("}")[-1] in ("head","note"):
                pos = list(parent).index(child)
                if pos:
                    prev = parent[pos-1]
                    prev.tail = (prev.tail or "")+(child.tail or "")
                else:
                    parent.text = (parent.text or "")+(child.tail or "")
                parent.remove(child)
    rows = {}
    for i,c in enumerate(chapters):
        ws = re.findall(r"[^\W\d_]+","".join(c.itertext()).lower())
        rows[i] = [(j==0,ws[j:j+10]) for j in range(0,len(ws),10)]
    return list(units(rows).values())


def write_test(out,name,pages,key):
    rows = test(pages,key)
    table = [("units","word","pages","occurrences","variance","hits","p","p_bh")]
    for w,n,k,s,h,p,q,m in rows:
        table.append((len(pages),w,n,k,f"{s:.6f}",h,f"{p:.6f}",f"{q:.12f}"))
    save(out/(name+".csv"),table)
    print(name,len(pages),len(rows),sum(r[-2]<.01 for r in rows),flush=True)


def controls(data,latin,out,tag):
    a,_,counts = groups(data,tag)
    save(out/(tag+".csv"),[("reading","headers","with_P","lines","herbal","other"),counts])
    table = [("plant","height","pages","types","plant_pages","hits","p_bh","found")]
    levels = [("plant","actual_heights")]
    for i in range(20):
        key = f"1282:{tag}:plant:{i}"
        pages,h,distinct = plant(a,key)
        w,n,k,s,hits,p,q,m = next(r for r in test(pages,key) if r[0]=="PLANT")
        table.append((i,f"{h:.4f}",len(a),m,n,hits,f"{q:.6f}",int(q<.01)))
        levels.append((i,distinct))
        if i%5==0:
            print(counts,table[-1],flush=True)
    save(out/f"controls_plant_{tag}.csv",table)
    save(out/f"levels_{tag}.csv",levels)
    if tag=="ZL3b":
        write_test(out,"controls_macer",list(units(macer(latin)).values()),"1282:latin:macer")
    else:
        write_test(out,"controls_dioscorides",greek(data/"dioscorides/dioscorides.xml"),"1282:greek:dioscorides")


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def score(data,out,tag):
    for name in READINGS:
        rows = read(out/f"controls_plant_{name}.csv")
        assert len(rows)==20 and sum(int(r["found"]) for r in rows)>=16
    assert any(float(r["p_bh"])<.01 for r in read(out/"controls_macer.csv"))
    herbal,other,_ = groups(data,tag)
    write_test(out,"herbal_"+tag,herbal,"1282:"+tag+":herbal")
    write_test(out,"exploratory_other_"+tag,other,"1282:"+tag+":other")
    table = [("draw","pool","pages","types","templates")]
    for i in range(200):
        key = f"1282:{tag}:draw:{i}"
        rng = random.Random(key)
        sample = [rng.choice(other) for _ in herbal]
        rows = test(sample,key)
        table.append((i,len(other),len(sample),len(rows),sum(r[-2]<.01 for r in rows)))
        if i%10==0:
            print(tag,table[-1],flush=True)
    save(out/f"draws_{tag}.csv",table)


if __name__=="__main__":
    if sys.argv[1:] in (["--verify"],["--mutate"]):
        meta,pages = parse(["<f1r>","<f1r.1,@P0> <%> a b.{i},[x:y].?","<f2r>"])
        assert len(pages)==2 and pages["f1r"]==[(True,["ab","i","x","?"])]
        pages,h,k = plant([[(.5,"a")]]*10,"toy")
        assert sum(row[0][1]=="PLANT" for row in pages)==(4 if sys.argv[1]=="--mutate" else 3)
    else:
        data,latin,out = map(Path,sys.argv[1:4])
        out.mkdir(exist_ok=True)
        stage,tag = sys.argv[4:]
        assert tag in READINGS
        if stage=="controls":
            controls(data,latin,out,tag)
        elif stage=="greek":
            write_test(out,"controls_dioscorides",greek(data/"dioscorides/dioscorides.xml"),"1282:greek:dioscorides")
        elif stage=="score":
            score(data,out,tag)
        else:
            raise ValueError(stage)
