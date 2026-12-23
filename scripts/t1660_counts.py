"""Inventory manuscript classes from interior word histograms."""
import csv
import hashlib
import sys
import unicodedata as ud
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path

CLASSES = ("et","per","pro","con","us")
SIGNS = ("⁊","ꝑ","ꝓ","ꝯ","ꝰ")
MIN = 30


def write(path,rows):
    with path.open("w",encoding="utf8",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def words(text):
    chars = []
    for ch in ud.normalize("NFD",text.casefold()):
        if ud.category(ch).startswith("M"):
            continue
        chars.append(ch if ch.isalpha() or ud.category(ch)=="Co" or ch=="⁊" else " ")
    return "".join(chars).split()


def forms(w):
    tests = ((w=="⁊",w=="et"),("ꝑ" in w,"per" in w),("ꝓ" in w,"pro" in w),
             (w.startswith("ꝯ"),w.startswith(("con","com"))),(w.endswith("ꝰ"),w.endswith("us")))
    return tuple((key,int(sign)) for key,(sign,letters) in zip(CLASSES,tests) if sign!=letters)


def sources(data,manifest):
    items = []
    for row in manifest.read_text().splitlines():
        digest,name = row.split(maxsplit=1)
        if name.startswith("t641_CREMMA-Medieval-LAT/src/data/"):
            assert name.endswith(".xml") and "chocomufin" not in name.lower()
            items.append((name,digest))
    assert len(set(name for name,_ in items))==len(items)==121
    for name,digest in sorted(items):
        raw = (data/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest
        yield Path(name).parent.name,ET.fromstring(raw)


def lines(doc):
    labels = {e.get("ID"):e.get("LABEL","") for e in doc.iter() if e.tag.endswith("Tag")}

    def main(e,allowed):
        return all(labels.get(ref,ref).lower() in allowed for ref in e.get("TAGREFS","").split())

    for block in doc.iterfind(".//{*}TextBlock"):
        if not main(block,{"mainzone","main","mainzone1","mainzone2",""}):
            continue
        for line in block.iterfind("{*}TextLine"):
            if not main(line,{"defaultline","mainline","default","main",""}):
                continue
            contents = [s.get("CONTENT","") for s in line.iterfind(".//{*}String")]
            assert len(contents)==1
            ws = words(contents[0])
            if len(ws)>=4:
                yield ws,line


def inventory(data,out):
    counts = defaultdict(Counter)
    num = Counter()
    for ms,doc in sources(data,out/"inputs.txt"):
        hist = counts[ms]
        for ws,_ in lines(doc):
            hist.update(ws[1:-1])
            num[ms] += 1
    table = [("manuscript","class","sign","letters","eligible")]
    summary = [("manuscript","lines","inner","types","eligible","memberships")]
    for ms,hist in sorted(counts.items()):
        cells = Counter()
        for w,n in hist.items():
            for label in forms(w):
                cells[label] += n
        admitted = total = 0
        for key in CLASSES:
            a,b = cells[key,1],cells[key,0]
            ok = min(a,b)>=MIN
            table.append((ms,key,a,b,int(ok)))
            if ok:
                admitted += 1
                total += a+b
        summary.append((ms,num[ms],sum(hist.values()),len(hist),admitted,total))
    write(out/"classes.csv",table)
    write(out/"inventory.csv",summary)
    print("manuscripts",len(counts),"cells",sum(r[-2] for r in summary[1:]),
          "memberships",sum(r[-1] for r in summary[1:]))


def verify(mutate):
    assert words("Et, ⁊ p\uf158a PÉR Ꝑa: Ꝓ ꝯa aꝰ")==["et","⁊","p\uf158a","per","ꝑa","ꝓ","ꝯa","aꝰ"]
    assert forms("ꝓbus")==(("pro",1),("us",0))
    assert not forms("ꝑper") and not forms("debet")
    assert forms("comes")==(("con",0),)
    assert forms("⁊")==(("et",int(not mutate)),)


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        inventory(Path(sys.argv[1]),Path(sys.argv[2]))
