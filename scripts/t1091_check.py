"""T1091. Recompute the README and F715 numbers of T637 from a replayed report."""
import re
import sys
from pathlib import Path

text = Path(sys.argv[1]).read_text()


def rows(start, end, width):
    block = text.split(start, 1)[1].split(end, 1)[0]
    cells = [[c.strip() for c in line.strip("|").split("|")] for line in block.splitlines()
             if line.startswith("|")]
    return [c for c in cells if len(c) == width and c[0] in ("A", "B", "?", "ZL", "IT2a")]


identity = rows("## Word agreement", "## GC losses", 4)
losses = rows("## GC losses", "## GC opening", 7)
primary = rows("## GC opening shares", "Replicated.", 10)
readable = rows("## Original first word readable", "## T635", 10)
second = rows("## T635", "| Section | Above |", 10)

for r in identity:
    print("identity", r[0], r[2], r[3])
for name, table in (("primary", primary), ("readable", readable)):
    tested = [r for r in table if r[1] != "Paragraph first"]
    worst = max(tested, key=lambda r: abs(float(r[8].rstrip("%"))))
    print(name, "passed", sum(r[9] == "True" for r in tested), "of", len(tested),
          "largest", worst[0], worst[1], worst[2], worst[8])
    print(name, "same side as ZL", sum(
        (float(r[4].rstrip("%")) > float(r[5].rstrip("%"))) == (r[2] != "ch") for r in tested))
for lang in "AB":
    group = [r for r in losses if r[0] == lang]
    ch = {name: int(next(r for r in table if r[:3] == [lang, "All", "ch"])[3].split("/")[0])
          for name, table in (("all", primary), ("readable", readable))}
    print("losses", lang, "dropped", sum(int(r[5]) for r in group), "promoted",
          sum(int(r[6]) for r in group), "ch from promotions", ch["all"] - ch["readable"], "/", ch["all"])
for r in second:
    print("secondary", r[0], "MI z", r[5], "gallows O/E", r[8], "directed", r[9])
