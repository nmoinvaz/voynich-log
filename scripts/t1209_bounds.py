"""Print T659's gaps and interval bounds before rounding."""
import contextlib
import io
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
dl = Path.home() / "Source/voynich-log/dl"
repo = Path.home() / "Source/voynich-research"
sys.argv = ["t659_final.py", str(repo), str(dl / "bible"), "scripts", str(dl)]
import t659_final as t

seen = []
bootstrap = t.old.bootstrap
t.old.bootstrap = lambda subset: seen.append(bootstrap(subset)) or seen[-1]
with contextlib.redirect_stdout(io.StringIO()) as out:
    t.main(repo, dl, "")
if out.getvalue() != Path("results/t659/tables.md").read_text():
    raise SystemExit("tables differ under the wrapper")
for section, result in zip(("A", "B", "AB"), seen[-3:]):
    print(section, "gap", repr(result[2]), "low", repr(result[3]), "high", repr(result[4]))
