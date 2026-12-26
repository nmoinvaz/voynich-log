"""T1815: per-restart tables (letters recovered, split match, joint, CPU seconds) for the controls and the six ciphers."""
import json
from pathlib import Path

out = Path(__file__).resolve().parents[1] / "results/t1815"
timing = {(t["cipher"], t["seed"], t["restart"]): t["cpu_s"] for t in map(json.loads, (out / "timing.jsonl").read_text().splitlines())}
lines = []
for name, file, label in (("control2", "control2.jsonl", "Control 2: tune cipher, standard letter model"),
                          ("control3", "control3.jsonl", "Control 3: tune cipher, words shuffled")) + tuple(
        (f"c{s}", "scored.jsonl", f"Cipher {s}") for s in range(901, 907)):
    rows = [r for r in map(json.loads, (out / file).read_text().splitlines()) if file != "scored.jsonl" or r["cipher"] == name]
    best = max(r["joint"] for r in rows)
    lines += [f"## {label}", "", "| Solver seed | Restart | Letters recovered | Split match | Joint | CPU s | Highest joint |",
              "|---:|---:|---:|---:|---:|---:|:-:|"]
    for r in rows:
        lines.append(f"| {r['seed']} | {r['restart']} | {r['acc']:.4f} | {r['split_match']:.4f} | {r['joint']:,.1f} "
                     f"| {timing[(name, r['seed'], r['restart'])]:.1f} | {'yes' if r['joint'] == best else ''} |")
    lines.append("")
(out / "restarts.md").write_text("\n".join(lines))
print(f"{len(lines)} lines")
