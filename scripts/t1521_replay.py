"""Run the reviewed T202 function. Usage: t1521_replay.py REPO BIBLES WORK DL"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t201_205 as reviewed  # noqa: E402

repo, bibles, _, dl = (Path(a) for a in sys.argv[1:5])
reviewed.mx.setup(repo, dl)
reviewed.t202(reviewed.headers(repo), bibles)
