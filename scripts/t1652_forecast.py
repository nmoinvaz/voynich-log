"""T1652 step 2: power forecast from twin x stratum counts. No gap is computed.

Usage: t1652_forecast.py DL
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1652_lib as lib  # noqa: E402


def main():
    data = {}
    md = ["# T1652 power forecast", "",
          "From token counts per twin x stratum, with the q count pooled over sh and ch. Gaps are in points.", "",
          "| Reading | Tokens | Tokens in cells with both | Planted gap | Copy SD | Null SD | Gap needed | "
          "Expected share passing |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, pairs in lib.twin_lists().items():
        rows = lib.tokens(lib.read(sys.argv[1], name), pairs)
        table = lib.cells(lib.grouped(rows))
        used = sum(c[0] + c[1] for c in table.values() if c[0] and c[1])
        f = lib.forecast(rows)
        data[name] = {"tokens": len(rows), "used": used, **f}
        md.append(f"| {name} | {len(rows)} | {used} | {100 * f['planted_gap']:.2f} | {100 * f['copy_sd']:.2f} | "
                  f"{100 * f['null_sd']:.2f} | {100 * f['critical_gap']:.2f} | {f['power']:.4f} |")
    lib.dump("forecast.json", data)
    (lib.OUT / "forecast.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
