"""T478 helper: point T459's ZL path at this checkout, then run another script as __main__.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t478_boot.py SCRIPT ARGS..."""
import runpy, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t459_hands as H  # noqa: E402


def point(repo):
    H.page_info.__defaults__ = (Path(repo) / "voynich_20261028/data/ZL3b-n.txt",)


if __name__ == "__main__":
    script, *rest = sys.argv[1:]
    point(rest[0])
    sys.argv = [script, *rest]
    runpy.run_path(script, run_name="__main__")
