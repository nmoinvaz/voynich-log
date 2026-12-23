from pathlib import Path
root = Path(__file__).resolve().parents[2]
out = []
def rows(p):
    return [l for l in p.read_text().splitlines() if l.startswith(("| Latin", "| Voynich"))]
for t in ("ZL3b", "IT2a"):
    old, new = (rows(root / d / f"t376_{t}-n.md") for d in ("results/t376", "results/t1032/replay"))
    assert len(old) == len(new) == 13
    out += [f"\n### results/t376/t376_{t}-n.md\n", "Cells are n / written / best / second / call.\n", "| Row | Logged | Replayed | Match |", "|---|---|---|---|"]
    for a, b in zip(old, new):
        ca, cb = ([x.strip().replace("`", "") for x in l.strip("|").split("|")] for l in (a, b))
        out.append(f"| {ca[0]}, {ca[1]} | {' / '.join(ca[2:])} | {' / '.join(cb[2:])} | {'yes' if a == b else 'NO'} |")
p = root / "results/t1032/README.md"
p.write_text(p.read_text().replace("@TABLES@", "\n".join(out).strip()))
