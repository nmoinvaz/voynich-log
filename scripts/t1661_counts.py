"""Select IT twins on the full reading. Count agreement without measuring position."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t1600 as parent

READINGS = ("IT2a","ZL3b","GC2a")
FAMILIES = ("ch/sh","o/qo","t/k")
HASHES = {
    "IT2a":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "ZL3b":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "GC2a":"b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
    "table":"688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f"}


def save(path,table):
    with path.open("w",newline="",encoding="utf8") as f:
        csv.writer(f,lineterminator="\n").writerows(table)


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def checked(path,name):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==HASHES[name]
    return raw.decode("utf8")


def parse(rows,table=None):
    result = {}
    for raw in rows:
        m = parent.LOCUS.match(raw)
        if not m or m[3] not in ("@","+") or not m[4].startswith("P"):
            continue
        line = parent.load([raw],table)
        if not line:
            continue
        words = line[0][2]
        key = m[1],int(m[2])
        assert key not in result,key
        result[key] = words,len(parent.iv.tokens(m[5])[0])==len(words)
    return result


def align(books):
    for key in books[0]:
        if not all(key in b for b in books):
            continue
        texts,clean = zip(*(b[key] for b in books))
        if len(set(map(len,texts)))==1:
            yield key,all(clean),list(zip(*texts))[1:-1]


def load(data):
    checked(Path("results/t442/t442b_tables.json"),"table")
    table = parent.t442_load.tables()["GC"]
    books = []
    for name in READINGS:
        source = checked(data/"ivtff"/(name+"-n.txt"),name)
        books.append(parse(source.splitlines(),table if name=="GC2a" else None))
    return books


def twins(book):
    counts = Counter(w for line,_ in book.values() for w in line[1:-1])
    groups = parent.twins(counts)
    return [(name,a,b,counts[a],counts[b]) for name,g in zip(FAMILIES,parent.GLYPH_PAIRS)
            for a,b in groups[g]]


def index(pairs):
    lookup = defaultdict(list)
    for i,(family,a,b,*_) in enumerate(pairs):
        lookup[a].append((i,0))
        lookup[b].append((i,1))
    return lookup


def census(data,out):
    out.mkdir(exist_ok=True)
    books = load(data)
    pairs = twins(books[0])
    lookup = index(pairs)
    aligned = list(align(books))
    common = set.intersection(*(set(b) for b in books))
    counts = Counter()
    unique = Counter()
    for key,clean,slots in aligned:
        for it,zl,gc in slots:
            same = it==zl==gc
            matches = lookup.get(it,())
            if matches:
                unique[same] += 1
            for i,side in matches:
                counts[i,side,same] += 1
    lines = [("IT2a","ZL3b","GC2a","common","unequal","aligned","no_drops","inner",
              "distinct_agreed","distinct_disagreed"),
             (*map(len,books),len(common),len(common)-len(aligned),len(aligned),
              sum(clean for _,clean,_ in aligned),sum(len(slots) for _,_,slots in aligned),
              unique[True],unique[False])]
    save(out/"alignment.csv",lines)
    rows = [("family","first","partner","full_first","full_partner",
             "agree_first","agree_partner","differ_first","differ_partner")]
    for i,pair in enumerate(pairs):
        rows.append((*pair,*(counts[i,j,same] for same in (True,False) for j in (0,1))))
    save(out/"twins.csv",rows)
    summary = [("family","twins","agreed","disagreed","all")]
    for g in (*FAMILIES,"pooled"):
        data_rows = [r for r in rows[1:] if g=="pooled" or r[0]==g]
        yes = sum(r[5]+r[6] for r in data_rows)
        no = sum(r[7]+r[8] for r in data_rows)
        summary.append((g,len(data_rows),yes,no,yes+no))
    save(out/"counts.csv",summary)
    print(lines[1],summary[1:],flush=True)


def verify(mutate):
    raw = ["<f1r.1,@P0> a.b.ch.a.d","<f1r.2,+P0> a.?.b.c.d",
           "<f1r.3,=P0> a.b.c.d","<f1r.4,@P0> a.b.c"]
    a = parse(raw)
    b = parse([r.replace(".ch.",".sh.") for r in raw])
    c = parse([r.replace(".?.",".x.") for r in raw])
    result = list(align([a,b,c]))
    assert len(result)==1 and result[0][1] and not a["f1r",2][1]
    assert result[0][2][1]==("ch","sh","sh" if mutate else "ch")
    assert len(index([("o/qo","ot","qot"),("t/k","ot","ok")])["ot"])==2


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        census(Path(sys.argv[1]),Path(sys.argv[2]))
