"""Time one unreported seed, or run T575 with a serial map in this process."""
import multiprocessing
import runpy
import sys
from pathlib import Path
from time import perf_counter
from unittest.mock import patch


class SerialPool:
    def __init__(self, size):
        if size != 3:
            raise ValueError("Expected T575's three-worker request")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def map(self, job, jobs):
        return list(map(job, jobs))


if __name__ == "__main__":
    scripts = Path(__file__).resolve().parent
    if sys.argv[6] == "pilot":
        sys.path.insert(0, str(scripts))
        import t575_topic as t

        t.mx.setup(sys.argv[1], sys.argv[4])
        t.XML = Path(sys.argv[2]) / "Latin.xml"
        t.H.page_info.__defaults__ = (Path(sys.argv[4]) / "ivtff/ZL3b-n.txt",)
        t.CTX = t.Ctx()
        start = perf_counter()
        t.job(("b2", 0))
        elapsed = perf_counter() - start
        print(f"One b2 seed {elapsed:.6f} s")
        print(f"Projected time with setup {69 * elapsed + 300:.3f} s")
    elif sys.argv[6] == "run":
        with patch.object(multiprocessing, "Pool", SerialPool):
            runpy.run_path(str(scripts / "t575_topic.py"), run_name="__main__")
    else:
        raise SystemExit("Only pilot or run goes through the wrapper")
