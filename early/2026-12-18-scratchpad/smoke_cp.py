import sys, time, random
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
import t385_cp_codenames as Cp
Cp.NSUB, Cp.NPERM, Cp.NSUBP = 10, 10, 2
from pathlib import Path
T = Cp.T; T.mx.setup(sys.argv[1], sys.argv[4]); repo = Path(".").resolve(); hdr = T.headers(repo)
t = time.time(); P = T.build(T.zl_lines(repo), "B", hdr)
x = Cp.test(P, random.Random(1)); print(x, time.time() - t)
