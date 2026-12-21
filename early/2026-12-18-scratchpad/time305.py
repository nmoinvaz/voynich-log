import sys, time
from pathlib import Path
sys.path.insert(0, str(Path.home() / "Source/voynich-log/scripts"))
import mx
from t295_common import Scribe
mx.setup(sys.argv[1], sys.argv[4]); sc = Scribe(Path(sys.argv[1]))
t = time.time(); p = sc.eva(21); print(time.time() - t, len(p), sum(len(w) for pg in p for w in pg))
