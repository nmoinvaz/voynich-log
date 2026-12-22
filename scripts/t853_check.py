"""Rebuild exact offset pairs with a flat line of glyph and space positions."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction
from pathlib import Path
import re
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t442_ivtff import read
from t824_gate import require

OUT = Path(__file__).resolve().parents[1]/"results/t853"


def rows(stem):
    with (OUT/(stem+".csv")).open() as f:
        return list(csv.DictReader(f))


def flat(row):
    if any(marker in row["raw"] for marker in ("<->","<~>")):
        return []
    cells = []
    for j,t in enumerate(row["toks"]):
        w = "".join(t)
        if not re.fullmatch("[a-z]+",w):
            return []
        if j:
            cells.append(None)
        units = re.findall("c[ktpf]h|[cs]h|[a-z]",w)
        for k,u in enumerate(units):
            if j==0 or j==len(row["toks"])-1 or k==0 or k==len(units)-1:
                cells.append(None)
            else:
                cells.append(bool(re.fullmatch("c[ktpf]h|[ktpf]",u)))
    return cells


def verify(repo):
    source = repo/"voynich_20261028/data"
    meta = read(source/"ZL3b-n.txt")[0]
    draws = rows("draws")
    for name in ("IT2a","ZL3b"):
        page_count, margins, slots, hits = Counter(), defaultdict(Counter), set(), set()
        prev = None
        for r in read(source/(name+"-n.txt"))[1]:
            page = r["page"]
            sec = meta.get(page,{}).get("L")
            if not r["ltype"].startswith("P") or sec not in ("A","B"):
                continue
            parity = page_count[page]%2
            page_count[page] += 1
            if prev and prev["page"]==page and "<%>" not in r["raw"] and not prev["pend"]:
                lower = flat(r)
                for x,(a,b) in enumerate(zip(flat(prev),lower)):
                    if a is None or b is None:
                        continue
                    key = sec,page,5*x//len(lower),parity
                    item = (*key,prev["num"],r["num"],x)
                    slots.add(item)
                    margins[key].update(n=1,upper=int(a),lower=int(b))
                    if a and b:
                        hits.add(item)
            prev = r
        for stem, expected in ((name+"_slots",slots), ("hits",hits)):
            recorded = [r for r in rows(stem) if r.get("reading",name)==name]
            require(len(recorded)==len(expected) and
                    {tuple(r[k] for k in "section page fifth parity upper lower offset".split())
                     for r in recorded}=={tuple(map(str,k)) for k in expected},stem)
        for r in rows("score"):
            if r["reading"]!=name:
                continue
            sec = r["scope"]
            exp = sum(Fraction(v["upper"]*v["lower"],v["n"]) for k,v in margins.items()
                      if sec in (k[0],"pooled"))
            obs = sum(sec in (k[0],"pooled") for k in hits)
            require(int(r["observed"])==obs and f"{float(exp):.6f}"==r["expected"], "expectation")
            null = [int(d[sec]) for d in draws if d["reading"]==name]
            require(len(null)==9999 and (1+sum(x>=obs for x in null))/10000==float(r["p"]), "tail")
        print(name,len(slots),len(hits),"verified")


if __name__=="__main__":
    verify(Path(sys.argv[1]))
