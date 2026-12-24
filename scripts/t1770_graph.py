"""Graph of T1770's post hoc: Arabic 200-merge control recovery against where the head/tail split falls."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, SERIES, Svg, axes, better_hint, callout, caption, footnote,  # noqa: E402
                         host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1770"
STYLE = {"old": ("reader as committed", SERIES[0], "circle"), "fixed": ("fixed reader", SERIES[1], "square")}


def main():
    rows = re.findall(r"^\| (old|fixed) \| ([\d,]+) \| ([\d,]+) \| ([\d.]+)% \|", (OUT / "posthoc.md").read_text(encoding="utf-8"), flags=re.M)
    svg = Svg(720)
    caption(svg, 16, 22, "T1770: the Arabic control solves or fails on a small move of the split",
            "Post hoc, decides nothing. T351 Arabic control, 200 merges: letters recovered as the split between test and model text moves.")
    legend(svg, 690, 58, [(label, color) for label, color, _ in STYLE.values()])
    x, y, w, h = 70, 70, 600, 300
    xmap, ymap = axes(svg, x, y, w, h, (119_000, 129_000), (0, 100), "letters before the split (thousands)",
                      "letters recovered (%)", xfmt=lambda v: f"{v / 1000:g}", yfmt=lambda v: f"{v:g}")
    svg.line(x, ymap(60), x + w, ymap(60), INK, 1.5)
    svg.text(x + 6, ymap(60) - 5, "solvable: 60%", size=11, fill=INK)
    print("reader  split word  head letters  recovered %")
    at = {}
    for reader, word, letters, acc in rows:
        label, color, shape = STYLE[reader]
        px, py = xmap(int(letters.replace(",", ""))), ymap(float(acc))
        marker(svg, shape, px, py, color, f"{label}, split at word {word}: {acc}% of letters")
        at[reader, word] = px, py, acc
        print(f"{reader:6}  {word:>10}  {letters:>12}  {acc:>11}")
    px, py, acc = at["old", "30,000"]
    callout(svg, px, py, f"committed run: {acc}%", dx=-40, dy=42)
    px, py, acc = at["fixed", "30,000"]
    callout(svg, px, py, f"fixed reader: {acc}%", dx=34, dy=30)
    better_hint(svg, x, y, w, h, "right", label="more recovered")
    height = footnote(svg, ["t1770_posthoc.py", "Arabic.xml", "solver 73d38a1c"], host_specs(), [], y + h + 34,
                      "https://github.com/nmoinvaz/voynich-log")
    (OUT / "posthoc.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
