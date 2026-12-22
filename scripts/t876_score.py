"""Apply the frozen exact line test to the third-to-last position."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t876_gate as gate
from t874_score import test


if __name__ == "__main__":
    gate.configure()
    g = gate.base
    g.require(g.gate(True), "untestable")
    rows = [test(name, clean) for clean in (False, True) for name in g.FROZEN]
    g.save("score", "reading sample X lines third_last_rate earlier_m earlier_slots earlier_rate "
           "expected_X upper_p positive", rows)
    print(*rows, sep="\n")
    print(("refuted", "undecided", "supported")[sum(row[-1] for row in rows[:2])])
