"""T1034: compare the recount with T852's published files.

Usage: t1034_compare.py DL WT OUT
Reads the recount's files in OUT, OUT/naive, OUT/precise, OUT/precise60 and the two upstream
refits, and writes OUT/checks.csv. 'pass' and 'FAIL' judge the reading T852 published. 'differs'
marks where another reading of the same rule departs from it.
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


def differing(a, b):
    """(quire, unit) pairs whose table entry differs."""
    return [(q, u) for q in sorted(set(a) | set(b)) for u in sorted(set(a.get(q, {})) | set(b.get(q, {})))
            if a.get(q, {}).get(u, "?") != b.get(q, {}).get(u, "?")]


def keyed(changes):
    return {(r["quire"], r["page"], r["locus"], r["word"]): r for r in changes}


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

    naive_tables, naive_totals = load(out / "naive/tables.json"), load(out / "naive/totals.json")
    precise_tables, precise_totals = load(out / "precise/tables.json"), load(out / "precise/totals.json")
    exact_tables = load(out / "tables_exact_count.json")
    up312, up310 = load(out / "upstream_py3.14.json"), load(out / "upstream_py3.10.json")
    for name, a, b, where in (
            ("upstream T442b on 3.14 against my tables", up312["tables"], tables, "upstream_py3.14.json"),
            ("upstream T442b on 3.10 against my plain-sum tables", up310["tables"], naive_tables,
             "upstream_py3.10.json"),
            ("exact-count tables against plain-sum tables", exact_tables, naive_tables, "tables_exact_count.json"),
            ("60-digit against 40-digit tables", load(out / "precise60/tables.json"), precise_tables,
             "precise/tables.json")):
        check(name + ": differing units", 0, len(differing(a, b)), "results/t1034/" + where)
    for k in ("changed", "lost", "gained", "spelled"):
        check("upstream T442b on 3.14: " + k, totals[k], up312[k], "results/t1034/upstream_py3.14.json")
        check("upstream T442b on 3.10: " + k, naive_totals[k], up310[k], "results/t1034/upstream_py3.10.json")

    unit_lines = {(r["quire"], r["native"]): n for n, r in enumerate(rows(t852 / "units.csv"), 2)}
    change_lines = {(r["quire"], r["page"], r["number"], r["word"]): n
                    for n, r in enumerate(rows(t852 / "changes.csv"), 2)}
    published_keys = keyed(changes)
    for name, folder, other_tables, other_totals in (
            ("plain sum, as before Python 3.12", "naive", naive_tables, naive_totals),
            ("40-digit comparisons", "precise", precise_tables, precise_totals)):
        for k in ("changed", "lost", "gained", "unreadable", "spelled"):
            check(f"{name}: {k}", totals[k], other_totals[k], f"results/t1034/{folder}/totals.json", bad="differs")
        for q, u in differing(tables, other_tables):
            line = unit_lines.get((q, u))
            check(f"{name}: unit {u} in fold {q}", tables[q].get(u, "?"), other_tables[q].get(u, "?"),
                  f"results/t852/units.csv:{line}" if line else f"results/t1034/{folder}/tables.json", bad="differs")
        other = keyed(rows(out / folder / "changes.csv"))
        check(f"{name}: changes T852 does not list", 0, len(set(other) - set(published_keys)),
              f"results/t1034/{folder}/changes.csv", bad="differs")
        for key in sorted(set(published_keys) - set(other)):
            r = published_keys[key]
            check(f"{name}: occurrence {r['page']}.{r['locus']} word {r['word']}", KIND[r["kind"]], "same",
                  f"results/t852/changes.csv:{change_lines[key]} dl/ivtff/{r['source']}", bad="differs")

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
