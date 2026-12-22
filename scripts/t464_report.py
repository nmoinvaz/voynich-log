"""T464: merge label-run jsons into results/t464/t464.md. Usage: t464_report.py REPO BIBLES WORK DL OUT_DIR [exploratory]"""
import json, sys
from pathlib import Path

def load(out, stage):
    rows = []
    for f in sorted(out.glob(f"{stage}_*.json")): rows += json.load(open(f))
    return rows

if __name__ == "__main__":
    out = Path(sys.argv[5]); expl = len(sys.argv) > 6
    if expl: out = out / "exploratory"
    ctl = json.load(open(out.parent / "controls.json" if expl else out / "controls.json"))
    grid, prod, rerun, running = (load(out, s) for s in ("grid", "product", "rerun", "running"))
    d = next(r for r in grid if r["name"] == "default")
    L = ["# T464(a) label slots" + (" (EXPLORATORY: controls failed, not a scored result)" if expl else ""), "",
         f"Controls: C1 {ctl['c1']}, C2 {ctl['c2']}. Real labels: M1 .891 (type share), .726 (token share), words .850.", "",
         "## Default and one-at-a-time grid", "", "| Setting | seeds | M1 mean | min-max | token share | word type share | reaches .80 |", "|---|---:|---:|---:|---:|---:|---|"]
    for r in sorted(grid, key=lambda r: -r["M1"]):
        L.append(f"| {r['name']} | {r['seeds']} | {r['M1']:.3f} | {r['M1_min']:.3f}-{r['M1_max']:.3f} | {r['tok']:.3f} | {r['word']:.3f} | {'yes' if r['M1'] >= .8 else 'no'} |")
    L += ["", "## Product search (300 random settings, 4 seeds)", "", f"max M1 {max(r['M1'] for r in prod):.3f}; min {min(r['M1'] for r in prod):.3f}; settings reaching .80: {sum(r['M1'] >= .8 for r in prod)} of {len(prod)}; with length forced: "
          f"{sum(r['M1'] >= .8 for r in prod if r['setting']['force_len'])} of {sum(1 for r in prod if r['setting']['force_len'])}; with length free: {sum(r['M1'] >= .8 for r in prod if not r['setting']['force_len'])} of {sum(1 for r in prod if not r['setting']['force_len'])}.", "",
          "Top 5 rerun at 30 seeds:", "", "| Setting | M1 mean | min-max |", "|---|---:|---:|"]
    for r in sorted(rerun, key=lambda r: -r["M1"]): L.append(f"| {r['setting']} | {r['M1']:.3f} | {r['M1_min']:.3f}-{r['M1_max']:.3f} |")
    L += ["", "## Same generator filling real running-text lines (real word lengths forced)", "", "Real running text: whole book .716; 860 random words .784 (sd .014).", "", "| Setting | whole-book type share | 860 random words |", "|---|---:|---:|"]
    for r in sorted(running, key=lambda r: r["name"]): L.append(f"| {r['name']} | {r['whole']:.3f} | {r['r860']:.3f} |")
    # by-length-free contrast
    (out / "t464.md").write_text("\n".join(L) + "\n"); print("\n".join(L))
