"""Replay page-sensitive counts and decision functions with frozen control files."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import ModuleType

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from t883_gate import admit, check, save, ROOT

REPO,DL = Path(sys.argv[1]),Path(sys.argv[4])
ZL = DL/"ivtff/ZL3b-n.txt"


def load(name,expand):
    path = HERE/(name+".py")
    src = path.read_text()
    mod = ModuleType(name)
    mod.__file__ = str(path)
    sys.modules[name] = mod
    exec(compile(admit(src) if expand else src,str(path),"exec"),mod.__dict__)
    return mod


def read(path):
    return json.loads(path.read_text())


def compute(n,expand,tmp):
    base = ROOT/"results"/f"t{n}"
    if n==386:
        load("t328_gap_junction",expand)
        load("t386_common",expand)
        m = load("t386_copy_runs",expand)
        lines,_ = m.load(REPO,"ZL3b-n.txt")
        t = m.triples(lines)
        v = m.per_page(t)
        lo,hi,_ = m.boot(v,m.random.Random(m.SEED))
        print(len(t),*(round(x,6) for x in (m.summary(v)["K"],lo,hi)))
    if n==413:
        m = load("t413e_ink_dip",expand)
        rng = m.random.Random(m.SEED)
        for file in ("ZL3b","IT2a"):
            paras = m.parse(DL/"ivtff"/(file+"-n.txt"))
            # Each of the four preceding synthetic arms consumes exactly these shuffles.
            for _ in range(4*m.NNULL):
                for p in paras:
                    rng.shuffle(list(range(len(p))))
            s,p,best,pairs = m.score(paras,rng)
            print(file,sum(len(e) for para in paras for _,e in para),pairs,round(s,5),best,round(p,6))
    if n==434:
        t = load("t434_load",expand)
        m = load("t434n_final_line_hapax",False)
        lines = t.vlines(REPO,"ZL")
        lang = {l["page"]:l["lang"] for l in lines}
        ps = [s for s in m.W.paras(lines) if lang[s[0]]=="B"]
        hist = m.collections.Counter(w for l in lines for w in l["words"])
        archive = (base/"t434n.md").read_text().split("Controls (ZL)")[0]
        groups = [int(row.split("|")[2]) for row in archive.splitlines() if "poured," in row or "Padding with" in row]
        check(len(groups)==7,"T434n reference counts")
        rnd = m.random.Random(m.SEED)
        for size in groups:
            for _ in range(size*m.NBOOT):
                rnd.randrange(size)
        v = m.hstat(ps,hist,rnd)
        print(sum(hist.values()),len(ps),m.fmt(v))
    if n==762:
        load("t328_gap_junction",expand)
        load("t760_heads",expand)
        sys.argv = [*sys.argv[:3],str(DL),"check"]
        m = load("t762_rerun",expand)
        m.check()
    if n==456:
        m = load("t456_replicate",expand)
        words = list(m.loci(ZL))
        for kind in ("gate","paper"):
            lines = m.G.first([[m.TOKS[kind].findall(w) for w in line] for line in words],32747)
            print(kind,round(m.line_excess(lines),6),round(m.G.singleton_share(lines),6))
    if n==672:
        m = load("fold",expand)
        for label,tally in m.per_page(m.voynich()).items():
            if label.startswith("F4"):
                continue
            *_,diff,lo,count = m.judge(tally)
            print(label,count,round(diff,6),round(lo,6))
    if n==856:
        # Only the inventory can change. Check every scored T841 key and interior against storage.
        path = HERE/"t856_recount.py"
        src = path.read_text().split('check("C1",')[0]
        src = src.replace('IV = W / "dl" / "ivtff"',f'IV = Path({str(DL)!r}) / "ivtff"')
        sys.argv = [str(path),str(ROOT),str(tmp)]
        ns = {}
        with redirect_stdout(StringIO()):
            exec(compile(admit(src) if expand else src,str(path),"exec"),ns)
        check(not ns["mism_c2"] and not ns["mism_c3"] and not ns["bad_c4"],"interior changed")
        check(all("short/empty" in msg for msg in ns["mism_c1"]),"keys changed")
        rows,short,empty = ns["t841"]("ZL3b")
        print("C1",short,empty,len(rows),ns["mism_c1"] or "pass")
    if n==638:
        load("nulls_hapax_confirm",expand)
        m = load("t638_marks",expand)
        m.vx.setup(REPO,DL)
        m.gate()
        t = m.Text(m.parse(ZL))
        m.row("ZL",m.judge(m.cells(t,t.mark,t.short(t.mark))))
    if n==726:
        load("t328_gap_junction",expand)
        m = load("t726_labels",expand)
        name = "ZL3b"
        gate = read(base/"gate_ZL3b.json")
        prim = m.rows_for(DL,name)
        print("pairs",len(prim),"gate",gate["pairs"],"stop" if len(prim)!=gate["pairs"] else "pass")
        ref,allm = m.reference(DL,name,{r[0] for r in prim})
        c,r = m.stat(prim),m.stat(ref)
        if r["n"]<100 or r["expected"]<10:
            r = m.stat(allm)
        print(c["total"],round(c["expected"],5),round(c["oe"],5),c["p"],round(c["hi"],5),
              round(r["oe"],5),m.verdict(gate["testable"],c["p"],c["hi"],r["oe"]))
    if n==754:
        m = load("t754_join",expand)
        if expand:
            # T442 leaves fRos in the native alphabet. Expand only the ZL input.
            zl_parse = m.parse
            numeric = load("t754_join",False).parse
            m.parse = lambda path,*a,**kw: (zl_parse if path.name=="ZL3b-n.txt" else numeric)(path,*a,**kw)
        check("Gate — pass" in (base/"gate.md").read_text(),"T754 gate")
        # Adding a page changes deletion blocks even in the companion reading.
        source = base
        if expand:
            source = tmp
            for reading in m.READINGS:
                with redirect_stdout(StringIO()):
                    m.run_score(REPO,DL,tmp,reading)
        values = {r:read(source/f"score_{r}.json") for r in m.READINGS}
        check(values["GC2a"]["original"]["full"]==read(base/"score_GC2a.json")["original"]["full"]
              and values["GC2a"]["all"]["full"]==read(base/"score_GC2a.json")["all"]["full"],
              "GC full-sample invariance")
        rows = {r:{h:m.contrast(s["original"],s["all"],h) for h in m.HALVES} for r,s in values.items()}
        for r in m.READINGS:
            for h,s in rows[r].items():
                print(r,h,*(round(s[k],5) for k in ("read","joined","change","se")))
        print(m.call(rows))
    if n==779:
        load("t328_gap_junction",expand)
        load("t726_labels",expand)
        m = load("t779_lead",expand)
        gate = read(base/"gate_ZL3b_label.json")
        check(gate["testable"],"label gate")
        L,loc,_,_ = m.prep(DL,"ZL3b")
        e = m.encode(m.corpus(L,"label",None,loc))
        s = m.block(e,m.mult(e["P"],m.SEED))
        print(len(loc["label"]),*(round(s[k],6) for k in ("d","lo","hi","d01")),
              m.verdict(gate["testable"],s["lo"],s["hi"]))
    if n==784:
        m = load("t784_pairsize",expand)
        m.need_gate(base,"ZL3b")
        rows = m.eligible(m.load(ZL))
        result,call = m.score(rows,base,"ZL3b")
        s = result["pooled"]
        print(s["lag1"],s["pairs"],s["base1"]["bar"],s["base2"]["bar"],call)
    if n==790:
        m = load("t790_phrase",expand)
        data = m.load(ZL)
        check(all(p[0]!="fRos" for p in data),"unexpected T790 inclusion")
        print(len(data),m.MINW,"minimum words")


def run(n,expand):
    before = set(sys.modules)
    paths = sys.path[:]
    args = sys.argv
    try:
        sys.argv = args[:5]
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()) as stream:
            compute(n,expand,Path(tmp))
            return stream.getvalue().strip().splitlines()
    finally:
        sys.path[:],sys.argv = paths,args
        for key in set(sys.modules)-before:
            path = getattr(sys.modules[key],"__file__",None)
            if path and Path(path).parent==HERE:
                del sys.modules[key]


if __name__=="__main__":
    for k in sys.argv[5:]:
        if k.isdigit():
            n = int(k)
            a,b = [run(n,flag) for flag in (False,True)]
            check(len(a)==len(b) and a,k)
            save(f"t{n:03d}_paired","original expanded",zip(a,b))
            print(n,a,b,flush=True)
