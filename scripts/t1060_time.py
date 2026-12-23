"""T1060: time T486's setup and one walk run; prints times only.
Usage: t1060_time.py REPO BIBLES WORK DL (datatypes_screen reads all four at import)"""
import sys, time
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, scorecard as SC, t448_abbreviated_latin as T4, t455_table_walk as TW, t467_walk_junction as W, t486_walk_unfitted as U

t, c = time.time(), time.process_time()
mx.setup(sys.argv[1], sys.argv[4])
W.V["A"] = SC.structure("A"); W.TV["A"] = T4.measures(W.V["A"], T4.SEED); W.TAB["A"] = TW.table(SC.words(W.V["A"]))
U.CHARTS["A"] = {"abc": U.unfitted(W.TAB["A"], "abc")}
print(f"setup A: wall {time.time() - t:.1f} s, cpu {time.process_time() - c:.1f} s")
t, c = time.time(), time.process_time()
U.run(("abc", "A", .25, .2, "jump", U.SEEDS[0]))
print(f"one run A: wall {time.time() - t:.1f} s, cpu {time.process_time() - c:.1f} s")
