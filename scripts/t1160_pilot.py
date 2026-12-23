"""Time one randomized control replicate without using actual hand assignments as outcomes."""
import random
import sys
from collections import Counter
from pathlib import Path
from time import perf_counter

sys.path.insert(0,str(Path(__file__).resolve().parent))
import t520_line_hands as h
import vx

repo, dl = Path(sys.argv[1]), Path(sys.argv[4])
vx.setup(repo,dl)
pages = h.load_pages(repo,h.t.page_info(repo/"voynich_20261028/data/ZL3b-n.txt"))
last = Counter(words[-1][-1] for rows in pages.values() for words,_,_ in rows)
classes = sorted(x for x,n in last.items() if n/sum(last.values())>=.03)
names = sorted(pages)
base = {p:h.Page(pages[p],classes) for p in names}
null = h.mem(len(names),12,h.NCTRL,5201)
t = perf_counter()
chosen = sorted(random.Random(520000).sample(names,12))
rng = random.Random(52000)
objs = dict(base)
for p in chosen:
    objs[p] = h.Page(h.plant_oa(pages[p],.05,rng),classes)
mats = h.page_matrix(objs,names)
mask = h.np.zeros((1,len(names)))
mask[0,[names.index(p) for p in chosen]]=1
x,y = h.stats(mask,mats),h.stats(null,mats)
for k in mats:
    h.pval(x[k][0],y[k])
dt = perf_counter()-t
print(f"One randomized replicate {dt:.6f} s")
print(f"Projected compute time for 440 replicates {440*dt:.3f} s")
