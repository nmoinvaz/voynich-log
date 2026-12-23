"""Distinct quires among the Voynich quire by language groups."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1563_recount as B  # noqa: E402
import t1563_reviewed as V  # noqa: E402

B.mx.setup(str(B.REPO), str(Path.home() / "Source/voynich-log/dl"))
v = V.voynich(B.headers())
q = {L: [g[0] for g, _, _ in v[L]] for L in v}
print(q, "groups", len(q["A"]) + len(q["B"]), "distinct quires", len(set(q["A"]) | set(q["B"])))
