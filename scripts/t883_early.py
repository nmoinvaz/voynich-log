"""Replay direct scores from printed reports, with archived reference thresholds."""
import csv
from io import StringIO
from contextlib import redirect_stdout
from pathlib import Path
import runpy
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from t883_gate import admit, check, save, ROOT

TASK = {1:"repeat_screen",43:"t043_tallies",65:"t065_scribes",72:"t072_uncertain",
        86:"t086_087_line_shape",88:"t088_labels",92:"t127_129_092",130:"t130_133",
        164:"t162_169",205:"t201_205",328:"t328_gap_junction",338:"t338_339",
        621:"t621_forms",760:"t760_heads"}
HELP = {43:["chant_match"],65:["vx"],88:["vx"],164:["anomaly_map"],
        338:["t130_133","anomaly_map"],621:["t328_gap_junction"]}


def cut(s,start,end,sub=""):
    i = s.index(start)
    return s[:i]+sub+s[s.index(end,i):]


def select(n,s):
    if n==1:
        s = s[:s.index("    timm = [",s.index('if __name__'))]+'''
    for k,v in ref.items():
        print(k,len(vy[k[-1]]),*(round(x,6) for x in v))
    a,b = [0.85*min(v[j] for v in ref.values()) for j in range(2)]
    rows = list(__import__("csv").DictReader(open(sys.argv[3]+"/repeat_screen_all.tsv"),delimiter="\\t"))
    print("pass",sum(float(r["lag1"])>=a and float(r["lag2"])>=b for r in rows),len(rows))
'''
    if n==92:
        s = cut(s,'    PL = {','    pl = para_lines(repo)')
    if n==164:
        s = cut(s,'    c1 = ratio','    ZL = raw_lines','    res = {}\n')
        s = cut(s,'    print(f"\\nControl','def perm_chi','    return res\n\n')
        s = s[:s.index("    print(t162())")]+'    t164_165(repo)\n    t166_167(repo)\n'
    if n==205:
        s = cut(s,'    PL = {','    vy = zl_fixed','    out = {}\n')
        s = s[:s.index("    print(t201())")]+'    t205(repo,work)\n'
    if n==328:
        s = s[:s.index("    zs, zb =")]+'''    print("gap",len(gap),len(gp),round(zg,4),round(sg,4))
'''
    if n==338:
        check("+3.46 | 0.0002" in (ROOT/"results/t338_339.md").read_text(),"stored gate")
        # Preserve the number and order of shuffles consumed between T338 and T339.
        s = cut(s,'; dp, pp = perm_diff','    v338 =','''
    size = collections.Counter(pg for pg,_,_ in li_p)
    for _ in range(NPERM):
        for n in size.values():
            r.shuffle(list(range(n)))
    ctl = True
''')
        s = cut(s,', ("Voynich B + 3%','):\n        h = [v for',',')
    if n==621:
        s = cut(s,'    rng = random.Random(621)','    heading("Manuscript finals")')
        s = s[:s.index("    aii = Counter")]+'\nmain(Path(sys.argv[1])/"voynich_20261028/data/ZL3b-n.txt",False)\n'
    if n==760:
        s = s[:s.index("    with redirect_stdout",s.index("def main()"))]+'''
    pages,data,null = ready["ZL","B"]
    stats = score(data,observed_counts(pages,data),null)
    print("ZL B",stats["pairs"],stats["o"],f3(stats["e"]),f3(stats["oe"]),round(stats["p"],4),call(True,stats))

main()
'''
        check("| ZL | B |" in (ROOT/"results/t760/gate.md").read_text().split("## Gate")[-1], "gate")
    return s


def run(n,expanded):
    args,paths = sys.argv,sys.path[:]
    with TemporaryDirectory() as tmp:
        base = Path(tmp)
        script = base/"scripts"
        script.mkdir()
        before = set(sys.modules)
        try:
            for module in [TASK[n],*HELP.get(n,[])]:
                src = (HERE/(module+".py")).read_text()
                if module==TASK[n]:
                    src = select(n,src)
                (script/(module+".py")).write_text(admit(src) if expanded else src)
            main = script/(TASK[n]+".py")
            sys.argv = [str(main),*args[1:5]]
            if n==328:
                sys.argv.extend(["voynich_20261028/data/ZL3b-n.txt",str(base/"out.md")])
            if n==338:
                sys.argv.append(str(base/"out.md"))
            if n==760:
                sys.argv.append("score")
            sys.path.insert(0,str(script))
            for module in HELP.get(n,[]):
                sys.path.insert(0,str(script))
                mod = __import__(module)
                check(Path(mod.__file__).parent==script,module)
            with redirect_stdout(StringIO()) as stream:
                runpy.run_path(str(main),run_name="__main__")
            return [s.strip() for s in stream.getvalue().splitlines() if s.strip()]
        finally:
            sys.argv,sys.path[:] = args,paths
            for key in set(sys.modules)-before:
                path = getattr(sys.modules[key],"__file__",None)
                if path and Path(path).parent in (script,HERE):
                    del sys.modules[key]


if __name__=="__main__":
    for k in sys.argv[5:]:
        if not k.isdigit():
            continue
        n = int(k)
        a,b = [run(n,flag) for flag in (False,True)]
        check(a and b,k)
        from itertools import zip_longest
        save(f"t{n:03d}_paired","original expanded",zip_longest(a,b,fillvalue=""))
        print(n,len(a),len(b),flush=True)
