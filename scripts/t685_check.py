"""Recount from T632 rows and check exact tails with floating-point convolution."""
from math import isclose
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t632_shares as old

ROOT = Path(__file__).resolve().parents[1] / "results/t685"


def records(file, heading):
    text = (ROOT / file).read_text().split("## " + heading)[1].split("##")[0]
    for s in text.splitlines():
        if s.startswith(("| ZL3b |", "| IT2a |")):
            yield [field.strip() for field in s.split("|")[1:-1]]


def check():
    old.old.vx.setup(Path(sys.argv[1]), sys.argv[4])
    folder = Path(sys.argv[1]) / "voynich_20261028/data"
    gate = {tuple(r[:3]): r for r in records("gate.md", "Power gate")}
    observations = {tuple(r[:3]): r for r in records("tables.md", "Hand comparisons")}
    if len(gate) != 30 or gate.keys() != observations.keys():
        raise ValueError("missing cells")
    tested = 0
    for name in ("ZL3b", "IT2a"):
        data = list(old.load(folder / f"{name}-n.txt"))
        for (reading, hand, glyph), record in observations.items():
            if reading != name:
                continue
            lines = [words for _, role, h, _, words in data if h == hand and role == "later"]
            if len(lines) != int(record[3]):
                raise ValueError("per-reading header groups differ from ZL groups")
            if not lines:
                continue
            count = sum(words[0][0] == glyph for words in lines)
            k = [sum(w[0] == glyph for w in line) for line in lines]
            if (count, sum(k)) != tuple(map(int, record[4:6])):
                raise ValueError("observed counts changed")
            law = np.ones(1)
            for hits, line in zip(k, lines):
                law = np.convolve(law, [len(line)-hits, hits])/len(line)
            tails = law.cumsum() if glyph == "ch" else law[::-1].cumsum()[::-1]
            if not isclose(tails[count], float(record[-2]), rel_tol=1e-6):
                raise ValueError("observed tail differs")
            controls = gate[reading, hand, glyph]
            possible = np.flatnonzero(law)
            for change, display in zip((0, int(controls[7])), controls[11:13]):
                if "--mutate=power" in sys.argv:
                    change += 1
                valid = possible[np.isin(possible+change, possible)]
                prob = law[valid[tails[valid+change] < .01]].sum()
                if abs(prob - float(display[:-1])/100) > 5.01e-10:
                    raise ValueError("control probability differs")
            tested += 1
    print("Verified observed counts, tails and both calibration probabilities in", tested, "nonempty cells.")


if __name__ == "__main__":
    check()
