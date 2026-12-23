"""Inventory eligible pages, paragraph lengths and the frozen twins."""
import csv
import hashlib
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t1647 as base

core = base.t1642
READINGS = ("GC2a","IT2a")
HASHES = {
    "GC2a":"b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
    "IT2a":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "table":"688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f"}


def save(path,rows):
    with path.open("w",encoding="utf8",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def sample(data,name):
    for key,path in [(name,data/"ivtff"/base.FILES[name]),
                     ("table",Path("results/t442/t442b_tables.json"))]:
        assert hashlib.sha256(path.read_bytes()).hexdigest()==HASHES[key]
    pages = base.pages_of(core.read(data,name))
    units = [(i,p) for _,_,paras in pages for i,p in enumerate(paras,1)
             if len(p[2])>=core.MIN_LINES]
    med = statistics.median(base.glyph_count(p) for _,p in units)
    return pages,units,base.committed_twins(name),med


def bucket(length,med):
    return "short" if length<=med else "long"


def inventory(data,out):
    out.mkdir(exist_ok=True)
    summary = [("reading","pages","all_paragraphs","qualifying","lines","min","q1","median","q3","max",
                "short","long","inner","distinct_twin_slots","memberships","cap_above","cap_at")]
    details = [("reading","page","ordinal","language","lines","glyphs","length_group","inner",
                "distinct_twin_slots","memberships","cap_above","cap_at")]
    pairs = [("reading","family","first","partner","n_first","n_partner")]
    blocks = [("reading","group","paragraphs","distinct_twin_slots","memberships","ch/sh","o/qo","t/k")]
    for name in READINGS:
        pages,units,twins,med = sample(data,name)
        index = core.index_of(twins)
        lengths = []
        counts = Counter()
        groups = {k:Counter() for k in ("all","A","B","other","short","long")}
        for i,para in units:
            page,language,lines = para
            length = base.glyph_count(para)
            lengths.append(length)
            group = bucket(length,med)
            row = Counter(paragraphs=1,lines=len(lines))
            for _,word,before,_,total,_ in core.mid_tokens(para):
                assert total==length
                row["inner"] += 1
                members = index.get(word,())
                row["slots"] += bool(members)
                for t,y in members:
                    counts[t,y] += 1
                    row["memberships"] += 1
                    row[twins[t][0]] += 1
                    row["above"] += before>3*med
                    row["at"] += before==3*med
            for key in ("all",language if language in ("A","B") else "other",group):
                groups[key].update(row)
            details.append((name,page,i,language,len(lines),length,group,row["inner"],row["slots"],
                            row["memberships"],row["above"],row["at"]))
        pairs.extend((name,g,a,b,counts[t,1],counts[t,0]) for t,(g,a,b) in enumerate(twins))
        for k,r in groups.items():
            blocks.append((name,k,r["paragraphs"],r["slots"],r["memberships"],*(r[g] for g in base.CLASSES)))
        q1,mid,q3 = statistics.quantiles(lengths,n=4,method="inclusive")
        r = groups["all"]
        assert mid==med and sum(counts.values())==r["memberships"]
        summary.append((name,len(pages),sum(len(paras) for _,_,paras in pages),len(units),
                        r["lines"],min(lengths),q1,med,q3,max(lengths),groups["short"]["paragraphs"],
                        groups["long"]["paragraphs"],r["inner"],r["slots"],r["memberships"],
                        r["above"],r["at"]))
        print(summary[-1],flush=True)
    save(out/"counts.csv",summary)
    save(out/"paragraphs.csv",details)
    save(out/"twins.csv",pairs)
    save(out/"groups.csv",blocks)


def verify(mutate):
    p = ("f1r","A",[(True,[("a",1),("b",1),("c",1),("d",1)])]*3)
    short = ("f1r","A",p[2][:2])
    assert not base.pages_of([p,short])
    assert len(base.pages_of([p,short,p]))==1 and base.glyph_count(p)==12
    assert len(list(core.mid_tokens(p)))==6
    assert bucket(12,12)==("long" if mutate else "short")


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        inventory(Path(sys.argv[1]),Path(sys.argv[2]))
