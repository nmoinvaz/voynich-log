"""sens_ordre of the given texts under this process's hash seed, replaying batterie.mesurer's draws.
Usage: t1792_sens.py, with [section, [[cell, seed], ...]] as JSON on stdin."""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import copyjunction as C  # noqa: E402


def sens(B, pages, graine=1):
    r = random.Random(graine)
    pages = [[[w for w in l if w] for l in p] for p in pages]
    pages = [[l for l in p if l] for p in pages]
    pages = [p for p in pages if len(p) >= 2]
    pairs = B.brutes(pages)[1]
    for _ in range(B.N_MEL): B.melanger(pages, r)
    return round(B.sens(pairs, r), 4)


def main():
    name, texts = json.load(sys.stdin)
    sec = C.Section(C.setup(), name)
    json.dump({f"{cell[0]},{cell[1]},{seed}": sens(sec.F3.B, sec.write(*cell, seed)) for cell, seed in texts}, sys.stdout)


if __name__ == "__main__":
    main()
