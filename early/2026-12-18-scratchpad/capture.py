import sys, os, shutil, subprocess
from pathlib import Path
L, lang, tag, out = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4])
sys.argv = ['x', '.', L + '/dl/bible', L + '/scripts', L + '/dl', '/dev/null']; sys.path.insert(0, L + '/scripts')
import t436_order5_diag as D
args = (Path('.').resolve(), Path(L + '/dl/bible').resolve(), Path(L + '/dl').resolve())
D.S.MOVES, D.S.RESTARTS = 4000000, 32; D.init(args, D.S.MOVES, D.S.RESTARTS)
real = subprocess.run
def grab(cmd, input=None, **kw):
    h = input.split(" ", 13); lp = h[11]
    shutil.copy(lp, out / f"{tag}.lp"); h[11] = str(out / f"{tag}.lp")
    (out / f"{tag}.body").write_text(" ".join(h)); raise SystemExit(0)
subprocess.run = grab
D.case(("control", lang))
