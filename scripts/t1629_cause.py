"""Twin counts behind the failed T1629 control, with and without the plant. Exploratory, after the verdict.

Usage: t1629_cause.py DL [--out DIR]
"""
import json
import random
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1622_cause  # noqa: E402
import t1629  # noqa: E402

t1622 = t1629.t1622


def main():
    dl, *rest = sys.argv[1:]
    out = Path(rest[1]) if rest else t1629.ROOT / "results" / "t1629"
    rows = t1629.apply_size(out)
    sys.argv = [sys.argv[0], dl, "--out", str(out)]
    t1622_cause.main()

    data = json.loads((out / "cause.json").read_text())
    template = t1629.load_b(dl)
    pools = t1622.pools_of(template)
    for r in data["tables"]:
        table = t1622.draw_table(pools, random.Random(f"{t1629.SEED}:control:{r['table']}"))
        text = t1622.generate(table, template, "reset")
        r["text_words"] = t1629.distinct(text)
        r["twins_unplanted"] = len(t1622.t1600.twins(t1622.t1600.mid_counts(text))["ch"])
    data["enough_twins_unplanted"] = sum(r["twins_unplanted"] >= t1622.t1600.MIN_PAIRS for r in data["tables"])
    t1622.dump(out, "cause.json", data)

    median = {k: statistics.median(r[k] for r in data["tables"])
              for k in ("text_words", "twins_in_table", "twins", "twins_unplanted")}
    md = (out / "cause.md").read_text(encoding="utf-8").replace("# T1622:", "# T1629:", 1)
    md = md.replace("| Distinct words |", "| Distinct words in table |", 1)
    md += "\n".join([
        "", f"## Before and after the plant ({rows} rows)", "",
        "Positions are not read here. Unplanted is the same draw before the `ch` cells move right.", "",
        f"Unplanted tables with 5 or more twin pairs: {data['enough_twins_unplanted']} of {t1622.CONTROLS}. "
        f"Medians: {median['text_words']:,.1f} distinct words in the planted text, {median['twins_in_table']} ch/sh "
        f"twins in the table, {median['twins']} twin pairs planted, {median['twins_unplanted']} unplanted.", "",
        "| Table | Distinct words in planted text | Twin pairs planted | Twin pairs unplanted |",
        "|---:|---:|---:|---:|"]
        + [f"| {r['table']} | {r['text_words']:,} | {r['twins']} | {r['twins_unplanted']} |" for r in data["tables"]]
    ) + "\n"
    (out / "cause.md").write_text(md, encoding="utf-8")


if __name__ == "__main__":
    main()
