"""T1153: compare the replay with results/t516 and finding F673. Usage: t1153_compare.py
Writes files.csv, compare.csv (every JSON value), tables.md, quoted.md under results/t1153/."""
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD, OUT = ROOT / "results/t516", ROOT / "results/t1153"
NEW = OUT / "replay"
BRANCH = "origin/sprite/t516"
NUMBER = re.compile(r"\d[\d,]*(?:\.\d+)?|\.\d+")


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def old_copy(name):
    if (OLD / name).exists():
        return (OLD / name).read_bytes(), "results/t516"
    blob = subprocess.run(["git", "-C", ROOT, "show", f"{BRANCH}:results/t516/{name}"], capture_output=True, check=True)
    return blob.stdout, BRANCH


def files():
    rows = []
    for name in ["t516.json", "t516.md"] + sorted(p.name for p in NEW.glob("control_*.jsonl")):
        new, (old, where) = (NEW / name).read_bytes(), old_copy(name)
        rows.append((name, where, len(old), len(new), hashlib.sha256(new).hexdigest(), old == new))
    return rows


def write_csv(name, head, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def pct(x):
    return f"{100 * x:.2f}%"


def quoted(r):
    """(what F673 says, its wording, the same rebuilt from the replay)."""
    v, x, n = r["voynich"], r["extra"], r["negative"]
    with_it = [c[k]["purity"] for c in r["control"].values() for k in ("S1", "S2")]
    without = [c[k]["purity"] for c in r["premise"].values() for k in ("S1", "S2")]
    recall = [c[k]["recall"] for c in r["control"].values() for k in ("S1", "S2")]
    cut = lambda s: s[1:] if s.startswith("0.") else s
    out = []
    for L in "AB":
        s = v[L]["S2"]
        out += [(f"{L} mark class", {"A": "A: e l m n r", "B": "B: e ee eee m n p r"}[L], f"{L}: {' '.join(s['class'])}"),
                (f"{L} mark after mark", {"A": ".22%", "B": ".34%"}[L], cut(pct(s["mm"]))),
                (f"{L} word-initial", {"A": "2.27% (A)", "B": "4.22% (B)"}[L], f"{pct(s['initial'])} ({L})")]
    out += [("line an abugida must meet", "2%", f"{200 * r['c']:.0f}%"),
            ("control purity with the tokenizer", "100%", f"{100 * min(with_it):.0f}%"),
            ("control purity without it", "30-78%", f"{100 * min(without):.0f}-{100 * max(without):.0f}%"),
            ("IT2a A word-initial", "A 2.00%", f"A {pct(x['IT2a A']['S2']['initial'])}"),
            ("IT2a B word-initial", "B 4.17%", f"B {pct(x['IT2a B']['S2']['initial'])}")]
    for L, lang in (("Latin", "Latin"), ("Italian", "Italian")):
        s = n[lang]["S2"]
        out += [(f"plain {L} S2 mark after mark", {"Latin": "5.05%", "Italian": ".73%"}[L], cut(pct(s["mm"]))),
                (f"plain {L} S2 word-initial", {"Latin": "10.50%", "Italian": "10.45%"}[L], pct(s["initial"]))]
    # "purity >= 99.4%" is a bound: it holds if the lowest purity clears it
    out += [("control purity bound", ">= 99.4%", ">= 99.4%" if min(with_it) >= .994 else pct(min(with_it)))]
    extra = [("lowest control recall", pct(min(recall))), ("IT2a A word-initial, unrounded", f"{x['IT2a A']['S2']['initial']:.6f}")]
    for L in "AB":
        s = x[f"ZL {L}, runs collapsed (arm B)"]["S2"]
        extra.append((f"collapsed runs {L}", f"MM {pct(s['mm'])}, word-initial {pct(s['initial'])}, class {' '.join(s['class'])}"))
    extra += [("verdict", r["verdict"]), ("S2 passes the 2% line", str(r["pass_by_section"]))]
    return out, extra


if __name__ == "__main__":
    fr = files()
    write_csv("files.csv", ["file", "old copy", "old bytes", "new bytes", "new sha256", "identical"], fr)
    a = dict(leaves(json.loads((OLD / "t516.json").read_text())))
    b = dict(leaves(json.loads((NEW / "t516.json").read_text())))
    cr = [(k, a.get(k), b.get(k), k in a and k in b and repr(a[k]) == repr(b[k])) for k in sorted(a.keys() | b.keys())]
    write_csv("compare.csv", ["key", "results/t516", "replay", "equal"], cr)
    num = [c for c in cr if isinstance(c[1], (int, float)) and not isinstance(c[1], bool)]
    old_md, new_md = ((d / "t516.md").read_text().splitlines() for d in (OLD, NEW))
    md_nums = [len(NUMBER.findall("\n".join(t))) for t in (old_md, new_md)]
    rows = [("files byte-identical", len(fr), sum(f[-1] for f in fr)),
            ("t516.json values", len(cr), sum(c[-1] for c in cr)),
            ("of which numbers", len(num), sum(c[-1] for c in num)),
            ("t516.md lines", max(len(old_md), len(new_md)), sum(x == y for x, y in zip(old_md, new_md))),
            ("t516.md numbers", max(md_nums), md_nums[0] if old_md == new_md else 0)]
    q, extra = quoted(json.loads((NEW / "t516.json").read_text()))
    finding = next(r for r in csv.reader(open(ROOT / "findings.csv")) if r and r[0] == "F673")
    text = " | ".join(finding)
    qr = [(what, said, got, said in text, said == got) for what, said, got in q]
    rows.append(("F673 quoted values", len(qr), sum(r[3] and r[4] for r in qr)))
    with open(OUT / "tables.md", "w") as f:
        f.write("| Compared | Total | Equal |\n|---|---:|---:|\n")
        f.writelines(f"| {a_} | {b_} | {c_} |\n" for a_, b_, c_ in rows)
        f.write("\n| File | Old copy | Bytes | Identical |\n|---|---|---:|---|\n")
        f.writelines(f"| `{n_}` | `{w}` | {s:,} | {'yes' if same else 'NO'} |\n" for n_, w, _, s, _, same in fr)
    with open(OUT / "quoted.md", "w") as f:
        f.write("| F673 value | F673 says | Replay | Equal |\n|---|---|---|---|\n")
        f.writelines(f"| {w} | {s} | {g} | {'yes' if t and e else 'NO'} |\n" for w, s, g, t, e in qr)
        f.write("\n| Not quoted as a number | Replay |\n|---|---|\n")
        f.writelines(f"| {w} | {g} |\n" for w, g in extra)
    print((OUT / "tables.md").read_text())
    print((OUT / "quoted.md").read_text())
