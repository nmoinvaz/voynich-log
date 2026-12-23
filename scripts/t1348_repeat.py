"""Repeat from inputs, comparing each CSV bytewise without changing saved files."""
import csv
import io
import sys
from pathlib import Path
from importlib import import_module
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t1348_blind as blind
import t1348_data as data

STEPS="blind data slots marks junction links breaks openings placement layout finals echo".split()


def encoded(header,rows):
    f=io.StringIO()
    w=csv.writer(f,lineterminator="\n")
    w.writerow(header.split())
    w.writerows(rows)
    return f.getvalue().encode()


def verify(mutate):
    actual=encoded("x y",[[1,int(mutate)]])
    blind.require(actual==b"x,y\n1,0\n","byte comparison")


def run(dl,root):
    seen=set()
    def compare(out,name,header,rows):
        path=out/(name+".csv")
        blind.require(encoded(header,rows)==path.read_bytes(),f"different {path}")
        print("identical",path,flush=True)
        seen.add(path)
    for name in STEPS:
        mod=import_module("t1348_"+name)
        out=root/("blind" if name=="blind" else "review")
        with (patch.object(data,"save",compare), patch.object(mod,"save",compare),
              patch.object(Path,"mkdir",return_value=None)):
            mod.run(dl,out)
    expected={p for base in ("blind","review") for p in (root/base).glob("*.csv")}
    import t1348_checks as checks
    with patch.object(checks,"save",compare):
        checks.run(root/"review",root)
    expected.update(root/(name+".csv") for name in ("checks","calls","tally"))
    blind.require(seen==expected,"repeat coverage")


if __name__=="__main__":
    blind.cli(run,verify)
