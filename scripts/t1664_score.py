"""Fit the real samples only after the two control counts have passed."""
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from t1664_control import BAR, COPIES, FIELDS, estimate, excludes, ready, values
from t1664_counts import READINGS, base, bucket, read, sample, save
from t1664_power import rows_of


def verdict(rel,absolute):
    if rel and not absolute:
        return "supported"
    if absolute and not rel:
        return "refuted"
    return "mixed"


def open_gate(out):
    rows = read(out/"gate.csv")
    return (ready(out) and [r["arm"] for r in rows]==["rel","abs"]
            and all(int(r["passes"])>=BAR and int(r["valid"])<=COPIES and r["pass"]=="1" for r in rows))


def run(data,out):
    if not open_gate(out):
        raise SystemExit("Controls did not pass")
    table = [("reading","group","class","paragraphs",*FIELDS,"rel_excludes","abs_excludes","call")]
    for name in READINGS:
        _,units,twins,med = sample(data,name)
        groups = {"all":[],"A":[],"B":[],"short":[],"long":[]}
        for _,para in units:
            groups["all"].append(para)
            if para[1] in ("A","B"):
                groups[para[1]].append(para)
            groups[bucket(base.glyph_count(para),med)].append(para)
        for key,paras in groups.items():
            blocks = rows_of(paras,twins,med)
            try:
                fits = estimate(blocks,twins)
            except ValueError as exc:
                if key=="all" or "singular" not in str(exc):
                    raise
                table.append((name,key,"unavailable",len(blocks),*([""]*(len(FIELDS)+3))))
                continue
            for family in ("pooled",*base.CLASSES):
                fit = fits[family]
                a,b = excludes(fit,"rel"),excludes(fit,"abs")
                deciding = name=="GC2a" and key=="all" and family=="pooled"
                call = verdict(a,b) if deciding else ""
                table.append((name,key,base.LABEL.get(family,family),len(blocks),*values(fit),
                              int(a),int(b),call))
                if family=="pooled":
                    print(table[-1],flush=True)
    save(out/"score.csv",table)


def verify(mutate):
    assert verdict(True,True)==verdict(False,False)=="mixed"
    assert verdict(False,True)=="refuted"
    assert verdict(True,False)==("mixed" if mutate else "supported")


if __name__=="__main__":
    if sys.argv[1] in ("--verify","--mutate"):
        verify(sys.argv[1]=="--mutate")
    else:
        run(Path(sys.argv[1]),Path(sys.argv[2]))
