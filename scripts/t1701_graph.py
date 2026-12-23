"""Graph of the T1701 score: consecutive minus far page correlation, per class and pooled."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, better_hint, callout, caption,  # noqa: E402
                         footnote, host_specs, legend, marker)

OUT = Path(__file__).resolve().parents[1] / "results" / "t1701"
ROWS = (("ch", "ch / sh"), ("o", "o / qo"), ("t", "t / k"), ("e", "e runs"), ("i", "i runs"),
        ("pooled", "pooled"))
DECIDING, HELD, OTHER = SERIES[0], SERIES[1], SERIES[-1]


def load(name):
    return json.loads((OUT / name).read_text())


def pick(score, key):
    return score["main"] if key == "pooled" else score["main"]["classes"][key]


def main():
    score = {f: load(f"score_{f}.json") for f in ("IT2a", "GC2a")}
    held = score["IT2a"]["not_deciding_section_hand"]
    svg = Svg(780)
    caption(svg, 16, 22, "T1701: the page lean carries to the next page",
            "Page correlation r over consecutive pages minus r over pages 3+ apart, same quire and Currier language.")
    svg.text(16, 52, "Gray bar: middle 95% of IT2a shuffles of page order. "
             "Pooled row: tick at their 99th percentile, the p < .01 bar.", size=10)
    legend(svg, 764, 74, [("IT2a (deciding)", DECIDING), ("GC2a (exploratory)", OTHER),
                          ("IT2a, section and hand also held", HELD)])
    x, y, w, h = 130, 84, 550, 330
    xmap, ymap = axes(svg, x, y, w, h, (-0.4, 0.8), (0, 6), "consecutive r minus far r",
                      "glyph choice (consecutive pairs)", xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 14)
    svg.line(xmap(0), y, xmap(0), y + h, INK_SOFT, 1)
    print("row      pairs  null_2.5  null_97.5  IT2a   p        GC2a   p        held   p")
    for k, (key, label) in enumerate(ROWS):
        mid = 5.5 - k
        row, other, strict = (pick(score["IT2a"], key), pick(score["GC2a"], key),
                              held if key == "pooled" else held["classes"][key])
        svg.text(x - 8, ymap(mid) + 4, f"{label} ({row['consecutive_pairs']})", size=11, fill=INK,
                 anchor="end")
        if key == "pooled":
            bar = xmap(row["null_q99"])
            svg.line(bar, ymap(mid + 0.35), bar, ymap(mid - 0.35), INK, 2)
            low = high = "-"
        else:
            low, high = f"{row['null_q025']:.3f}", f"{row['null_q975']:.3f}"
            svg.add(f'<rect x="{xmap(row["null_q025"]):.1f}" y="{ymap(mid + 0.3):.1f}" '
                    f'width="{xmap(row["null_q975"]) - xmap(row["null_q025"]):.1f}" '
                    f'height="{ymap(mid - 0.3) - ymap(mid + 0.3):.1f}" rx="3" fill="{INK_SOFT}" '
                    f'fill-opacity="0.2"><title>{label}: null {low} to {high}</title></rect>')
        for shape, offset, color, value, name in (("diamond", 0.17, DECIDING, row, "IT2a"),
                                                  ("square", 0.0, OTHER, other, "GC2a"),
                                                  ("circle", -0.17, HELD, strict, "IT2a section and hand")):
            marker(svg, shape, xmap(value["difference"]), ymap(mid + offset), color,
                   f"{label}, {name}: {value['difference']:.3f}, p {value['p']:.4f}")
        print(f"{label:<8} {row['consecutive_pairs']:>5}  {low:>8}  {high:>9}  "
              f"{row['difference']:.3f}  {row['p']:.4f}   {other['difference']:.3f}  {other['p']:.4f}   "
              f"{strict['difference']:.3f}  {strict['p']:.4f}")
    callout(svg, xmap(score["IT2a"]["main"]["difference"]), ymap(0.67), "no shuffle of 10,000 reaches it",
            dx=70, dy=-14)
    e_row = score["IT2a"]["main"]["classes"]["e"]
    callout(svg, xmap(e_row["difference"]), ymap(2.67), f"e runs alone: p {e_row['p']:.2f}", dx=110, dy=-4)
    better_hint(svg, x, y, w, h, "axis", label="carries more")
    language_a = score["IT2a"]["languages"]["A"]["all"]["consecutive_pairs"]
    height = footnote(svg, ["t1701_run.py at d7a7ec31", "IVTFF IT2a and GC2a"], host_specs(),
                      [f"Currier A has {language_a} consecutive pairs: this is a Currier B result"],
                      y + h + 44, "https://github.com/nmoinvaz/voynich-log")
    (OUT / "score.svg").write_text(svg.finish(height), encoding="utf-8")


if __name__ == "__main__":
    main()
