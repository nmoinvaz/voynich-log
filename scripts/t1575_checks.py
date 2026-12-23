"""T1575: compare F912's and T811's numbers with the recount.
Usage: t1575_checks.py DL    (writes results/t1575/checks.csv; exit 1 if a deciding check fails)"""
import csv, filecmp, json, re, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import t1575_map as M  # noqa: E402
import t1575_table as T  # noqa: E402

OLD, MINE = ROOT / "results/t811", ROOT / "results/t1575"
NUMBERED = re.compile(r"f\d+[rv]\d?")
ROWS = []


def check(cid, name, theirs, ours, tol="exact", ok=None):
    ok = theirs == ours if ok is None else ok
    ROWS.append([cid, name, theirs, ours, tol, "note" if cid == "note" else "yes" if ok else "NO"])


def load(path): return json.loads(Path(path).read_text(encoding="utf-8"))


def show(x):
    if isinstance(x, float): return f"{x:.4f}"
    if isinstance(x, list): return " ".join(f"{v:.1f}" if isinstance(v, float) else str(v) for v in x)
    return x


def map_checks():
    mine, theirs = load(MINE / "mapcheck.json"), load(OLD / "mapcheck.json")
    for src, name, cid in (("FG", "FG2a", "D1"), ("CD", "CD2a", "beside")):
        r, t = mine[src], theirs[name]
        want = {row["value"]: row["served"] for row in t["rows"]}
        native = {row["value"]: row["native"] for row in t["rows"]}
        for k in ("rows", "pages", "total", "expected", "counts", "exp_by_pair"):
            for side, ref in (("seven_served", want), ("seven_native", native)):
                check(cid, f"{name} {side[6:]} seven pairs {k}", show(ref[f"seven pairs: {k}"]), show(r[side][k]))
        for k in ("aligned", "unmapped", "agree8", "agree12"):
            check(cid, f"{name} map check {k}", want[f"map check: {k}"], r["map_check"][k])
        conf = want["map check: confusion"]
        check(cid, f"{name} map check confusion table", f"{len(conf)} cells", f"{len(r['map_check']['confusion'])} cells", ok=conf == r["map_check"]["confusion"])
        for k in ("lines", "first_token_skipped", "no_opener"):
            check("beside", f"{name} openers {k}", want[f"openers: {k}"], r["openers"][k])
        classes = want["openers: classes"]
        check("beside", f"{name} openers per class", f"{len(classes)} cells", f"{len(r['openers']['classes'])} cells", ok=classes == r["openers"]["classes"])
        for k in ("sha256", "gap_flags"):
            check("beside", f"{name} served {k}", t[k], r[k])
        check("beside", f"{name} words", t["tokens"], r["para_tokens"])
        check("beside", f"{name} unreadable words", t["unreadable"], r["para_unreadable"])
        for k in ("total", "expected"):
            check("beside", f"{name} loaders' seven pairs {k}", show(t["loaders"][k]), show(r["loaders"][k]))


