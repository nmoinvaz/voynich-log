"""Diagram of the Voynich word system as measured so far. Usage: structure_diagram.py OUT.svg (prints the ASCII version)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from diagrams import Diagram  # noqa: E402

d = Diagram()
d.group("word", "word")
d.group("key", "on the desk (model)")
d.node("above", "opening above", col=1, row=0, note="line start only")
d.node("next", "next word", col=2, row=0, note="its first glyph")
d.node("prev", "previous word", col=0, row=1, note="its last glyph")
d.node("first", "first glyph", col=1, row=1, group="word", note="chosen 1st")
d.node("rest", "core + last", col=2, row=1, group="word", note="chosen 2nd")
d.node("unit", "plaintext unit", col=1, row=2, group="key", note="letter or pair")
d.node("table", "key column", col=2, row=2, group="key", note="its spellings")
d.edge("above", "first", "steers")
d.edge("prev", "first", "sets it")
d.edge("first", "rest", "picks column")
d.edge("rest", "next", "sets it")
d.edge("unit", "table", "looked up", dashed=True)
d.edge("table", "rest", "spelling", dashed=True)
d.save(sys.argv[1])
print(d.ascii())
