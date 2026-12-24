"""Turn on one blind choice at a time and count the later-line rows that leave the target."""
import csv
import t1722_load
from t1722_load import ALL_CHOICES, CHOICES, IDS, ROOT, load
from t1722_count import OUT, split_filter, table, vocabularies, z

def target():
    text = (ROOT / "results/t652/t652.md").read_text().split("## Openings")[1].split("## Adjacent")[0]
    rows = {}
    for line in text.splitlines():
        c = [s.strip().replace("−", "-") for s in line.split("|")[1:-1]]
        if len(c) == 8 and c[1] == "Later":
            rows[c[0], c[2]] = c[3:]
    return rows

def recount(admitted):
    data = {w: load(w) for w in IDS}
    voc = vocabularies(data)
    rows, lines = {}, 0
    for w in admitted:
        later = [r["init"] for r in split_filter(w, data[w], voc)[0] if not r["first"]]
        lines += len(later)
        for a, (total, o, e, v) in table(later).items():
            rows[w, a] = [str(total), str(o), "%.3f" % e, "%.3f" % (o / e), "%+.3f" % z(o, e, v)]
    return lines, rows

def main():
    want = target()
    admitted = sorted({w for w, _ in want}, key=IDS.index)
    out = []
    for name in ("none",) + ALL_CHOICES[:-2] + ("all",):
        CHOICES.clear()
        CHOICES.update(ALL_CHOICES if name == "all" else () if name == "none" else (name,))
        lines, rows = recount(admitted)
        differ = sum(rows.get(k) != want.get(k) for k in set(rows) | set(want))
        out.append([name, lines, len(want), differ])
    with open(OUT / "causes.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("choice later_lines target_rows rows_differing".split())
        w.writerows(out)
    print((OUT / "causes.csv").read_text(), end="")

if __name__ == "__main__":
    main()
