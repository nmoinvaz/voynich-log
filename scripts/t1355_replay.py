"""T1355 extra (after reading the reviewed script): replay its seed-5 shuffle draws with my own counts."""
import random, sys
from collections import Counter
sys.path.insert(0, sys.argv[1])
import t1355_recount as R

pages, order, hdr = R.parse(sys.argv[2])
cell = dict(R.PRIMARY, lines="P", q="strict", tilde="remove")
h2, h3, ids, pc, tot = R.setup(pages, order, hdr, cell)
cnt = dict(zip(ids, pc))
sc = lambda a, b: R.js_counts(sum((cnt[p] for p in a), Counter()), sum((cnt[p] for p in b), Counter()), "2", "eq")
real = sc(h2, h3)
pool = h2 + h3
rnd = random.Random(5)
null = []
for _ in range(200):
    rnd.shuffle(pool)
    null.append(sc(pool[:len(h2)], pool[len(h2):]))
k = sum(x >= real for x in null)
print(f"real {real:.6f} null mean {sum(null)/200:.6f} k {k} p {(1+k)/201:.6f}")
