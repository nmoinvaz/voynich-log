"""T1820: graph of the lexicon share of real Latin against its nulls, from results/t1820. Writes results/t1820/share.svg."""
import csv, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import data_graphs as g  # noqa: E402

RESULTS = HERE.parent / "results/t1820"
TRUE, CIPHER, NULL = ("true letters", g.SERIES[0]), ("cipher, read 50 sweeps", g.SERIES[1]), ("null", g.SERIES[-1])

positive = json.loads((RESULTS / "positive.json").read_text())["checks"]["P3"]
negative = json.loads((RESULTS / "negative.json").read_text())["checks"]
with open(RESULTS / "dry.csv", encoding="utf-8", newline="") as f:
    dry = {(r["kind"], r["key"]): float(r["share"]) for r in csv.DictReader(f)}
rows = [("Latin Bible passage", positive["passage"]["share"], TRUE),
        ("Tune cipher's plaintext", positive["tune"]["share"], TRUE),
        ("Tune cipher, one-letter key", dry["manuscript", "one"], CIPHER),
        ("Tune cipher, two-letter key", dry["manuscript", "two"], CIPHER),
        ("Shuffled-words decoy, one-letter key", dry["shuffle", "one"], NULL),
        ("Shuffled-words decoy, two-letter key", dry["shuffle", "two"], NULL),
        ("Timm text, one-letter key", dry["timm", "one"], NULL),
        ("Timm text, two-letter key", dry["timm", "two"], NULL),
        ("Plaintext with its letters shuffled", negative["N1"]["shuffled"]["share"], NULL)]

svg = g.Svg(820)
svg.text(18, 26, "The scorer separates Latin text from its nulls", 17, g.INK, weight="bold")
svg.text(18, 48, "Share of tokens of 3 or more letters found in the Latin lexicon, after segmenting each letter stream.")
svg.text(18, 66, "Readings stop at 50 sweeps in this dry run, so no cipher is solved.")
left, top, width, height = 280, 108, 450, 28 * len(rows)
xmap, ymap = g.axes(svg, left, top, width, height, (0, 1), (0, len(rows)),
                    "lexicon share, higher is more like Latin", "letter stream scored",
                    xfmt=lambda v: f"{v:g}", yfmt=lambda v: " " * 38)
for i, (label, value, (name, color)) in enumerate(rows):
    y = ymap(len(rows) - .5 - i)
    svg.text(left - 8, y + 4, label, anchor="end")
    svg.add(f'<path d="{g.bar_path(left, y - 9, xmap(value) - left, 18)}" fill="{color}">'
            f'<title>{g.esc(label)}: {value:.3f}</title></path>')
    svg.text(xmap(value) + 6, y + 4, f"{value:.3f}", size=11, fill=g.INK, tabular=True)
g.legend(svg, left + width, 90, [TRUE, CIPHER, NULL])
g.callout(svg, xmap(rows[1][1]) - 12, ymap(len(rows) - .5 - 1),
          f"within {positive['difference']:.4f} of the passage, bar {positive['bar']}", -12, 56)
g.better_hint(svg, left, top, width, height, "axis", label="Latin")
bottom = g.footnote(svg, ["t1820_checks.py, t1820_window.py dry", "tune cipher: T580 B, seed 900"], g.host_specs(), [],
                    top + height + 44, "https://github.com/nmoinvaz/voynich-log")
(RESULTS / "share.svg").write_text(svg.finish(bottom))
print("| letter stream | share |\n|---|---:|")
for label, value, _ in rows:
    print(f"| {label} | {value:.3f} |")
