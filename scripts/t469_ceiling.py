"""T469 diagnostic, outside the plan: the most letters any one-letter-per-unit reading of each cipher can get, with true splits.
Usage: t469_ceiling.py REPO DL OUTDIR"""
import collections, json, sys
from pathlib import Path

args = sys.argv[1:]
sys.argv = [sys.argv[0], *args, "design"]
sys.path.insert(0, str(Path(__file__).parent))
import t469_decode as D  # noqa: E402

D.REPO = Path(args[0])
rows = []
for name, arm, variant in (("original", "undone", "rev"), ("mr", "undone", "mr"), ("kt", "undone", "kt")):
    pages, truth, _ = D.arm_words(arm, variant)
    by, letters = collections.defaultdict(collections.Counter), iter(truth)
    for unit in (u for page in pages for word in page for u in word): by[unit][next(letters)] += 1
    ceiling = sum(max(c.values()) for c in by.values()) / len(truth)
    mixed = sum(sum(c.values()) for c in by.values() if len(c) > 1) / len(truth)
    rows.append(dict(cipher=name, units=len(by), letters=len(truth), ceiling=ceiling, letters_on_mixed_units=mixed))
    print(f"{name}: {len(by)} unit types, ceiling {ceiling:.3f}, {mixed:.3f} of letters on units that write 2+ letters")
(Path(args[2]) / "ceiling.json").write_text(json.dumps(rows, indent=1) + "\n")
