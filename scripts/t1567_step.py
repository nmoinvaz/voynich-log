"""Time one plant test and one Latin test; prints no real type's p."""
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1567_count as c

herbal = c.ivtff_sets(c.load_ivtff("ZL3b-n.txt"))[0]
units = c.plant(herbal, random.Random("t1567:ZL3b:plant:0"))[0]
start = time.time()
types, _, hits, adjusted = c.run_test(units, "t1567:ZL3b:plant:0:perm")
k = types.index("PLANT")
print(f"plant 0: units {len(units)} m {len(types)} hits {hits[k]} adj {adjusted[k]:.4f} {time.time() - start:.2f} s")
for name, loader in (("macer", c.macer), ("dioscorides", c.dioscorides)):
    total, units = loader()
    start = time.time()
    c.run_test(units, "t1567:step")
    print(f"{name}: read {total} units {len(units)} {time.time() - start:.2f} s")
