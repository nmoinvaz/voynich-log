import sys, time
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
import t385_b_jars as B
B.NDRAW, B.NSET, B.NPSEUDO = 20, 100, 20
from pathlib import Path
t = time.time(); md = []; V = []
B.run(Path(".").resolve(), "ZL", md, V); print("\n".join(md)); print(time.time() - t)
