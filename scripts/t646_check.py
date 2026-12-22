"""T646 control: compare each job's ZL output through the wrapper with the stored output of the published run.
A table row counts as returned when the stored file holds the same row. Rows only in the stored file are not misses
when the job leaves them out by design (T326's context rows, T193-T200's other tables).
Usage: t646_check.py RUNDIR OUT.md"""
import json, re, sys
from pathlib import Path

RES = Path(__file__).resolve().parent.parent / "results"
X = {j: (f"{j}.md", f"{j}/{j}.md") for j in "t395 t412b t412c t412d t419b t419d t391 t402 t403 t404 t407 t409".split()}
X |= {j: (f"{j}.out", f"{j}.md") for j in "t219 t225 t332 t367 t369".split()}
X |= {j: (f"{j}.md", f"t434/{j}.md") for j in "t434a t434b t434g t434i t434k t434l".split()}
X |= {"t384b": ("t384b.md", "t384/memorized_ZL3b.md"), "t380": ("t380.md", "t380/t380_ZL3b-n.md"), "t330": ("t330.md", "t330.md"),
      "t358": ("t358.md", "t358_ZL3b-n.md"), "t386": ("t386.md", "t386/copy_runs_zl.md"), "t194": ("t194.out", "t193_200.md"),
      "t375": ("t375.md", "t375/t375_ZL3b-n.corrected.md"), "t377": ("t377.md", "t377/t377_ZL3b-n.md"),
      "t383a": ("t383a.md", "t383/t383a_ZL3b-n.md"), "t611": ("t611.out", "t611/t611.md"), "t636": ("t636.out", "t636/tables.md"),
      "t643": ("t643.out", "t643/tables.md"), "t630": ("t630.md", "t630/t630.md")}


def rows(p):
    return [l.strip() for l in p.read_text(encoding="utf-8").splitlines() if l.strip().startswith(("|", "- ", "Verdict", "**"))]


def close(a, b):
    if isinstance(a, dict): return isinstance(b, dict) and set(a) == set(b) and all(close(a[k], b[k]) for k in a)
    if isinstance(a, list): return isinstance(b, list) and len(a) == len(b) and all(map(close, a, b))
    if isinstance(a, float) or isinstance(b, float): return abs(a - b) <= 1e-9 * max(1, abs(a))
    return a == b


def main():
    run = Path(sys.argv[1]); md = ["# T646 control: the published ZL values through the wrapper\n",
        "| Job | Rows printed | Same as stored | Returned |", "|---|---:|---:|---|"]; bad = []
    for j, (new, old) in sorted(X.items()):
        if not (run / new).exists() or (run / new).stat().st_size == 0: md.append(f"| {j} | - | - | not run |"); continue
        a, b = rows(run / new), set(rows(RES / old)); miss = [l for l in a if l not in b]
        md.append(f"| {j} | {len(a)} | {len(a) - len(miss)} | {'yes' if not miss else 'see below'} |"); bad += [(j, l) for l in miss]
    for j, olds in (("t327", ["t327_voynich_latin.jsonl"]), ("t327c", ["t327_planted_linestyle.jsonl", "t327_neg1_neg2_neg3.jsonl"])):
        if not (run / f"{j}.out").exists(): continue
        a = [json.loads(l) for l in (run / f"{j}.out").read_text().splitlines() if l.startswith("{")]
        b = [json.loads(l) for o in olds for l in (RES / o).read_text().splitlines() if l.startswith("{")]
        b = {(d["text"], d["lang"], d["pairing"], d["fx"], d["fy"]): d for d in b}
        k = sum(close(d, b.get((d["text"], d["lang"], d["pairing"], d["fx"], d["fy"]))) for d in a)
        md.append(f"| {j} | {len(a)} | {k} | {'yes' if a and k == len(a) else 'see below'} |")
    if bad: md += ["", "Rows that differ from the stored file:", ""] + [f"- `{j}`: {l}" for j, l in bad]
    Path(sys.argv[2]).write_text("\n".join(md) + "\n", encoding="utf-8"); print("\n".join(md))


if __name__ == "__main__":
    main()
