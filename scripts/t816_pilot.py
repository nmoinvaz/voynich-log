"""Time one batch of shuffled counts. Never score the input."""
from pathlib import Path
from random import Random
import sys
from time import perf_counter

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t790_phrase as t


if __name__ == "__main__":
    pages = t.load(Path(sys.argv[1]) / "ivtff/ZL3b-n.txt")
    streams = [t.stream(ls) for _,_,ls in pages]
    assert len(streams) == 173 and t.NRUN == 20
    start = perf_counter()
    t.bases(streams, Random(816000))
    elapsed = perf_counter() - start
    print(f"Seconds per pooled batch {elapsed:.6f}")
    print(f"Seconds per shuffle {elapsed / t.NRUN:.6f}")
    print(f"K {50 if elapsed <= .50 else 25}")
