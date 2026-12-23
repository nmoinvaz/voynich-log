"""Exploratory: put one convention back to the blind reading at a time. Arguments: data, out file."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

NAMES = ["", "atstart", "apostrophe", "unreadable", "tilde", "slash", "rosettes", "case",
         "smoothing", "share"]
KEYS = ["eligible", "changed", "share", "reference", "shuffled_tokens", "shuffled_none",
        "shuffled_ch", "changed_ch"]


def main():
    data, out = sys.argv[1], Path(sys.argv[2])
    script = str(Path(__file__).resolve().parent / "t1587_conv.py")
    lines = ["blind,reading,end_matched,m_excess,m_z," + ",".join(KEYS)]
    for name in NAMES:
        with tempfile.TemporaryDirectory() as work:
            subprocess.run([sys.executable, "-I", "-B", script, data, work, "1"], check=True,
                           stderr=subprocess.DEVNULL, env={**os.environ, "T1587_BLIND": name})
            result = json.loads((Path(work) / "counts.json").read_text())
        for reading in ("ZL3b-n", "IT2a-n"):
            entry = result[f"braced-kept/{reading}"]
            row = [name or "none", reading, entry["end"]["matched"],
                   f"{entry['end']['excess']:.4f}", f"{entry['end']['z']:.2f}"]
            for key in KEYS:
                value = entry["plant"][key]
                row.append(f"{value:.4f}" if isinstance(value, float) else value)
            lines.append(",".join(map(str, row)))
    out.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
