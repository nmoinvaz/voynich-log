"""Print how the 1998 files name readers N and U, and each reader's separator totals."""
import collections
import gzip
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from t1596_lib import interlinear

path = pathlib.Path(sys.argv[1]) / "t748_zl/text16e6.evt.gz"
for line in gzip.decompress(path.read_bytes()).decode("latin-1").splitlines():
    if line.startswith("#") and re.search(r"(^#\s+[NUHZ]\b)|;[NU]>?\s+(Landini|Stolfi)|\b[NU]:\s", line):
        print(line[:100])
totals = collections.defaultdict(collections.Counter)
for _folio, _locus, reader, _units, cuts, _raw in interlinear(path):
    for marks in cuts.values():
        totals[reader].update(marks)
for reader, seen in sorted(totals.items(), key=lambda kv: -kv[1]["."])[:8]:
    print(reader, "plain", seen["."], "doubtful", seen[","])
print("all plain", sum(s["."] for s in totals.values()), "doubtful", sum(s[","] for s in totals.values()))
