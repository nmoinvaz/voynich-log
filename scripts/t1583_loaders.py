"""What each producer's Voynich reader returns. Run through t1583_run.py in own and rare mode.
Usage: t1583_loaders.py REPO BIBLES WORK DL OUT.json"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
from t086_087_line_shape import rows  # noqa: E402
from t093_094_145_146_148 import label_words  # noqa: E402
from t127_129_092 import para_lines  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t201_205 import zl_fixed_by_language  # noqa: E402
from t294_catchwords import loci  # noqa: E402
from t328_gap_junction import lines  # noqa: E402

repo = Path(sys.argv[1]).resolve(); mx.setup(str(repo), sys.argv[4])
j = lambda ws: ["".join(w) for w in ws]
data = repo / "voynich_20261028/data"
out = {
    "t328 lines ZL": [w for l in lines(data / "ZL3b-n.txt") for w in j(l[2])],
    "t328 lines IT2a": [w for l in lines(data / "IT2a-n.txt") for w in j(l[2])],
    "zl_lines": [w for l in zl_lines(repo) for w in j(l[2])],
    "vx.lines": [w for r in vx.lines() for w in r["words"]],
    "t086 rows": [w for _, _, ws in rows() for w in ws],
    "t092 para_lines": [w for l in para_lines(repo) for w in l[2]],
    "t201 zl_fixed_by_language": [w for ws in zl_fixed_by_language(repo).values() for w in ws],
    "label_words": [w for _, w in label_words()],
    "t294 loci": [w for v in loci(repo)[0].values() for _, ws in v for w in ws],
}
Path(sys.argv[5]).write_text(json.dumps(out))
