"""T1034: compare the recount with T852's published files.

Usage: t1034_compare.py DL WT OUT
Reads the recount's files in OUT (and OUT/precise), writes OUT/checks.csv.
"""
import collections, csv, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1034_recount as R  # noqa: E402

KIND = {"lost": "loss", "gained": "gain", "spelled": "spelling"}
CHECKS = []


def rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def check(name, expected, got, where, bad="FAIL"):
    CHECKS.append(dict(check=name, expected=expected, got=got, verdict="pass" if expected == got else bad,
                       where=where))


def same_rows(name, expected, got, where):
    """Compare row lists in order. Every differing row gets its own line."""
    check(name + " row count", len(expected), len(got), where)
    wrong = [(n, a, b) for n, (a, b) in enumerate(zip(expected, got), 2) if a != b]
    check(name + " differing rows", 0, len(wrong), where)
    for n, a, b in wrong:
        check(name + " row", json.dumps(a), json.dumps(b), f"{where}:{n}")


def states(text, quire, tables):
    out = collections.defaultdict(list)
    for (page, num), (_, ws) in sorted(text.items()):
        q = quire.get(page)
        if not q: continue
        for j, w in enumerate(ws, 1):
            a = R.render(w, tables["full"]) is not None
            b_word, a_word = R.render(w, tables[q]), R.render(w, tables["full"])
            b = b_word is not None
            kind = "same" if a_word == b_word else "loss" if not b else "gain" if not a else "spelling"
            out[q].append([page, str(num), str(j), str(int(a)), str(int(b)), kind])
    return out


