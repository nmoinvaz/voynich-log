"""Test 4 with its control gate lifted, so the Voynich rows print under the swapped reader.
The producer's source runs with only the `ok and` condition removed. Usage: t1583_lifted.py REPO BIBLES WORK DL TRANSCRIPTION OUT.md"""
import sys
from pathlib import Path

path = Path(__file__).parent / "t386_planet_cycle.py"
src = path.read_text(encoding="utf-8")
assert src.count("if ok and sys.argv[7:]") == 1
sys.argv[0] = str(path)
exec(compile(src.replace("if ok and sys.argv[7:]", "if sys.argv[7:]"), str(path), "exec"), {"__name__": "__main__", "__file__": str(path)})
