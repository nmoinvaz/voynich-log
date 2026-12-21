import sys, time
sys.path.insert(0, "/Users/nathan/Source/voynich-log-t385/scripts")
import t385_a_lists as A
A.NULL1, A.NSUB, A.NSH, A.NNULL3 = 20, 3, 20, 20
from pathlib import Path
t = time.time(); md = []; V = {"a1": [], "a2": [], "a3": []}
A.run(Path(".").resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), "ZL", md, V)
print("\n".join(md)); print(V); print(time.time() - t)
