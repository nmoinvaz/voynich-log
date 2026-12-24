"""T1726 stage B: run one producer unedited with the tie rule of t063_two_processes.rank swapped.
Usage: t1726_run.py READING RANKS PRODUCER REPO DL     READING logged|committed, RANKS original|average
READING logged deletes letters inside {...} in vx.py (the loader before they were kept).
Prints the producer's stdout. Run from any folder; scripts are found next to this file."""
import sys, types, runpy, math
from pathlib import Path

reading, ranks, prod, repo, dl = sys.argv[1:6]
S = Path(__file__).parent
sys.path.insert(0, str(S))

# loader
vsrc = (S / "vx.py").read_text()
if reading == "logged":
    old = 'r"\\{([^}]*)\\}", r"\\1", re.sub('
    assert old in vsrc, "vx.py loader line not found"
    vsrc = vsrc.replace(old, 'r"\\{[^}]*\\}", "", re.sub(')
vx = types.ModuleType("vx"); vx.__file__ = str(S / "vx.py")
sys.modules["vx"] = vx
exec(compile(vsrc, str(S / "vx.py"), "exec"), vx.__dict__)

# t063 module with the chosen rank
tsrc = (S / "t063_two_processes.py").read_text()
AVG = '''
def rank(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x); k = 0
    while k < len(o):
        j = k
        while j + 1 < len(o) and x[o[j + 1]] == x[o[k]]: j += 1
        for t in range(k, j + 1): r[o[t]] = (k + j) / 2
        k = j + 1
    return r
'''
if ranks == "average":
    a = tsrc.index("def rank(x):"); b = tsrc.index("def spearman")
    tsrc = tsrc[:a] + AVG.lstrip("\n") + "\n" + tsrc[b:]
    tsrc = tsrc.replace("    return num / den", "    return num / den if den else float('nan')", 1)
else:
    assert ranks == "original"

def build(name):
    m = types.ModuleType(name); m.__file__ = str(S / "t063_two_processes.py")
    exec(compile(tsrc, m.__file__, "exec"), m.__dict__)
    return m

sys.argv = [str(S / (prod + ".py")), repo, dl + "/bible", str(S), dl]
if prod == "t063_two_processes":
    ns = {"__name__": "__main__", "__file__": str(S / "t063_two_processes.py")}
    sys.modules["t063_two_processes"] = build("t063_two_processes")
    exec(compile(tsrc, ns["__file__"], "exec"), ns)
else:
    sys.modules["t063_two_processes"] = build("t063_two_processes")
    runpy.run_path(str(S / (prod + ".py")), run_name="__main__")
