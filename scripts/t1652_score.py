"""T1652 step 4: the stratified q-next gap after sh/ch twins. Method: results/t1652/plan.md.

Usage: t1652_score.py DL [OUT]
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1652_lib as lib  # noqa: E402


def one_cell(rows):
    """The same tokens with place ignored, for the null of the unstratified gap."""
    return [(t, 0, 0, sh, q, lang) for t, _, _, sh, q, lang in rows]


def reading(rows):
    result = lib.test(rows)
    flat = lib.test(one_cell(rows))
    excess = result["stratified"] - result["null_mean"]
    excess_flat = flat["stratified"] - flat["null_mean"]
    result["verdict"] = lib.verdict(result)
    result["within_twin"] = {"stratified": excess, "unstratified": excess_flat,
                             "share": excess / excess_flat if excess_flat > 0 else None,
                             "unstratified_null_mean": flat["null_mean"], "unstratified_p": flat["p"]}
    return result


def breakdown(rows):
    groups = lib.grouped(rows)
    out = {"all": reading(rows)}
    out["cells"] = [{"bin": b1, "next_bin": b2, "sh": c[0], "ch": c[1], "q_after_sh": c[2], "q_after_ch": c[3]}
                    for (b1, b2), c in lib.cells(groups).items()]
    for key, field in (("by_bin", 1), ("by_next_bin", 2)):
        out[key] = [lib.gaps(lib.grouped([r for r in rows if r[field] == b])) for b in range(lib.BINS)]
    out["currier"] = {lang: reading([r for r in rows if r[5] == lang]) for lang in sorted({r[5] for r in rows})}
    return out


def pt(value):
    return "-" if value is None else f"{100 * value:+.2f}"


def ratio(value):
    return "-" if value is None else f"{value:.3f}"


def markdown(data, control):
    md = ["# T1652 score", "", "Gaps are share of next words starting with q after sh minus after ch, in points.", ""]
    md += ["## Deciding values", "", "| Reading | Tokens sh / ch | q after sh / ch | Unstratified | Stratified | Share "
           "| Null mean | p | Rule reads |", "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
    for name, d in data.items():
        r = d["all"]
        read = r["verdict"] if control[name]["gate"] else "control-failed"
        md.append(f"| {name} | {r['sh']} / {r['ch']} | {r['q_after_sh']} / {r['q_after_ch']} | "
                  f"{pt(r['unstratified'])} | {pt(r['stratified'])} | {ratio(r['share'])} | {pt(r['null_mean'])} | "
                  f"{r['p']:.4f} | {read} |")
    md += ["", "## Within twin types (not deciding, added after the control)", "",
           "Each gap minus its null mean, which is the part that twin types give with the labels permuted.", "",
           "| Reading | Unstratified | Stratified | Share |", "|---|---:|---:|---:|"]
    for name, d in data.items():
        w = d["all"]["within_twin"]
        md.append(f"| {name} | {pt(w['unstratified'])} | {pt(w['stratified'])} | {ratio(w['share'])} |")
    md += ["", "## Currier language (not deciding)", "",
           "| Reading | Language | Tokens sh / ch | Unstratified | Stratified | Share | Null mean | p |",
           "|---|---|---:|---:|---:|---:|---:|---:|"]
    for name, d in data.items():
        for lang, r in d["currier"].items():
            md.append(f"| {name} | {lang} | {r['sh']} / {r['ch']} | {pt(r['unstratified'])} | {pt(r['stratified'])} | "
                      f"{ratio(r['share'])} | {pt(r['null_mean'])} | {r['p']:.4f} |")
    for name, d in data.items():
        md += ["", f"## {name} by one word's bin (not deciding)", "",
               "| Bin | Word bin: sh / ch | Gap | Next-word bin: sh / ch | Gap |", "|---:|---:|---:|---:|---:|"]
        for b in range(lib.BINS):
            cols = []
            for g in (d["by_bin"][b], d["by_next_bin"][b]):
                cols += ["-", "-"] if g is None else [f"{g['sh']} / {g['ch']}", pt(g["stratified"])]
            md.append(f"| {b} | " + " | ".join(cols) + " |")
        md += ["", f"## {name} by stratum (not deciding)", "",
               "| Word bin | Next bin | sh | ch | q after sh | q after ch | Gap |", "|---:|---:|---:|---:|---:|---:|---:|"]
        for c in d["cells"]:
            gap = c["q_after_sh"] / c["sh"] - c["q_after_ch"] / c["ch"] if c["sh"] and c["ch"] else None
            md.append(f"| {c['bin']} | {c['next_bin']} | {c['sh']} | {c['ch']} | {c['q_after_sh']} | "
                      f"{c['q_after_ch']} | {pt(gap)} |")
    return "\n".join(md) + "\n"


def main():
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else lib.OUT
    out.mkdir(parents=True, exist_ok=True)
    control = json.loads((lib.OUT / "control.json").read_text())
    data = {}
    for name, pairs in lib.twin_lists().items():
        if control[name]["gate"]:
            data[name] = breakdown(lib.tokens(lib.read(sys.argv[1], name), pairs))
    (out / "score.json").write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    (out / "score.md").write_text(markdown(data, control), encoding="utf-8")


if __name__ == "__main__":
    main()
