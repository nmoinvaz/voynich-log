"""T1770: report which reader a target script and its worker process see.
Usage: t1770_probe.py REPO BIBLES WORK DL"""
import multiprocessing, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t346_decode as D  # noqa: E402


def seen(_):
    return D.bible_u.__name__


if __name__ == "__main__":
    with ProcessPoolExecutor(1) as ex: child = list(ex.map(seen, [0]))[0]
    import datatypes_screen as ds
    print(seen(0), child, multiprocessing.get_start_method(), "args-ok" if str(ds.BIBLES) == sys.argv[2] else "args-wrong")
