import sys, time, random
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
import t385_c_codenames as Cn
Cn.NSUB, Cn.NPERM, Cn.NSUBP = 20, 50, 3
from pathlib import Path
T = Cn.T; T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(".").resolve(); hdr = T.headers(repo)
t = time.time(); P = T.build(T.zl_lines(repo), "B", hdr); r = random.Random(1)
Pn, mn, _ = Cn.plant_on(P, .01, 91); print("planted", mn)
x = Cn.test(Pn, r); print({k: v for k, v in x.items() if k != "S"}, time.time() - t, flush=True)
