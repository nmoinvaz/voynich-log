"""T1544, after the blind pass: are the reviewed scribe's texts the recount's, word for word?

Usage: t1544_reviewed.py RESEARCH DL RUN OUT
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1544_recount import SEEDS, VS, digest, low_priority  # noqa: E402

research, dl, run_dir, out = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
low_priority()
sys.dont_write_bytecode = True
fab = research / "research/2026-12-19-fabrication"
argv, sys.argv = sys.argv, [sys.argv[0], str(research), dl, "unused", dl]
import mx  # noqa: E402

mx.setup(str(research), str(Path(dl).resolve()))
sys.path.insert(0, str(fab))
import fabriquer as F1  # noqa: E402
import fabriquer2 as F2  # noqa: E402
import fabriquer3 as F3  # noqa: E402
import t283_in_view as T283  # noqa: E402

sys.argv = argv
R = json.loads((fab / "REGLAGES3.json").read_text())
mep, res, _ = F2.section("B", R["reserve"])
F3.CHAINE.clear()
F3.CHAINE.update(F3.apprendre(res))
mine = {(t["v"], t["seed"]): t["sha256"] for t in json.loads((run_dir / "rows.json").read_text())["texts"]}
same = {f"{v} {s}": digest(T283.fabriquer(F1, mep, res, R, s, v)) == mine[v, s] for v in VS for s in SEEDS}
out.write_text(json.dumps(same, indent=1, sort_keys=True) + "\n", newline="\n")
print(sum(same.values()), "of", len(same), "texts identical")
