"""T1652 step 3: 20 planted copies per reading. No manuscript gap is computed.

Usage: t1652_control.py DL
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1652_lib as lib  # noqa: E402


def main():
    data = {}
    md = ["# T1652 positive control", "", "Copies with labels permuted within twin x stratum and the planted "
          "link. Bar: p below .01 in at least 18 of 20. Gaps are in points.", ""]
    summary = ["| Reading | Passing | Mean stratified gap | Mean unstratified gap | Largest p | Gate |",
               "|---|---:|---:|---:|---:|---|"]
    detail = []
    for name, pairs in lib.twin_lists().items():
        rows = lib.tokens(lib.read(sys.argv[1], name), pairs)
        copies = [lib.test(lib.planted(rows, k)) for k in range(lib.COPIES)]
        passing = sum(c["p"] < 0.01 for c in copies)
        data[name] = {"passing": passing, "gate": passing >= 18, "copies": copies}
        mean = {key: 100 * sum(c[key] for c in copies) / len(copies) for key in ("stratified", "unstratified")}
        summary.append(f"| {name} | {passing} | {mean['stratified']:.2f} | {mean['unstratified']:.2f} | "
                       f"{max(c['p'] for c in copies):.4f} | {'passes' if passing >= 18 else '**control-failed**'} |")
        detail += ["", f"## {name}", "", "| Copy | Stratified gap | Unstratified gap | p |", "|---:|---:|---:|---:|"]
        detail += [f"| {k} | {100 * c['stratified']:.2f} | {100 * c['unstratified']:.2f} | {c['p']:.4f} |"
                   for k, c in enumerate(copies)]
    lib.dump("control.json", data)
    (lib.OUT / "control.md").write_text("\n".join(md + summary + detail) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
