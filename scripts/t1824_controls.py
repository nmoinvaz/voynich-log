"""Exercise the citation checks on temporary copies of the ledger headers."""

import csv
import io
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import check_structure


def write_rows(root, name, rows):
    with (check_structure.ROOT / name).open(newline="", encoding="utf-8") as source:
        fields = next(csv.reader(source))
    with (root / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def expect(root, label, document, code, report):
    (root / "STRUCTURE.md").write_text(document, encoding="utf-8")
    before = {path: path.read_bytes() for path in root.iterdir()}
    output = io.StringIO()
    with redirect_stdout(output), redirect_stderr(output):
        actual = check_structure.main(root)
    if actual != code or output.getvalue() != report:
        raise AssertionError(f"{label} exited {actual}\n{output.getvalue()}")
    if before != {path: path.read_bytes() for path in root.iterdir()}:
        raise AssertionError("fixture changed")
    print(f"{label} passed (exit {actual})")
    print(report, end="")


def controls(root):
    write_rows(root, "tasks.csv", [
        dict(id="T001", status="done"),
        dict(id="T002", status="done"),
        dict(id="T003", status="running"),
    ])
    write_rows(root, "findings.csv", [
        dict(id="F001", task_id="T001", caveats="Corrected by F003."),
        dict(id="F002", task_id="T002", caveats="See F003. Refined by F004."),
        dict(id="F003", task_id="T001", finding="Correction to F001."),
        dict(id="F004", task_id="T001", caveats="Correction (F005, F006, F007)."),
        dict(id="F005", task_id="T001", finding="Replaced by F007."),
        dict(id="F006", task_id="T001", caveats="Superseded by F007."),
        dict(id="F007", task_id="T002", caveats="Corrected by F002."),
        dict(id="F008", task_id="T001", caveats="Corrected after T002 (F010)."),
        dict(id="F009", task_id="T001", caveats="Method replaced by a count (see F010)."),
        dict(id="F010", task_id="T002", caveats="Not corrected by F011."),
        dict(id="F011", task_id="T002", finding="F014 replaces F011."),
        dict(id="F012", task_id="T002", caveats="See F014 for the correction."),
        dict(id="F013", task_id="T002", caveats="F014 replaces F011."),
        dict(id="F014", task_id="T002"),
    ])
    expect(root, "Planted errors", "T404\nF404\n(T001, F002)\nF001\nResult (T003).\n", 1,
           """STRUCTURE.md:1:1 missing task T404
STRUCTURE.md:2:1 missing finding F404
STRUCTURE.md:3:8 F002 belongs to T002, cited with T001
STRUCTURE.md:4:1 F001 corrected or replaced by F003
STRUCTURE.md:5:9 result cites T003 with status 'running'
5 hits
""")
    expect(root, "Lists, replacements and line wraps", "F004 F005 F006\n(T001,\n F002)", 1,
           """STRUCTURE.md:1:1 F004 corrected or replaced by F005, F006, F007
STRUCTURE.md:1:6 F005 corrected or replaced by F007
STRUCTURE.md:1:11 F006 corrected or replaced by F007
STRUCTURE.md:3:2 F002 belongs to T002, cited with T001
4 hits
""")
    expect(root, "Correction after a task and replacement method", "F008 F009", 1,
           """STRUCTURE.md:1:1 F008 corrected or replaced by F010
STRUCTURE.md:1:6 F009 corrected or replaced by F010
2 hits
""")
    expect(root, "Explicit targets", "F011 F012 F013", 1,
           """STRUCTURE.md:1:1 F011 corrected or replaced by F014
STRUCTURE.md:1:6 F012 corrected or replaced by F014
2 hits
""")
    expect(root, "Clean citations", "(T001a, F003) (T002, F002) F007.\n"
           "T003 is running. Planned task T003. XT404 F404x. F010.\n"
           "Next: one check (T001), another (T003). T003 (another check) is blocked.",
           0, "0 hits\n")
    (root / "tasks.csv").write_text("id\nT001\n", encoding="utf-8")
    expect(root, "Missing column", "T001", 2,
           "Cannot check structure: tasks.csv missing columns: status\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        controls(Path(directory))
