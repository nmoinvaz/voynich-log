"""Describe the failed T631 controls only. No scores on unshuffled manuscript openings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t631_forms import later, plant, read, t375


def diagnose(name, tokens):
    base = plant(tokens, 0)[0]
    planted = plant(tokens, .30)[0]
    mid = {rest for rest, g, pos in base if pos == "in" and g == "ch"}
    any_mid = {rest for rest, g, pos in base if pos == "in"}
    mid_lengths = {len(rest) for rest, g, pos in base if g == "y" and pos == "in"}
    for group in ("Shuffled y", "Changed ch"):
        rows = [rest for (rest, g, pos), (_, new, _) in zip(base, planted, strict=True)
                if new == "y" and pos == "line" and (g == "y") == (group == "Shuffled y")
                and len(rest) in mid_lengths]
        print(f"| {name} | {group} | {len(rows)} | {sum(r not in any_mid for r in rows)} | "
              f"{sum(r in mid for r in rows)} |")


print("# T631 · After the failed plant\n")
print("Only opening y-tokens with matched remainder lengths in the positive controls.\n")
print("| Reading | Source | Tokens | No in-line remainder match at all | In-line ch match |")
print("|---|---|---:|---:|---:|")
for name, lines in read().items():
    diagnose(name, t375.tokens(later(lines), "start"))
