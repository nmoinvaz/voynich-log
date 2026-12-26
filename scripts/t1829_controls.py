"""Check coverage and numeric evidence on a temporary citation table."""

import csv
import io
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

from t1829_check import FIELDS, verify


def controls(root):
    report = root / "results/t1824/structure.txt"
    report.parent.mkdir(parents=True)
    report.write_text("STRUCTURE.md:1:1 F001 corrected or replaced by F020\n"
                      "STRUCTURE.md:2:1 F001 corrected or replaced by F020\n2 hits\n",
                      encoding="utf-8")
    (root / "STRUCTURE.md").write_text("F001.\nF001.\n", encoding="utf-8")
    (root / "findings.csv").write_text("id,finding\nF001,Old 42.\nF020,New 4.2%.\n",
                                       encoding="utf-8")
    first = dict(line=1, column=1, old_id="F001", new_id="F020", sentence_start=1,
                 sentence="F001.", old_finding="Old 42.", new_finding="New 4.2%.",
                 decision="update", reason="Old count", replacement="New 4.2% (F020).")
    second = dict(first, line=2)
    path = root / "table.csv"

    def expect(label, rows, expected):
        with path.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        output = io.StringIO()
        with redirect_stdout(output):
            code = verify(root, path)
        if code != int(bool(expected)) or (expected and output.getvalue().splitlines() != [expected]):
            raise AssertionError(f"{label} exited {code}\n{output.getvalue()}")
        print(f"{label} passed (exit {code})")

    expect("Omission", [second], "(1, 1) missing location")
    expect("Duplicate", [first, first, second], "(1, 1) unexpected or repeated location")
    expect("Old value", [dict(first, replacement="42"), second], "(1, 1) unsupported numbers 42")
    expect("ID digits", [dict(first, replacement="020"), second], "(1, 1) unsupported numbers 020")
    expect("Changed source", [first, dict(second, new_finding="42")], "(2, 1) incorrect new_finding")
    expect("Valid table", [first, second], "")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        controls(Path(directory))
