"""T1106. Time one T806 gate test on exchanged words. Usage: t1106_time.py"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t

pages, layout, _ = t.load(Path.home() / "Source/voynich-log/dl/ivtff", "ZL", "B")
start = time.perf_counter()
arm = t.Arm(layout, layout.shuffles(t.stream("t1106", "time"), t.DRAWS))
setup = time.perf_counter() - start
x = arm.plant("nothing", 0, t.stream("t1106", "plant"))
start = time.perf_counter()
t.test(layout, x, arm.shuffles)
print(f"setup {setup:.2f} s, one test {time.perf_counter() - start:.2f} s")
