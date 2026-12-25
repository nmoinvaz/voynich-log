"""T469: each variant's positive control against its bar, from naibbe.jsonl, ceiling.json, control.jsonl and voynich.jsonl."""
import json, statistics, sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent))
from data_graphs import (INK, INK_SOFT, SERIES, Svg, axes, callout, footnote, host_specs,  # noqa: E402
                         legend, marker)

RES = Path(__file__).resolve().parent.parent / "results/t469"
load = lambda name: [json.loads(x) for x in (RES / name).read_text().splitlines()]
NB, CT, VO = load("naibbe.jsonl"), load("control.jsonl"), load("voynich.jsonl")
CEIL = {r["cipher"]: r["ceiling"] for r in json.loads((RES / "ceiling.json").read_text())}
BAR = .60
VARIANTS = (("rev", "(c) words reversed"), ("mirror", "(d) lines mirrored"), ("mr", "(a) final m as r"), ("kt", "(b) k/t merged"))


def arm(variant, name):
    v = "original" if name == "undone" and variant in ("rev", "mirror") else variant
    return [r["acc"] for r in NB if r["variant"] == v and r["arm"] == name]


def outcome(variant):
    und, raw = statistics.median(arm(variant, "undone")), statistics.median(arm(variant, "raw"))
    if und < BAR or raw >= BAR: return "control-failed", "Voynich not scored"
    ctl = {r["lang"]: r for r in CT if r["variant"] == variant}
    best = max(r["gain"] / ctl[r["lang"]]["gain"] for r in VO if r["variant"] == variant and r["lang"] != "Arabic")
    solvable = sum(r["acc"] >= BAR for r in ctl.values())
    assert best < .5
    return "refuted" if solvable >= 8 else "undecided", f"{solvable}/16 solvable, best share {best:.3f}"


x, y, w, h = 70, 84, 794, 320
svg = Svg(880)
svg.text(16, 24, "Positive controls: Naibbe with each transform planted", size=15, fill=INK)
svg.text(16, 42, f"A control passes if the text reads at {BAR:.2f} or more with the transform undone and below it without. "
                 "Three seeds per arm.", size=11)
legend(svg, 864, 64, [("transform undone", SERIES[0]), ("not undone", SERIES[1]),
                      ("best one-letter-per-unit reading, true splits", SERIES[-1])])
_, ymap = axes(svg, x, y, w, h, (0, len(VARIANTS)), (0, 1.05), "variant and its outcome", "share of letters recovered",
               xfmt=lambda v: "", yfmt=lambda v: f"{v:.1f}")
svg.line(x, ymap(BAR), x + w, ymap(BAR), INK_SOFT, 1.5)
svg.text(x + w - 4, ymap(BAR) - 5, f"bar {BAR:.2f}", size=11, anchor="end")

step = w / len(VARIANTS)
print("variant  undone  raw     outcome")
for i, (variant, label) in enumerate(VARIANTS):
    cx = x + (i + .5) * step
    for dx, name, color in ((-22, "undone", SERIES[0]), (22, "raw", SERIES[1])):
        values = arm(variant, name)
        for k, val in enumerate(values):
            marker(svg, "circle", cx + dx + 6 * (k - 1), ymap(val), color, f"{variant} {name} seed {k}: {val:.3f}")
        svg.text(cx + dx, ymap(statistics.median(values)) + 22, f"{statistics.median(values):.3f}", size=11,
                 anchor="middle", tabular=True)
    if variant in ("mr", "kt"):
        marker(svg, "diamond", cx - 22, ymap(CEIL[variant]), SERIES[-1], f"{variant} ceiling: {CEIL[variant]:.3f}")
    verdict, detail = outcome(variant)
    svg.text(cx, y + h + 54, label, size=12, fill=INK, anchor="middle")
    svg.text(cx, y + h + 70, verdict, size=11, fill=INK, anchor="middle", weight="bold")
    svg.text(cx, y + h + 85, detail, size=11, anchor="middle")
    print(f"{variant:8} {statistics.median(arm(variant, 'undone')):.3f}   {statistics.median(arm(variant, 'raw')):.3f}   {verdict}, {detail}")

callout(svg, x + 3.5 * step - 22, ymap(statistics.median(arm("kt", "undone"))), "cipher readable, pipeline misses it",
        dx=-70, dy=-46)

height = footnote(svg, ["scripts/t469_decode.py", "solver/ 73d38a1c", "T538 settings: mdl, order 5, 128 x 1M", "ZL3b"],
                  host_specs(), [], y + h + 92, repo_url="https://github.com/nmoinvaz/voynich-log")
(RES / "t469_controls.svg").write_text(svg.finish(height), encoding="utf-8")
