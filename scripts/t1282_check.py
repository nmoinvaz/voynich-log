"""T1282 checks on toy text and on parsing, no manuscript statistic. Usage: t1282_check.py DL"""
import random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1282_lib as L  # noqa: E402

assert L.words_of("<%>fachys.ykal,[cth:oto]res<->{c'y}<!@254;>.x<~>?o<$>") == ["fachys", "ykal", "cthres", "cy", "x", "?o"]
assert L.bh([.001, .5, .002, .9], 4) == [.004, 2 / 3, .004, .9]
rng = random.Random(0)
words = ["a", "b", "c", "d", "e"]
toy = [L.unit(str(k), [(i == 0, ["key" if i == 4 else rng.choice(words), rng.choice(words)]) for i in range(8)]) for k in range(20)]
assert [h for h, _ in toy[0][1]] == [i / 8 for i in range(2, 9)]
rows = L.test(toy, "toy")
assert [r[0] for r in L.templates(rows)] == ["key"], rows
dl = Path(sys.argv[1])
for name in ("ZL3b-n.txt", "IT2a-n.txt"):
    pages = L.ivtff(dl / "ivtff" / name)
    loci = sum(1 for x in (dl / "ivtff" / name).read_text().splitlines() if L.LOCUS.match(x) and L.LOCUS.match(x)[2][0] == "P")
    assert loci == sum(len(p["lines"]) for p in pages)
    herbal, other = L.voynich_sets(dl / "ivtff" / name)
    print(name, "pages", len(pages), "paragraph lines", loci, "herbal units", len(herbal), "non-herbal A units", len(other))
print("checks pass")
