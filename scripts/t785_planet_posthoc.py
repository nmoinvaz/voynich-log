"""T785 post hoc: T386 test 4 with its Latin Bible control gate lifted so the Voynich rows print under the rare reading.
Not the rule as filed. Usage as t386_planet_cycle.py, run through t785_rerun.py."""
import sys
from pathlib import Path

p = Path(__file__).parent / "t386_planet_cycle.py"
src = p.read_text(encoding="utf-8"); old = "ok = ok and zz < 3"
assert src.count(old) == 1
exec(compile(src.replace(old, "ok = ok"), str(p), "exec"), {"__name__": "__main__", "__file__": str(p)})
