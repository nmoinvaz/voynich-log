#!/usr/bin/env python3
"""Post hoc: the IT2a 1|P false-positive count on T701's seed and on 1,000 other seeds of 20 draws."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1258_recount as R


def main():
    zl_pages, _ = R.load_reviewed('ZL3b')
    pages, paragraphs = R.load_reviewed('IT2a')
    group = [p for page, p in paragraphs if pages[page].get('H') == '1' and zl_pages[page]['I'] == 'P']
    shuffler = R.Shuffler(group)
    rng = random.Random(701)
    null = [shuffler.draw(rng)[0] for _ in range(R.DRAWS)]
    cut = next(t for t in range(max(null) + 2)
               if (1 + sum(x >= t for x in null)) / (R.DRAWS + 1) < .01)
    false = sum(shuffler.draw(rng)[0] >= cut for _ in range(20))
    batches = [sum(shuffler.draw(rng)[0] >= cut for _ in range(20)) for _ in range(1000)]
    print(f'paragraphs {len(group)} cut {cut} false on seed 701: {false} of 20')
    print(f'batches of 20 with at least one false call: {sum(b > 0 for b in batches)} of 1000')


if __name__ == '__main__':
    main()
