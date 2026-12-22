"""T750, added after the failed gate: power by raise size over 200 copies, and how well the bands match length.
Reads stratum mark totals and gap counts only. Usage: t750_after.py REPO BIBLES SCRIPTS DL OUTDIR"""
import json
from pathlib import Path
from random import Random
from statistics import fmean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t750_length as G

RAISES = (1.0, 1.3, 1.35, 1.4, 1.45, 1.5)
COPIES = 200


def main(argv):
    repo, dl, out = Path(argv[1]), Path(argv[4]), Path(argv[5])
    res = {}
    for reader in G.READERS:
        _, _, records, _ = G.load(repo, dl, reader)
        pages = [G.strata(r) for r in records]
        power = []
        for factor in RAISES:
            rng = Random(G.SEED)
            copies = [G.raised_copy(pages, rng, factor) for _ in range(COPIES)]
            power.append(dict(raised=factor, ratio=fmean(r for r, _ in copies),
                              detected=sum(low > 1 for _, low in copies) / COPIES))
        res[reader] = dict(power=power, matching=G.matching(records))
    (out / "after.json").write_text(json.dumps(res, indent=1))

    md = ["# T750: added after the failed gate", "",
          "No observed ratio is computed. Stratum mark totals and gap counts only.", "",
          f"## Power by raise size, all pages ({COPIES} exchanged copies)", "",
          "| Reading | Rate raised by | Mean ratio shown | Share detected |", "|---|---:|---:|---:|"]
    md += [f"| {r} | {p['raised']:.2f} | {p['ratio']:.3f} | {p['detected']:.3f} |" for r in G.READERS for p in res[r]["power"]]
    md += ["", "## Band match: usable gaps per line", "",
           "| Band | Reading | Long final lines | Alone in stratum | Their mean gaps | Stratum-mates' mean gaps |",
           "|---|---|---:|---:|---:|---:|"]
    for b in G.BANDS:
        for r in G.READERS:
            m = res[r]["matching"][b]
            md.append(f"| {b} | {r} | {m['lines']} | {m['alone']} | {G.fmt(m['final'], 2)} | {G.fmt(m['others'], 2)} |")
    (out / "after.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv)
