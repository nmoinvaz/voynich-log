"""Summarize both controls alongside the same item 6 observations."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t694_echo import OUT, allowed, check, head, row
from t694_match import table_rows


def classify(hits, minimum):
    if len(hits) < minimum:
        return "Untestable"
    if not any(hits):
        return "Voynich-specific against this panel"
    return "Ordinary" if sum(hits)*4 >= len(hits) else "Mixed"


def main():
    registered = table_rows((OUT / "gate.md").read_text())
    scores = table_rows((OUT / "tables.md").read_text())
    chunks = (OUT / "matched.md").read_text().split("\n## ")[1:]
    check(len(scores) == len(chunks) == len(registered) == 21, "incomplete comparison")
    print("# Sensitivity to matching the peak\n")
    print("Each recovery count is out of twenty. An asterisk marks a passing gate. "
          "The original rate is .0191. Calibration and validation use separate shuffles.\n")
    head("Text", "Original peak", "Original hits", "Fitted rate", "Fit peak", "Validation peak",
         "Matched hits", "Observed peak", "Observed z", "Positive")
    decisions = {"Registered": [], "Matched, post-observation": []}
    for chunk, original, score in zip(chunks, registered, scores, strict=True):
        name = chunk.splitlines()[0]
        check(original[0] == name == score[0].split()[0], "panel changed")
        calibration, gate = chunk.split("Target bracketed · ")
        path = table_rows(calibration)
        selected = [(r, m) for r, m, use in path if use == "yes"]
        check(len(selected) == 1 and len(path) == 11, "missing bisection")
        rate, fit = selected[0]
        trials = table_rows(gate)
        check([int(t[0]) for t in trials] == list(range(1, 21)), "missing trial")
        val = sum(float(t[6]) for t in trials)/20
        counts = [int(original[2]), sum(int(t[7]) for t in trials)]
        for key, n in zip(decisions, counts):
            if allowed(n):
                decisions[key].append(score[-1] == "yes")
        marks = [str(n) + ("\\*" if allowed(n) else "") for n in counts]
        row(name, original[3], marks[0], rate, fit if gate.startswith("yes") else fit+" (unbracketed)",
            f"{val:.6f}", marks[1], score[10], score[9], score[-1])
    print()
    head("Gate", "Passing", "Positive", "Verdict")
    for key, hits in decisions.items():
        row(key, len(hits), sum(hits), classify(hits, 1 if key == "Registered" else 3))


if __name__ == "__main__":
    main()
