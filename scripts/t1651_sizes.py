"""Post-hoc, decides nothing: each ratio with page size taken out. Usage: t1651_sizes.py

Chi-square / df grows as about 1 + (n0 - 1) * rho for pages of n0 units, so rho is comparable
across texts with different page sizes.
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "results/t1651"


def n0(sizes):
    """Mean page size, weighted for unequal pages."""
    total = sum(sizes)
    return (total - sum(n * n for n in sizes) / total) / (len(sizes) - 1)


def main():
    score = json.loads((OUT / "score.json").read_text())
    counts = json.loads((OUT / "counts.json").read_text())
    voynich = [n for _, n in counts["voynich_pages"]]
    pages = {"pliny": voynich, "vulgate": voynich}
    for name, text in counts["cremma"].items():
        pages[name] = [n for n in text["pages"].values() if n >= 20]

    def row(ratio, sizes):
        return dict(ratio=ratio, pages=len(sizes), n0=n0(sizes), rho=(ratio - 1) / (n0(sizes) - 1))

    texts = {name: row(r["ratio"], pages[name]) for name, r in score["texts"].items()}
    for name, r in score["texts"].items():
        assert (len(pages[name]), sum(pages[name])) == (r["pages"], r["units"]), name
    result = dict(voynich=row(score["voynich"], voynich), texts=texts,
                  latin_rho_max=max(t["rho"] for t in texts.values()),
                  latin_below_voynich_rho=sum(t["rho"] < row(score["voynich"], voynich)["rho"] for t in texts.values()))
    (OUT / "sizes.json").write_text(json.dumps(result, indent=1) + "\n")
    print("| Text | ratio | pages | n0 | rho |\n|---|---:|---:|---:|---:|")
    for name, t in sorted([("Voynich", result["voynich"]), *texts.items()], key=lambda i: -i[1]["rho"]):
        print(f"| {name} | {t['ratio']:.3f} | {t['pages']} | {t['n0']:.1f} | {t['rho']:.4f} |")


if __name__ == "__main__":
    main()
