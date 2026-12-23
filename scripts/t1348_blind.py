"""Raw locus inventory and independent application of the published bars."""
from collections import Counter
from pathlib import Path
import argparse
import csv
import hashlib
import re

ROOT = Path(__file__).resolve().parents[1]
LOC = re.compile(r"<(f\d+[rv]\d*)\.(\d+[a-z]?),([@+*=~&]?)([A-Z]\w?)>\s*(.*)")


def save(out, name, header, rows):
    with (out / (name+".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


def require(ok, msg):
    if not ok:
        raise SystemExit(msg)


def cli(run, check):
    p = argparse.ArgumentParser()
    p.add_argument("--verify", action="store_true")
    p.add_argument("--mutate", action="store_true")
    p.add_argument("paths", nargs="*", type=Path)
    a = p.parse_args()
    check(a.mutate)
    if a.verify:
        print("fixtures passed")
    elif len(a.paths)==2:
        run(*a.paths)
    else:
        p.error("supply DATA/ivtff and output directory")


def raw(text):
    t = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    t = re.sub(r"<[^>]*>|[{}]", "", t.replace("<->","."))
    return [s for s in re.split("[.,]", t) if s]


def table():
    for n, s in enumerate((ROOT/"results/t646/table.md").read_text().splitlines(),1):
        if 3 <= n <= 46:
            row, claim, zl, gc, bar, call = [x.strip() for x in s.strip("|").split("|")]
            if row not in ("4a","11a"):
                yield row, gc, call


def numbers(s):
    return [float(x) for x in re.findall(r"[+-]?(?:\d*\.\d+|\d+)",s.replace("Q3","Q").replace("E_03","E").replace("0.909-0.", "0.909 0."))]


def passes(k, s):
    v = numbers(s)
    if k=="1a": return min(v[0]-v[1],v[2]-v[3]) >= .30
    if k=="1b": return min(v)>=1
    if k=="1c": return min(v)>=.05
    if k in ("1d","1h","1i","3b"): return None
    if k=="1e": return v[0]>=3 and v[1]>=.5
    if k in ("1f","1g"): return v[0]==v[1]
    if k=="2a": return min(v)>=4
    if k in ("2b","4c"): return max(v[1::2])<=-4
    if k=="3a": return all(x>=3 and x>y for x,y in zip(v[::2],v[1::2]))
    if k in ("4b","5a"): return v[0]<3
    if k in ("4d","4e"): return v[0]<2
    if k=="4f": return v[1]<=0<=v[2]
    if k=="6a": return v[0]>=.05 and v[1]>=4 and v[2]<v[0]/2
    if k=="6b": return v[2]<v[3]
    if k=="7a": return s.count("word-like")==2
    if k=="7b": return "agreement-like" not in s
    if k=="7c": return v[0]<v[1] and v[2]<v[3]
    if k in ("8a","8b"): return v[0]>=.02 and v[1]>=5 and (k=="8a" or v[3]>=3)
    if k=="8c": return all(x<5 or y>=.01 for x,y in zip(v[::2],v[1::2]))
    if k in ("9a","9b","9c"): return v[0]>=5
    if k in ("9d","9e"): return (v[0]>=5 and v[1]>1)==(k=="9d")
    if k=="10a": return min(v[:2])>v[2]
    if k=="10b": return max(v[:2])<=v[2]
    if k=="10c": return v[1]<=v[0]<=v[2]
    if k=="11b": return v[1]>v[3]
    if k.startswith("11"): return v[2]<v[-1]
    if k=="L1": return max(v)<50
    if k=="L5": return v[0]<=v[1] and v[2]<=v[3]
    raise ValueError(k)


def verify(mutate):
    require(raw("<%>a,[b:x].{c}<$>")==["a","b","c"],"tokens")
    require(LOC.match("<f1r.1,@P0> a").groups()==("f1r","1","@","P0","a"),"header")
    require(passes("2b","0.6 (z -4.1) / 0.4 (z -5)"),"two languages")
    require(passes("7b","0.1 agreement-like / 0.03 undecided") is False,"ending class")
    require(passes("9b","z 4.96")==mutate,"unrounded threshold")


def run(dl,out):
    out.mkdir(parents=True,exist_ok=False)
    files, gaps, rows = [], set(), []
    for name in ("ZL3b","IT2a","GC2a"):
        f=dl/(name+"-n.txt")
        data=f.read_bytes()
        files.append((f.name,hashlib.sha256(data).hexdigest()))
        lines=data.decode().splitlines()
        if name!="GC2a":
            gaps.update(m.groups()[:2] for x in lines if "<->" in x and (m:=LOC.match(x)))
    pages={}
    for i,s in enumerate(lines,1):
        header=re.match(r"<(f\d+[rv]\d*)>",s)
        if header:
            pages[header[1]]=dict(re.findall(r"\$(\w)=(\w+)",s))
        loc=LOC.match(s)
        if not loc:
            continue
        page,num,marker,kind,body=loc.groups()
        words=raw(body)
        rows.append((i,page,num,pages.get(page,{}).get("L",""),marker,kind,
                     int((page,num) in gaps),int(marker=="@" or "<%>" in body),int("<$>" in body),
                     len(words),sum("?" in w or "*" in w for w in words),
                     int(bool(words and words[-1].endswith(("p","Q","P"))))))
    save(out,"inputs","file sha256",files)
    save(out,"loci","source page locus language marker type gap start end raw_tokens doubtful terminal_m_candidate",rows)
    calls=[]
    for k,s,_ in table():
        value=passes(k,s)
        flag="unresolved" if value is None else "pass" if value else "miss"
        if k=="6a" and numbers(s)[2]==numbers(s)[0]/2:
            flag="rounding boundary"
        calls.append((k,s,flag,"adapter unresolved"))
    save(out,"printed","row printed_gc bar raw_status",calls)
    print(len(rows), Counter(v[2] for v in calls))


if __name__=="__main__":
    cli(run,verify)
