import sys, collections; sys.path.insert(0, '/Users/nathan/Source/voynich-log/scripts')
import mx
from pathlib import Path
from t117_122 import aligned_chants
mx.setup(sys.argv[1], sys.argv[4])
al = aligned_chants(Path(sys.argv[4]))
c = collections.Counter(b for _, vw in al for b, _ in vw); print(c)
c2 = collections.Counter((b, i == 0) for _, vw in al for i, (b, _) in enumerate(vw)); print(c2)
