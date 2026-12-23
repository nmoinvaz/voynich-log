"""Run T763's report from a given tree and write its tables to a given folder.
Usage: t1225_run.py TREE OUT REPO BIBLES WORK DL [FAULT]"""
import sys
from pathlib import Path

tree = Path(sys.argv.pop(1)).resolve()
out = Path(sys.argv.pop(1)).resolve()
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(tree / "scripts"))
import t763_index as idx  # noqa: E402

idx.OUT = out
import t763_report  # noqa: E402

t763_report.main(Path(sys.argv[1]), t763_report.ARGS[0] if t763_report.ARGS else None)
