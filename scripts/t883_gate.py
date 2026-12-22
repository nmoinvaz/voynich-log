"""Probe page-name expressions without executing the scripts that own them."""
import ast
from collections import Counter
import csv
from io import StringIO
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
ROOT = HERE.parent
OUT = ROOT/"results/t883"
PATTERNS = [r"f\d+[rv]\d?",r"f\d+[rv]",r"f[0-9]+[rv][0-9]*",r"f[0-9a-z]+"]
PAGE = PATTERNS[0]


def check(ok, label):
    if not ok:
        raise ValueError(label)


def save(name, header, rows):
    stream = StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    file = OUT/(name+".csv")
    if "--verify" in sys.argv:
        check(file.read_bytes()==stream.getvalue().encode(),name)
    else:
        file.write_bytes(stream.getvalue().encode())


def admit(s):
    # One substitution per original atom. Do not introduce capturing groups.
    return re.sub("|".join(map(re.escape,PATTERNS)),lambda m:"(?:"+m[0]+"|fRos)",s)


def versions(a):
    if isinstance(a,ast.Constant) and isinstance(a.value,str):
        return [a.value]
    if isinstance(a,ast.Name):
        return {"pages":[PAGE],"PAGE":[PAGE],"kind":[r"P\w?",r"[A-Z]\w?"]}.get(a.id,[])
    if isinstance(a,ast.FormattedValue):
        return versions(a.value)
    if isinstance(a,ast.JoinedStr):
        parts = a.values
    elif isinstance(a,ast.BinOp) and isinstance(a.op,ast.Add):
        parts = [a.left,a.right]
    else:
        return []
    strings = [""]
    for part in parts:
        strings = [s+t for s in strings for t in versions(part)]
    return strings


def expressions(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if not isinstance(node,ast.Call) or not node.args or not isinstance(node.func,ast.Attribute):
            continue
        if node.func.attr not in ("compile","match","search","fullmatch","findall","sub","split","finditer"):
            continue
        for pat in versions(node.args[0]):
            if any(k in pat for k in PATTERNS) or re.match(r"\^?<\(?(\[|f)",pat) and (
                    "f\\" in pat or "f[" in pat or "[^." in pat or "[^>" in pat and "," in pat):
                yield node.lineno,pat


def samples(p):
    return [("header",f"<{p}>     <! $Q=N $P=D $B=1 $I=C $L=B $H=4 $C=3>"),
            ("Pb",f"<{p}.39,@Pb>     <!7:5><%>kechy.qolchedar,ar"),
            ("L0",f"<{p}.3,@L0>      <!1:1>ofain,ain"),
            ("+Pb",f"<{p}.40,+Pb>     otedy.chdaiin.oty<$>"),
            ("+L0",f"<{p}.4,+L0>      ych,?ais"),
            ("Cc",f"<{p}.2,@Cc>      oto.tosaes"),("atom",p)]


def probe(pat,p):
    rx = re.compile(pat)
    return " ".join(k for k,s in samples(p) if rx.match(s))


def gate():
    rows, flags, seen = [], [], set()
    for f in sorted(HERE.rglob("*.py")):
        if f.stem.startswith("t883_"):
            continue
        src = f.read_text()
        hits = set()
        for line,pat in sorted(set(expressions(f))):
            normal = probe(pat,"f12r")
            ros = probe(pat,"fRos")
            patched = admit(pat)
            after = probe(patched,"fRos")
            check(probe(patched,"f12r")==normal and re.compile(pat).groups==re.compile(patched).groups,
                  (f.name,line,"numeric control"))
            if not normal and not ros and pat==patched:
                continue
            if "--mutate=page" in sys.argv and f.stem=="t865_alternation":
                ros = normal
            result = "drops" if normal and not ros else "accepts" if ros else "other filter"
            rows.append((f.stem,line,pat,result,normal,ros,after))
            hits.add(line)
            seen.add((f.stem,result))
        for line,s in enumerate(src.splitlines(),1):
            if any(p in s for p in PATTERNS) and line not in hits:
                flags.append((f.stem,line,s.strip()))
    check(all((f,"drops") in seen for f in ("t865_alternation","t848_brevity","t843_menzerath",
                                           "t442_ivtff","t784_pairsize","t726_labels","t856_recount")),
          "known page omission")
    check(("t877_recount","accepts") in seen, "inclusive parser")
    counts = []
    for name in ("ZL3b","IT2a"):
        data = (Path(sys.argv[4])/"ivtff"/(name+"-n.txt")).read_text()
        kinds = Counter(re.findall(r"^<fRos\.\d+,[^A-Za-z]?([A-Za-z]\w*)>",data,re.M))
        n = len(re.findall(r"^<fRos\.",data,re.M))
        check(sum(kinds.values())==n,"locus coverage")
        if name=="ZL3b":
            check(kinds=={"Pb":11,"L0":137,"Cc":11,"Ca":1} and
                  re.search(r"^<fRos>.*\$L=B",data,re.M),"ZL B loci")
        else:
            check(not n,"IT")
        counts.append((name,n,*(kinds[k] for k in ("Pb","L0","Cc","Ca"))))
    save("fixtures","module line pattern result numeric fRos expanded",rows)
    save("remainder","module line source",flags)
    save("loci","reading total Pb L0 Cc Ca",counts)
    print(len(rows),Counter(r[3] for r in rows),len(flags),len(set(r[0] for r in rows)),counts)


if __name__=="__main__":
    gate()
