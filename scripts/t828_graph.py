"""Plot T828's carry-over minus swapped match counts against the count needed for p <= .05."""
import csv
import sys
from math import comb
from pathlib import Path
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1] / "results/t828"
ROWS = ["ZL3b", "IT2a", "ZL3b V1", "ZL3b T14", "IT2a T14", "ZL3b T15", "IT2a T15"]
KEYS = ["ZL3b", "IT2a", "ZL3b-V1", "ZL3b-table14", "IT2a-table14", "ZL3b-table15", "IT2a-table15"]


def needed(m):
    for d in range(-m, m + 1):
        if d % 2 == m % 2 and sum(comb(m, i) for i in range((d + m) // 2, m + 1)) / 2 ** m <= .05:
            return d


def render():
    with (OUT / "scores.csv").open() as f:
        rows = {r["set"]: r for r in csv.DictReader(f)}
    svg = g.Svg(900)
    svg.text(20, 29, "The swapped pair matches almost as often as the carry-over pair", 19, g.INK, weight="bold")
    svg.text(20, 51, "D is carry-over matches minus swapped matches over the same 207 to 208 page turns. No reading reaches p .05.", 13)
    box = (63, 83, 788, 241)
    x, y = g.axes(svg, *box, (-.5, len(ROWS) - .5), (0, 16), "Reading, V1 second branch, or T808 Table 14 and 15 page order (T14, T15)",
                  "D (matches)", lambda a: "", lambda a: str(int(a)))
    print("Set | F | R | D | Discordant | D needed at p .05 | p")
    for i, key in enumerate(KEYS):
        r = rows[key]; D, m = int(r["D"]), int(r["m"]); need = needed(m)
        print(f"{key} | {r['F']} | {r['R']} | {D} | {m} | {need} | {float(r['p']):.3f}")
        g.marker(svg, "diamond", x(i), y(need), g.SERIES[-1], f"{key}: D needed for p .05 with {m} discordant = {need}")
        g.marker(svg, "circle", x(i), y(D), g.SERIES[0], f"{key}: F {r['F']}, R {r['R']}, D {D}, p {float(r['p']):.3f}")
        svg.text(x(i), box[1] + box[3] + 17, ROWS[i], 12, g.INK, "middle")
        svg.text(x(i) + 12, y(D) + 4, f"{D}", 12, g.INK, "start", "bold", tabular=True)
    g.better_hint(svg, *box, "right", label="stronger direction")
    g.legend(svg, 851, 69, [("D observed", g.SERIES[0]), ("D needed at p .05", g.SERIES[-1])])
    height = g.footnote(svg, ["results/t828/scores.csv", "ZL3b-n, IT2a-n", "scripts/t828_direction.py"],
                        "Apple M5 Pro, 48 GB, macOS 27.2.1", ["Table rows are T808 page orders beside the call, not decisions."], 400,
                        repo_url="https://github.com/nmoinvaz/voynich-log")
    body = svg.finish(height)
    ElementTree.fromstring(body)
    if "prefers-color-scheme: dark" not in body:
        raise ValueError("dark theme")
    return body.encode()


if __name__ == "__main__":
    output = OUT / "direction.svg"
    content = render()
    if "--verify" in sys.argv:
        if output.read_bytes() != content:
            raise ValueError("chart differs")
    else:
        output.write_bytes(content)
