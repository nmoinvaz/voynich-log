"""T1253: parse a T378 result file."""
import re

AB = "Voynich A+B"
CELL = re.compile(r"`(\w+)`/`(\w+)` ([+-][\d.]+) \((\d+), (-?[\d.]+); (\d+)/(\d+)/(\d+)\)")


def parse(path):
    """Rows of one result file: {(text, pair): (residual, pairs, z, first, inside, last)}, plus minimal-pair counts, rule and verdict."""
    cells, counts, other = {}, {}, {}
    for line in path.read_text().splitlines():
        m = re.match(r"\| (.+?) \| (\d+) \| (.+) \|$", line)
        if m:
            counts[m[1]] = m[2]
            for a, b, *v in CELL.findall(m[3]): cells[m[1], f"{a}/{b}"] = tuple(v)
        elif line.startswith("- Rule"): other["rule"] = line[2:]
        elif line.startswith("- Verdict"): other["verdict"] = line[2:]
    return cells, counts, other
