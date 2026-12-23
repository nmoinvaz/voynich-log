"""Exploratory, written after the results: replay the reviewed exchange draw order, and time it."""
import sys
import time
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1270_recount as R  # noqa: E402

data = Path.home() / 'Source/voynich-log/dl/ivtff'
for name, filename in R.READINGS.items():
    start = time.time()
    for unit, pages in R.unit_sets(R.load(data / filename, R.CODE), R.CODE).items():
        rng, null = Random(759), []
        for _ in range(10000):
            total = 0
            for page in sorted(pages):
                low = [b for _, b in pages[page]]
                rng.shuffle(low)
                total += sum((a, b) in R.PAIRSET for (a, _), b in zip(pages[page], low))
            null.append(total)
        t = R.Table(pages)
        p = (1 + sum(v >= t.o for v in null)) / 10001
        print(f'{name} {unit} p {p:.4f} null mean {sum(null) / 10000:.4f} cut {R.cut_of(null)}')
    print(f'{name} four unit sets took {time.time() - start:.0f} s', file=sys.stderr)