def row_checks():
    table = load(MINE / "table/table.json")
    theirs = {}
    for line in (OLD / "t811.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("| ") and len(c) == 9 and c[0] in T.ROWS:
            theirs[c[0]] = dict(zl=c[2], gc=c[3], fg=c[4], gc_call=c[7], fg_call=c[8])
    check("D2", "rows in t811.md", len(theirs), len(table["rows"]))
    for k in T.ROWS:
        a, b = theirs[k], table["rows"][k]
        check("D2", f"row {k} FG2a value", a["fg"], b["fg"])
        check("D3", f"row {k} FG2a call", a["fg_call"], b["fg_call"])
        for col, label in (("zl", "ZL value"), ("gc", "GC2a value"), ("gc_call", "GC2a call")):
            check("beside", f"row {k} {label}", a[col], b[col])
    return table


def tally_checks(table):
    s = table["summary"]
    fg, gc = s["FG2a"], s["GC2a"]
    for k, v in (("testable", 44), ("replicates", 39), ("weaker", 5), ("contradicts", 0), ("call", "replicated")):
        check("D4", f"FG2a {k}", v, fg[k])
    check("D4", "FG2a share", "89%", f"{fg['share']:.0%}")
    check("D4", "bar", "80%", "80%", ok=fg["share"] >= .8)
    check("D4", "FG2a weaker rows", "1a 1b 3b 6a 9c", " ".join(s["weaker"]))
    check("D5", "rows replicating in both GC2a and FG2a", 34, s["both"])
    check("D5", "rows replicating in neither", "1b", " ".join(s["neither"]))
    for k, v in (("testable", 42), ("replicates", 38), ("weaker", 3), ("contradicts", 1)):
        check("D5", f"GC2a {k}", v, gc[k])
    check("D5", "GC2a contradicting row", "7b", " ".join(k for k, r in table["rows"].items() if r["gc_call"] == "contradicts"))
    jobs = [line.split() for line in (MINE / "fg/runs.log").read_text().splitlines()]
    check("D6", "FG2a jobs exiting 0", "38 of 38", f"{sum(j[3] == '0' for j in jobs)} of {len(jobs)}")
    check("D6", "FG2a rows not testable or not run (control gates)", 0, fg["not_testable"] + fg["not_run"])
    for f in ("scores.json", "scores.md", "table.md"):
        same = filecmp.cmp(ROOT / "results/t646" / f, MINE / "score_gc" / f, shallow=False)
        check("D7", f"frozen scorer on stored ZL and GC: {f}", "same bytes", "same bytes" if same else "differs", "byte")


def claim_checks(table, dl):
    s, rows = table["summary"], table["rows"]
    check("D8", "rows testable in FG2a only", "4a 11a", " ".join(s["newly_testable"]))
    check("D8", "4a and 11a FG2a calls", "replicates replicates", f"{rows['4a']['fg_call']} {rows['11a']['fg_call']}")
    check("D8", "1f 7b 9b replicate in FG2a, not GC2a", "yes", "yes" if {"1f", "7b", "9b"} <= set(s["fg_only"]) else "no")
    for col, f, m in (("fg", "+0.083", "+0.045"), ("zl", "+0.218", "+0.073")):
        got = re.fullmatch(r"(\S+) \(.*\), M (\S+)", rows["11b"][col])
        check("D8", f"11b {col.upper()} F and M", f"{f} {m}", f"{got[1]} {got[2]}")

    loci = {n: list(M.locus_lines(Path(dl) / "ivtff" / f)) for n, f in (("ZL", "ZL3b-n.txt"), ("FG", "FG2a-n.txt"))}
    labels = {n: [m for m in ls if m[4].startswith("L")] for n, ls in loci.items()}
    check("D8", "FG2a label loci", 98, len(labels["FG"]))
    check("D8", "ZL label loci on numbered folios", 892, sum(bool(NUMBERED.fullmatch(m[1])) for m in labels["ZL"]))
    check("note", "ZL label loci on all pages (fRos included)", 892, len(labels["ZL"]))
    for col, theirs, label in (("fg", 98, "FG2a"), ("zl", 892, "ZL")):
        md = (MINE / "fg/t409.out").read_text() if col == "fg" else (ROOT / "results/t646/zl/t409.md").read_text()
        words = int(re.search(r"^\| ZL \| (\d+) \|", md, re.M)[1])
        check("note", f"{label} label words row 10c scores", theirs, words)

    def between_words(text):
        text = re.sub(r"<!.*?>|<@[^>]*>", "", text).replace("<%>", "").replace("<$>", "").replace("<->", ".").replace("<~>", ".")
        parts = re.split(r"([.,])", re.sub(r"<[^>]*>", "", M.plain(text)))
        words = [i for i, p in enumerate(parts) if p not in ".," and p.strip()]
        return sum(parts[b - 1] == "," for _, b in zip(words, words[1:]))

    for n, theirs in (("FG", 4), ("ZL", 2460)):
        got = sum(between_words(m[5]) for m in loci[n] if m[4].startswith("P") and NUMBERED.fullmatch(m[1]))
        check("beside", f"{n} uncertain spaces", theirs, got)
    mine = load(MINE / "mapcheck.json")
    check("beside", "CD2a pages lacking a language tag", 66, mine["CD"]["pages_tagged_in_zl_not_here"])
    exits = {j[0]: j[2:4] for j in (line.split() for line in (MINE / "cd/runs.log").read_text().splitlines())}
    for job, code in (("t611", "1"), ("t630", "1")):
        check("beside", f"CD2a {job} exit code", code, exits[job][1])
    for job in ("t434b", "t611", "t630"):
        same = filecmp.cmp(OLD / "cd" / f"{job}.out", MINE / "cd" / f"{job}.out", shallow=False)
        check("beside", f"CD2a {job}.out against T811's", "same bytes", "same bytes" if same else "differs", "byte")

    files = [line.split()[1] for line in (MINE / "compare.txt").read_text().splitlines() if line.startswith(("same    fg/", "DIFFERS fg/"))]
    same = [line for line in (MINE / "compare.txt").read_text().splitlines() if line.startswith("same    fg/")]
    check("beside", "FG2a job files identical between two runs", "110 of 112", f"{len(same)} of {len(files)}")
    differ = [line.split()[1] for line in (MINE / "compare.txt").read_text().splitlines() if line.startswith("DIFFERS")]
    check("beside", "files that differ between runs", "fg/t419b.md fg/t419b.out", " ".join(differ))
    seeds = {n: (MINE / "seeds" / n / "t419b.out").read_text() for n in ("0", "1", "2", "3", "4", "0again")}
    check("beside", "T419b with PYTHONHASHSEED=0 twice", "same", "same" if seeds["0"] == seeds["0again"] else "differs")
    for layout in "AB":
        plant = [float(re.findall(rf"^\| {layout} \|.*$", seeds[n], re.M)[0].split("|")[5]) for n in "01234"]
        spread = round(max(plant) - min(plant), 2)
        check("beside", f"T419b planted column {layout}, spread over seeds 0-4", ".01 to .02", f"{spread:.2f}", "spread", .01 <= spread <= .02)

    shared = [p.name for p in sorted((MINE / "fg").glob("*.out")) if (OLD / "fg" / p.name).exists()]
    off = [f for f in shared if not filecmp.cmp(OLD / "fg" / f, MINE / "fg" / f, shallow=False)]
    check("beside", "FG2a job stdout files differing from T811's", "t419b.out at most", " ".join(off) or "none", "byte", set(off) <= {"t419b.out"})
    for f in ("t219.out", "t225.out"):
        check("beside", f"{f} against T811's", "same bytes", "differs" if f in off else "same bytes", "byte")

    ztext = {"t383a plant, ZL": ROOT / "results/t646/zl/t383a.md", "t383a plant, GC2a": ROOT / "results/t646/gc/t383a.md",
             "t383a plant, FG2a": MINE / "fg/t383a.out"}
    for name, path in ztext.items():
        check("beside", name, "fails", "fails" if "'voynich_plant': False" in path.read_text() else "passes")
    cell = re.search(r"^\| IT A \| M2 i-run vs frame \|.*\| (\w+) \|$", (MINE / "fg/t419d.out").read_text(), re.M)[1]
    check("beside", "t419d IT2a i-run cell in A", "FAIL", cell)
    check("beside", "t630 required controls, served FG2a", "False", re.search(r"Required controls pass: (\w+)", (MINE / "fg/t630.out").read_text())[1])
    check("beside", "F790's 7b in T646's scorer", "contradicts", load(ROOT / "results/t646/scores.json")["7b"]["GC"]["call"])

    git = lambda *a: subprocess.run(["git", "-C", str(ROOT), *a], check=True, capture_output=True, text=True).stdout.split()
    early = git("ls-tree", "-r", "--name-only", "f9f3ea28", "results/t811")
    check("beside", "map check committed before any item output", "yes",
          "yes" if early and not any("/fg/" in f for f in early) else "no", "commit order")
    changed = git("diff", "--name-only", "--diff-filter=M", "3cba6270", "339c71fc", "--", "scripts", "solver")
    check("beside", "scripts modified between T646's and T811's results", 0, len(changed))


def main():
    dl = sys.argv[1]
    map_checks()
    table = row_checks()
    tally_checks(table)
    claim_checks(table, dl)
    with open(MINE / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "name", "T811", "recount", "tolerance", "pass"])
        w.writerows(ROWS)
    deciding = [r for r in ROWS if r[0].startswith("D")]
    bad = [r for r in ROWS if r[5] == "NO"]
    print(f"{len(ROWS)} checks, {len(deciding)} deciding, {len(deciding) - sum(r[5] == 'NO' for r in deciding)} deciding pass")
    for r in bad: print("NO", r[:4])
    sys.exit(any(r[0].startswith("D") for r in bad))


if __name__ == "__main__":
    main()
