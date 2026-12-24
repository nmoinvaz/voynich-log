"""Why the T1622 control failed, counted from its own 20 tables. Exploratory, after the verdict.

Usage: t1622_cause.py DL [--out DIR]
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1622  # noqa: E402


def main():
    dl, *rest = sys.argv[1:]
    out = Path(rest[1]) if rest else t1622.ROOT / "results" / "t1622"
    control = json.loads((out / "control.json").read_text())
    template = t1622.currier_b(dl)
    pools = t1622.pools_of(template)
    rows = []
    for k in range(t1622.CONTROLS):
        rnd = random.Random(f"{t1622.SEED}:control:{k}")
        table = t1622.place_ch_right(t1622.draw_table(pools, rnd), rnd)
        words = {"".join(c) for row in table for c in row}
        counts = t1622.t1600.mid_counts(t1622.generate(table, template, "reset"))
        planted = control["planted"][k]
        twins = len(t1622.t1600.twins(counts)["ch"])
        if twins != planted["twins"]:
            raise ValueError(f"table {k}: {twins} twin pairs, control has {planted['twins']}")
        rows.append({"table": k, "words": len(words),
                     "ch_words": sum(w.startswith("ch") for w in words),
                     "sh_words": sum(w.startswith("sh") for w in words),
                     "twins_in_table": sum(w.startswith("ch") and "sh" + w[2:] in words for w in words),
                     "twins": twins,
                     "three_checks": "checks" in planted and all(planted["checks"].values())})
    observed = t1622.t1600.mid_counts(template)
    data = {"currier_b": {"types": len({w for _, _, ws in template for w in ws}),
                          "twins": len(t1622.t1600.twins(observed)["ch"])},
            "tables": rows,
            "enough_twins": sum(r["twins"] >= t1622.t1600.MIN_PAIRS for r in rows),
            "three_checks_without_floor": sum(r["three_checks"] for r in rows)}
    t1622.dump(out, "cause.json", data)
    md = ["# T1622: why the control failed (exploratory)", "",
          f"Currier B: {data['currier_b']['types']:,} word types, {data['currier_b']['twins']} ch/sh twin pairs.", "",
          f"Planted tables with 5 or more twin pairs: {data['enough_twins']} of {t1622.CONTROLS}. "
          f"Passing the three checks with no twin floor: {data['three_checks_without_floor']} of {t1622.CONTROLS}.", "",
          "| Table | Distinct words | ch words | sh words | ch/sh twins in table | Twin pairs (30+ mid tokens) "
          "| Three checks |", "|---:|---:|---:|---:|---:|---:|---|"]
    md += [f"| {r['table']} | {r['words']} | {r['ch_words']} | {r['sh_words']} | {r['twins_in_table']} | {r['twins']} "
           f"| {'yes' if r['three_checks'] else 'no'} |" for r in rows]
    (out / "cause.md").write_text("\n".join(md) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
