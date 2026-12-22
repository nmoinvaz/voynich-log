"""Align files by physical row and compare the original ordered producer streams."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import StringIO
from pathlib import Path
import csv
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import t707_position as pos
import t385_common as reader

ROOT = HERE.parent/"results"
OUT = ROOT/"t927"
LOC = re.compile(r"^<(f\w+)\.([^,>]+),([^>]*)>")
P = re.compile(r"^<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
LANG = re.compile(r"^<(f\d+[rv]\d?)>\s.*\$L=([AB])")
NAMES = ("ZL3b","IT2a")


def require(ok, why):
    if not ok:
        raise ValueError(why)


def save(name, header, rows):
    stream = StringIO()
    w = csv.writer(stream,lineterminator="\n")
    w.writerow(header.split())
    w.writerows(rows)
    data = stream.getvalue().encode()
    path = OUT/(name+".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes()==data, "replay "+name)
    else:
        path.write_bytes(data)


def records(raw):
    out = {}
    for i,line in enumerate(raw,1):
        m = LOC.match(line)
        if not m:
            require(not re.match(r"^<f[^>]*\.",line),"unparsed locus "+str(i))
            continue
        family = re.search("[A-Z]",m[3])
        require(family is not None,"unclassified locator "+str(i))
        out[i] = (m[1],family[0],m[0][1:-1])
    return out


def retained(raw):
    languages = {}
    for i,line in enumerate(raw,1):
        h = LANG.match(line)
        if h:
            languages[h[1]] = h[2]
            continue
        m = P.match(line)
        if not m:
            continue
        words = [reader.vx.glyphs(w) for w in reader._clean(m[4]).split(".") if re.fullmatch("[a-z]+",w)]
        if words:
            start = m[3]=="@" or "<%>" in m[4]
            yield i,(languages.get(m[1]),m[1],words,start,"<$>" in m[4])


def between(loci,a,b):
    require(a<b and loci[a][0]==loci[b][0] and loci[a][1]==loci[b][1]=="P","endpoint order")
    return [(i,*loci[i]) for i in range(a+1,b) if i in loci]


def check_order(got,expected):
    require(got==expected,"ordered opener stream")


def fixture():
    lines = ['<f1r> <! $L=A>', '<f1r.1,@P0> da', '# <f1r.9,+L0> ignored',
             '<f1r.1,@P0> yo<!comment>', '<f1r.2,+L0> x','<f1r.3,+P0> oa',
             '<f1r.4,+P0> ???','<f1r.5,+P0> sa','<f1r.6,/L0> x',
             '<f1r.7,=R1> x','<f1r.8,+C0> x','<f1r.9,+X0> x',
             '<f1r.10,+P0> ???','<f1r.11,+P0> qo']
    loc = records(lines)
    kept = list(retained(lines))
    ids = [i for i,_ in kept]
    require(ids==[2,4,6,8,14] and loc[2]==loc[4] and len(loc)==12,"duplicate or comments")
    initial = "".join(pos.screen.classify(row[2][0][0]) for _,row in kept)
    swapped = initial[1]+initial[0]+initial[2:]
    check_order(swapped if "--mutate=order" in sys.argv else initial,"dyosq")
    try:
        check_order(swapped,"dyosq")
    except ValueError as e:
        require(str(e)=="ordered opener stream","wrong mutation")
    else:
        raise ValueError("accepted reversal")
    rows = []
    for a,b,expected in zip(ids[:-1],ids[1:],["","L","P","LRCXP"],strict=True):
        kinds = "".join(r[2] for r in between(loc,a,b))
        require(kinds==expected,"intervening records")
        rows.append((a,b,kinds))
    save("fixtures","upper lower kinds",rows)


def align(path,raw):
    rows = list(retained(raw))
    require([r for _,r in rows]==pos.lines_from(path),"retained rows")
    hdr = pos.headers(path)
    paras = []
    for lang in "AB":
        current = None
        for index,(lg,page,words,start,_) in rows:
            if lg!=lang:
                continue
            if start or current is None or current[2]!=page:
                current = (lang,hdr.get(page,{}).get("I") or "?",page,[])
                paras.append(current)
            current[3].append((index,pos.screen.classify(words[0][0])))
    data = [(lg,s,p,"".join(g for _,g in ls)) for lg,s,p,ls in paras]
    check_order([r[3] for r in data],pos.screen.load(path,False))
    original = pos.load(path)
    check_order(data,original)
    by = {k:[] for k in pos.PARTS}
    edges = []
    for lg,sec,page,ls in paras:
        for j,((a,x),(b,y)) in enumerate(zip(ls,ls[1:])):
            part = ("1→2" if j==0 else "2→3" if j==1 else
                    "Last" if j+2==len(ls) else "Middle")
            by[part].append((lg,sec,page,x,y))
            edges.append((a,b,page,part))
    require(by==pos.edges(original),"ordered T707 bins")
    require(len({(a,b) for a,b,_,_ in edges})==len(edges),"edge identity")
    require(len(edges)==sum(len(t)-1 for *_,t in original),"edge conservation")
    return edges,data,by


def gate():
    pos.shares.old.vx.setup(Path(sys.argv[1]),Path(sys.argv[4]))
    fixture()
    tables = (ROOT/"t707/tables.md").read_text().split("## Positions\n",1)[1].split("\n## ",1)[0].splitlines()
    samples,checks = {},[]
    for name in NAMES:
        path = Path(sys.argv[1])/"voynich_20261028/data"/(name+"-n.txt")
        raw = path.read_text(encoding="utf-8").splitlines()
        loc = records(raw)
        edges,data,by = align(path,raw)
        for a,b,page,_ in edges:
            require(a<b and loc[a][:2]==loc[b][:2]==(page,"P"),"source endpoints")
        bins = [len(by[p]) for p in pos.PARTS]
        for part,n in zip(pos.PARTS,bins):
            row, = [s for s in tables if s.startswith(f"| {name} | AB | {part} |")]
            require(n==int(row.split("|")[5]),"published "+part)
        require(sum(bins)==len(edges),"bin total")
        digest = sha256(repr(data).encode()).hexdigest()
        checks.append((name,len(data),sum(len(r[-1]) for r in data),len(edges),*bins,digest,
                       sha256(path.read_bytes()).hexdigest()))
        samples[name] = loc,edges
    save("gate","reading paragraphs lines edges first second middle last stream_sha256 source_sha256",checks)
    print([r[:8] for r in checks])
    return samples


if __name__=="__main__":
    gate()
