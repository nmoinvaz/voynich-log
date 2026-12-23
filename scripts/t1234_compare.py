"""Judge the T1234 counts against T624's published table. Usage: REPO OUT"""
import csv
import json
import os
import re
import sys

PUBLISHED = "results/t624/t624.md"
EXACT = ("cores", "pairs", "ties", "reversals", "share")
DRAWN = ("null_mean", "upper_p", "lower_p")


def published(repo):
    """{reading: (line number, {quantity: text})} from T624's result table."""
    out = {}
    with open(os.path.join(repo, PUBLISHED), encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            m = re.match(r"\| (ZL|IT)\S+ \|(.*)\|", line)
            if m:
                cells = [c.strip() for c in m[2].split("|")]
                out[m[1]] = n, dict(zip(EXACT + DRAWN, cells))
    assert sorted(out) == ["IT", "ZL"], out
    return out


def judge(quantity, text, res):
    """(mine as printed, tolerance, passes)"""
    if quantity in ("cores", "pairs", "ties", "reversals"):
        return str(res[quantity]), 0, res[quantity] == int(text)
    mine = f"{res[quantity]:.4f}"
    tol = res.get("tol_" + quantity, 0)
    return mine, tol, abs(float(mine) - float(text)) <= tol + 1e-12


def check(table, readings):
    rows = []
    for name, (line, values) in table.items():
        for quantity, text in values.items():
            mine, tol, ok = judge(quantity, text, readings[name])
            rows.append((name, quantity, text, mine, f"{tol:.6f}", "pass" if ok else "fail",
                         f"{PUBLISHED}:{line}"))
    return rows


def failures(table, readings):
    return [(r[0], r[1]) for r in check(table, readings) if r[5] == "fail"]


def negative_controls(table, readings):
    """Start from a table of my own values, so the control holds whatever the verdict."""
    own = {name: (line, {q: judge(q, text, readings[name])[0] for q, text in values.items()})
           for name, (line, values) in table.items()}
    assert not failures(own, readings)
    line, values = own["ZL"]
    res = readings["ZL"]
    for quantity, moved in (("cores", str(res["cores"] + 1)),
                            ("null_mean", f"{res['null_mean'] + 4 * res['tol_null_mean']:.4f}")):
        bad = {**own, "ZL": (line, {**values, quantity: moved})}
        assert failures(bad, readings) == [("ZL", quantity)], quantity
    return "a count changed by 1 and a null mean moved by 4 tolerances both fail"


def main():
    repo, out = sys.argv[1:]
    with open(os.path.join(out, "counts.json"), encoding="utf-8") as fh:
        result = json.load(fh)
    table = published(repo)
    rows = check(table, result["judged"])
    for name, res in result["judged"].items():
        ok = res["draws_min"] > res["reversals"]
        rows.append((name, "no draw as low as the text", "yes", "yes" if ok else "no", "0",
                     "pass" if ok else "fail", "results/t624/README.md:4"))
        deficit = res["lower_p"] <= .01
        rows.append((name, "lower p <= .01", "yes", "yes" if deficit else "no", "0",
                     "pass" if deficit else "fail", f"{PUBLISHED}:15"))
    with open(os.path.join(out, "checks.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(("reading", "quantity", "published", "mine", "tolerance", "verdict", "file_line"))
        w.writerows(rows)
    lines = [f"negative controls: {negative_controls(table, result['judged'])}",
             f"judged failures: {[(r[0], r[1]) for r in rows if r[5] == 'fail']}",
             f"blind failures: {failures(table, result['blind'])}"]
    lines += [f"{flip} failures: {failures(table, res)}" for flip, res in result["flips"].items()]
    with open(os.path.join(out, "compare.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
