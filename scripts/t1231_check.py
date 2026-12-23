"""Compare the replayed CSVs with T798's files and the numbers in its README and F892."""
import csv
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT/"results/t798", ROOT/"results/t1231/replay"
README = (OLD/"README.md").read_text().replace("\u2212","-")
F892 = next(r for r in csv.reader((ROOT/"findings.csv").open()) if r[0]=="F892")
TEXT = " ".join(F892)
rows_out = []


def read(name):
    return list(csv.DictReader((NEW/(name+".csv")).open()))


def num(x,scale=1,sign=False):
    d = (Decimal(x)*scale).quantize(Decimal("0.01"),ROUND_HALF_UP)
    if d==d.to_integral():
        d = d.quantize(Decimal(1))
    return ("+" if sign and d>0 else "")+str(abs(d) if d==0 else d)


def same(x):
    d = Decimal(x.replace(",",""))
    return d.normalize()


def compare(where,logged,replayed):
    a,b = [same(v) for v in logged],[same(str(v)) for v in replayed]
    rows_out.append((where,"; ".join(logged),"; ".join(map(str,replayed)),"yes" if a==b else "NO"))


def table(start):
    lines = README[README.index(start):].splitlines()
    out = []
    for s in lines:
        if not s.startswith("|"):
            break
        out.append([c.strip() for c in s.strip("|").split("|")])
    return out[2:]


cov = {r["scope"]:r for r in read("coverage")}
cuts,unmatched,shifted = read("cuts"),read("unmatched"),read("shifted")
agree = {(r["sample"],r["metric"]):r for r in read("agreement")}

keys = ["all P including foldout","shared P","identical P","all internal cuts","identical-line cuts",
        "shared literal cuts"]
for row,key in zip(table("| Scope | ZL3b"),keys):
    compare("README coverage: "+row[0],row[1:],[cov[key]["ZL3b"],cov[key]["IT2a"]])

for row in table("| Word index | Cuts"):
    g = row[0].lower()
    r = agree[g,"left"]
    compare("README cuts: "+row[0],row[1:],[r[k] for k in
            ("all","pages","matched","matched_pages","unmatched","control_uses")])

for row in table("| Index | Measure"):
    r = agree[row[0].lower(),row[1].lower()]
    logged = [*row[2].split("/"),row[3],row[4],row[5],*row[6].split(" to ")]
    replayed = [r["count"],r["all"],num(r["target_rate"],100),num(r["control_rate"],100),
                num(r["difference"],100,True),num(r["low"],100,True),num(r["high"],100,True)]
    compare(f"README agreement: {row[0]} {row[1]} (count; n; drawing; ordinary; diff; low; high)",logged,replayed)

by = {(r["locus"],r["ZL_cut"]):r for r in shifted}
listed = table("| Locus | ZL cut")
for row in listed:
    cut,index = row[1].split(" / ")
    r = by[row[0],cut]
    compare(f"README moves: {row[0]} cut {cut}",[*row[1].split(" / "),*row[2].split(" / "),*row[3].split(" / ")],
            [cut,r["ZL_index"],r["T793_IT_cut"],r["T793_IT_index"],cut,r["IT_index_at_shared_cut"]])
extra = sorted((r["locus"],r["ZL_cut"]) for r in shifted if r["reproduced"]=="0")
compare("README moves: rows listed; of them not among T793's 51",["5","5"],
        [len(listed),sum((row[0],row[1].split(" / ")[0]) in extra for row in listed)])


def prose(where,pattern,replayed,text=README):
    m = re.search(pattern,text)
    if not m:
        rows_out.append((where,"(text not found)","; ".join(map(str,replayed)),"NO"))
        return
    compare(where,list(m.groups()),replayed)


ra,sr,sl = agree["all","right"],agree["shifted","right"],agree["shifted","left"]
flat = " ".join(README.split())
moved = sum(int(r["reproduced"]) for r in shifted)
diff = [num(abs(Decimal(ra[k])),100) for k in ("difference","low","high")]
prose("README summary: right difference and interval",
      r"was ([\d.]+) percentage points lower.*?from ([\d.]+) points lower to ([\d.]+) higher",diff,flat)
prose("README summary: shifted right and left",r"same span in (\d+) of (\d+) cases\. The left word agrees in (\d+)",
      [sr["count"],sr["all"],sl["count"]],flat)
foldout = int(cov["all P including foldout"]["ZL3b"])-int(cov["numbered P"]["ZL3b"])
rows_out.append(("README: foldout loci","eleven",str(foldout),
                 "yes" if "omits eleven ZL foldout P loci" in flat and foldout==11 else "NO"))
prose("README: T793 moves among shifted",r"All (\d+) T793 spacing-only moves are among the \[(\d+) shared",
      [moved,len(shifted)],flat)
prose("F892: right difference, interval, matched of shared",
      r"right word -([\d.]+) points, interval -([\d.]+) to \+([\d.]+), on the (\d+) of (\d+)",
      [*diff,ra["matched"],ra["all"]],TEXT)
prose("F892: shifted right span",r"on the (\d+) cuts where the word index shifts.*?exact span in (\d+)",
      [sr["all"],sr["count"]],TEXT)
prose("F892: raw right, left, both",r"right (\d+) of (\d+), left (\d+), both (\d+)",
      [ra["count"],ra["all"],agree["all","left"]["count"],agree["all","both"]["count"]],TEXT)
prose("F892: shifted left",r"shifted cuts: left (\d+) of (\d+)",[sl["count"],sl["all"]],TEXT)
prose("F892: lines, marks, cuts, pages",
      r"([\d,]+) lines with identical glyph streams, (\d+) internal marks in them, (\d+) shared cuts on (\d+) pages",
      [cov["identical P"]["ZL3b"],cov["identical-line cuts"]["ZL3b"],len(cuts),len({r["page"] for r in cuts})],TEXT)
prose("F892: moves",r"T793's (\d+) spacing-only moves are all among the (\d+) shifted cuts",[moved,len(shifted)],TEXT)
five = sorted({r[0] for r in extra})
rows_out.append(("F892: five extra on f2r.6 and f9v.7","5; f2r.6, f9v.7",f"{len(extra)}; {', '.join(five)}",
                 "yes" if len(extra)==5 and five==["f2r.6","f9v.7"] else "NO"))
prose("F892: cuts without an ordinary boundary",r"(\d+) of (\d+) cuts have no ordinary",[len(unmatched),len(cuts)],TEXT)

files = []
for p in sorted(OLD.glob("*.csv")):
    files.append((p.name,p.read_bytes()==(NEW/p.name).read_bytes()))
with (ROOT/"results/t1231/compare.md").open("w") as f:
    f.write("# Logged and replayed numbers\n\n| Item | Logged | Replayed | Match |\n|---|---|---|---|\n")
    for r in rows_out:
        f.write("| "+" | ".join(r)+" |\n")
    f.write("\n| File | Byte-identical |\n|---|---|\n")
    for name,ok in files:
        f.write(f"| {name} | {'yes' if ok else 'NO'} |\n")
bad = [r for r in rows_out if r[3]!="yes"]
print(len(rows_out),"rows,",sum(len(r[1].split(";")) for r in rows_out),"values,",len(bad),"differ")
print(*bad,sep="\n")
print(len(files),"files,",sum(ok for _,ok in files),"identical")
raise SystemExit(bool(bad) or not all(ok for _,ok in files))