def main():
    R.low_priority()
    dl, wt, out = map(Path, sys.argv[1:4])
    t852 = wt / "results/t852"
    totals, tables = load(out / "totals.json"), load(out / "tables.json")
    text = {r: R.read(dl / "ivtff" / f) for r, f in R.FILES.items()}
    quire = {r["page"]: r["ref_Q"] for r in rows(wt / "results/t786/pages.csv")}
    gc = text["GC"]

    for n, r in enumerate(rows(t852 / "sources.csv"), 2):
        check(f"input sha256 {r['reading']}", r["sha256"], totals["input_sha256"][r["reading"]],
              f"results/t852/sources.csv:{n}")
    inv = rows(t852 / "inventory.csv")[0]
    mine = dict(lines=len(gc), words=totals["words"], untagged_lines=sum(not quire.get(k[0]) for k in gc),
                untagged_words=totals["untagged"], training=totals["pairs"], sampled=totals["sampled"],
                sample_sha256=totals["sample_sha256"])
    for k, v in mine.items():
        check("inventory " + k, inv[k], str(v), "results/t852/inventory.csv:2")
    same_rows("panel map", [[r["panel"], r["quire"]] for r in rows(t852 / "panels.csv")],
              [[p, q] for p, q in sorted(quire.items())], "results/t852/panels.csv")
    archived = load(wt / "results/t442/t442b_tables.json")["GC"]
    check("full table units differing from the archived table", 0,
          sum(archived.get(u, "?") != tables["full"].get(u, "?") for u in set(archived) | set(tables["full"])),
          "results/t442/t442b_tables.json")
    gate = rows(t852 / "gate.csv")[0]
    for k, v in (("mapped", totals["mapped"]), ("words", totals["tagged"]), ("unreadable", totals["unreadable"])):
        check("gate " + k, gate[k], str(v), "results/t852/gate.csv:2")

    folds = rows(out / "folds.csv")
    check("training pairs on a held-out quire", 0, sum(int(r["leaked"]) for r in folds), "results/t1034/folds.csv")
    same_rows("folds", rows(t852 / "folds.csv"),
              [{k: v for k, v in r.items() if k != "leaked"} for r in folds], "results/t852/folds.csv")
    for r in folds:
        if r["words"] == "0":
            check(f"fold {r['quire']} with no words keeps the full table", True,
                  tables[r["quire"]] == tables["full"], "results/t1034/tables.json")

    score = rows(out / "score.csv")
    wanted = []
    for r in score:
        changed = sum(int(r[k]) for k in ("spelled", "lost", "gained"))
        wanted.append([r["quire"], r["words"], r["unreadable"], r["spelled"], r["lost"], r["gained"], str(changed),
                       f"{100 * changed / int(r['words']):.6f}" if int(r["words"]) else ""])
    sums = [str(sum(int(r[i]) for r in wanted)) for i in range(1, 7)]
    wanted.append(["all", *sums, f"{100 * int(sums[-1]) / int(sums[0]):.6f}"])
    same_rows("score", [list(r.values()) for r in rows(t852 / "score.csv")], wanted, "results/t852/score.csv")
    same_rows("units", [list(r.values()) for r in rows(t852 / "units.csv")],
              [list(r.values()) for r in rows(out / "units.csv")], "results/t852/units.csv")
    changes = rows(out / "changes.csv")
    listed = sorted(changes, key=lambda r: (r["quire"], r["page"], int(r["locus"]), int(r["word"])))
    published = [list(r.values()) for r in rows(t852 / "changes.csv")]
    same_rows("changes", published,
              [[r["quire"], r["page"], r["locus"], r["word"], KIND[r["kind"]]] for r in listed],
              "results/t852/changes.csv")
    occurrences = states(gc, quire, tables)
    for q in sorted(occurrences):
        theirs = [list(r.values()) for r in rows(t852 / "folds" / f"{q}.csv")]
        same_rows(f"occurrence states {q}", theirs, occurrences[q], f"results/t852/folds/{q}.csv")

    for name, value, got in (("tagged words", 36663, totals["tagged"]), ("changed", 150, totals["changed"]),
                             ("lost", 41, totals["lost"]), ("gained", 109, totals["gained"]),
                             ("originally unreadable", 685, totals["unreadable"]),
                             ("readable spelling changes", 0, totals["spelled"])):
        check("headline " + name, value, got, "results/t852/README.md")
    quire_c = [r for r in wanted if r[0] == "C"][0]
    check("README quire C", "1440 58 0 1 16 17 1.181", " ".join(quire_c[1:7] + [f"{float(quire_c[7]):.3f}"]),
          "results/t852/README.md")
    check("README changed share", "0.409", f"{float(wanted[-1][7]):.3f}", "results/t852/README.md")
    check("1% call", True, totals["supported_one_percent"], "results/t852/README.md")

    exact = totals["exact_count"]
    for k in ("changed", "lost", "gained", "unreadable", "spelled"):
        check("with the threshold on the exact count: " + k, totals[k], exact[k], "results/t1034/totals.json",
              bad="differs")
    lines = {tuple(r[:4]): n for n, r in enumerate(published, 2)}
    for r in listed:
        if r["under_exact_count"] == "0":
            key = (r["quire"], r["page"], r["locus"], r["word"])
            check("changed only by float rounding", "same", f"{r['kind']} {r['page']}.{r['locus']} word {r['word']}",
                  f"results/t852/changes.csv:{lines[key]} dl/ivtff/{r['source']}", bad="differs")
    exact_tables = load(out / "tables_exact_count.json")
    for n, r in enumerate(rows(t852 / "units.csv"), 2):
        strict = exact_tables[r["quire"]].get(r["native"], "?")
        if strict != r["omitted"]:
            check(f"unit {r['native']} in fold {r['quire']} with the exact count", r["omitted"], strict,
                  f"results/t852/units.csv:{n}", bad="differs")

    precise = load(out / "precise/tables.json")
    ptotals = load(out / "precise/totals.json")
    check("40-digit refit: units differing from the exact-count tables", 0,
          sum(precise[q].get(u, "?") != exact_tables[q].get(u, "?")
              for q in set(precise) | set(exact_tables) for u in set(precise[q]) | set(exact_tables[q])),
          "results/t1034/precise/tables.json")
    for k in ("changed", "lost", "gained", "unreadable", "spelled"):
        check("40-digit refit: " + k, exact[k], ptotals[k], "results/t1034/precise/totals.json")

    broken = {q: [list(r) for r in v] for q, v in occurrences.items()}
    broken["C"][0][4] = str(1 - int(broken["C"][0][4]))
    seen = [list(r.values()) for r in rows(t852 / "folds/C.csv")] != broken["C"]
    check("negative control: one altered state is caught", True, seen, "results/t852/folds/C.csv")

    R.write(out / "checks.csv", "check expected got verdict where".split(), CHECKS)
    print(collections.Counter(c["verdict"] for c in CHECKS))
    for c in CHECKS:
        if c["verdict"] != "pass": print(c)


if __name__ == "__main__":
    main()
