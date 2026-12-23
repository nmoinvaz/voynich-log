"""Compare t1271 recount.json with the tables of results/t765/t765.md.

    python -I -B scripts/t1271_compare.py T765_MD RECOUNT_JSON OUT_CSV
"""
import csv
import json
import math
import re
import sys
from pathlib import Path

SOURCE = "results/t765/t765.md"
TABLES = {
    "Gate": "gate", "Main test": "main", "Beside: page held only": "page",
    "Beside: first and second": "two", "Beside: words read": "written",
    "Beside: the second glyph": "second",
}
COLUMNS = {
    "gate": ["pairs", "pages", "movable", "null_mean", "null_sd", "needed", "highest", "detected", "false"],
    "main": ["pairs", "movable", "rho", "null_mean", "excess", "interval", "p"],
    "second": ["pairs", "same", "expected", "oe", "p", "mi", "mi_expected", "mi_p"],
}
COLUMNS["page"] = COLUMNS["two"] = COLUMNS["written"] = COLUMNS["main"]


def published(path):
    """(line, table, reading, section, quantity, text) for every number in the tables."""
    table = None
    for no, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            table = next((v for k, v in TABLES.items() if line[3:].startswith(k)), None)
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not table or not line.startswith("|") or cells[0] not in ("ZL3b", "IT2a"):
            continue
        assert len(cells) == 2 + len(COLUMNS[table]), line
        for name, text in zip(COLUMNS[table], cells[2:]):
            if name == "interval":
                lo, hi = text.split(" to ")
                yield no, table, cells[0], cells[1], "lo", lo
                yield no, table, cells[0], cells[1], "hi", hi
            else:
                yield no, table, cells[0], cells[1], name, text.split("/")[0]


def places(text):
    return len(text.partition(".")[2])


def judge(res, table, reading, sec, name, text):
    """(mine, kind, tolerance) for one published cell."""
    r = res[reading][sec][table]
    value = float(text)
    half = .5 * 10 ** -places(text)
    draws = 10000
    if table == "gate":
        if name in ("detected", "false"):
            q = r["q" if name == "detected" else "a"]
            return 20 * q, "draw", 3 * math.sqrt(20 * q * (1 - q)) + half
        if name == "null_sd":
            return r[name], "draw", 3 * r[name] / math.sqrt(2 * draws) + half
        if name == "needed":
            density = .02 / (r["q96"] - r["q94"])
            return r[name], "draw", 3 * math.sqrt(.05 * .95 / draws) / density + half
    if name in ("lo", "hi"):
        return r[name], "draw", 3 * r[name + "_sd"] + half
    if name in ("p", "mi_p"):
        return r[name], "draw", 3 * math.sqrt(r[name] * (1 - r[name]) / draws) + half
    if table == "second" and name in ("expected", "oe") and f"{r[name]:.{places(text)}f}" != text:
        se = r["same_sd"] / math.sqrt(draws)
        if name == "oe":
            se *= r["same"] / r["expected"] ** 2
        return r[name], "draw (reviewed code)", 3 * se + half
    if name == "mi":
        return r[name], "exact", half
    if name == "mi_expected":
        return r[name], "draw", 3 * r["mi_sd"] / math.sqrt(draws) + half
    return r[name], "exact", half


def decides(table, reading, sec, name):
    if table in ("main", "gate"):
        return True
    return table == "second" and reading == "ZL3b" and sec == "B" and name in (
        "pairs", "same", "expected", "oe", "p")


def compare(res, cells):
    rows = []
    for no, table, reading, sec, name, text in cells:
        mine, kind, tol = judge(res, table, reading, sec, name, text)
        diff = mine - float(text)
        if tol is None:
            verdict = "not judged"
        else:
            verdict = "match" if abs(diff) <= tol + 1e-12 else "fail"
        rows.append({
            "where": f"{SOURCE}:{no}", "table": table, "reading": reading, "section": sec,
            "quantity": name, "published": text, "mine": f"{mine:.6g}", "kind": kind,
            "tolerance": "" if tol is None else f"{tol:.6g}",
            "verdict": verdict,
            "decides": "yes" if decides(table, reading, sec, name) else "no",
        })
    return rows


def call(res, reading):
    """The plan's verdict table applied to my own numbers."""
    a, b = (res[reading][s] for s in "AB")
    pa, pb = a["main"]["p"], b["main"]["p"]
    passed = 20 * a["gate"]["q"] >= 16 and 20 * b["gate"]["q"] >= 16
    if pa < .05 and pb < .05:
        return "form carried", passed
    if not passed:
        return "untestable", passed
    return ("first glyph only" if pa >= .05 and pb >= .05 else "mixed"), passed


def readme_rows(res):
    """Numbers that only the README states; line numbers are README.md's."""
    zl, it = res["ZL3b"], res["IT2a"]
    cells = [
        (34, "ZL3b", "AB", "pairs differing as written", "92", zl["written_differs"]),
        (34, "IT2a", "AB", "pairs differing as written", "27", it["written_differs"]),
        (50, "ZL3b", "A", "upper line opens paragraph, percent", "18", 100 * zl["shares"]["A"]["upper_first"]),
        (50, "ZL3b", "B", "upper line opens paragraph, percent", "24", 100 * zl["shares"]["B"]["upper_first"]),
    ]
    rows = [{
        "where": f"results/t765/README.md:{line}", "table": "text", "reading": reading, "section": sec,
        "quantity": name, "published": text, "mine": f"{mine:.6g}", "kind": "exact", "tolerance": "0.5",
        "verdict": "match" if abs(mine - int(text)) <= .5 else "fail", "decides": "no",
    } for line, reading, sec, name, text, mine in cells]
    for sec, word, share in (("A", "a third", 1 / 3), ("B", "a sixth", 1 / 6)):
        mine = zl["shares"][sec]["stuck"]
        rows.append({
            "where": "results/t765/README.md:48", "table": "text", "reading": "ZL3b", "section": sec,
            "quantity": "openers with no different partner", "published": word, "mine": f"{mine:.6g}",
            "kind": "rounded in words", "tolerance": "0.02",
            "verdict": "match" if abs(mine - share) <= .02 else "fail", "decides": "no",
        })
    return rows


def main(md, recount, out):
    res = json.loads(Path(recount).read_text(encoding="utf-8"))
    cells = list(published(md))
    rows = compare(res, cells)
    bent = [(n, t, r, s, q, f"{float(x) + .05:+.4f}" if q == "excess" else x) for n, t, r, s, q, x in cells]
    caught = sum(x["verdict"] == "fail" for x in compare(res, bent) if x["quantity"] == "excess")
    assert caught == sum(q == "excess" for *_, q, _ in cells), "negative control missed a perturbed value"
    for reading, want in (("ZL3b", "first glyph only"), ("IT2a", "mixed")):
        got, passed = call(res, reading)
        rows.append({
            "where": f"results/t765/README.md:{3 if reading == 'ZL3b' else 7}", "table": "call",
            "reading": reading, "section": "AB", "quantity": "call", "published": want,
            "mine": got + ("" if passed else " (gate failed)"), "kind": "exact", "tolerance": "",
            "verdict": "match" if got == want and passed else "fail", "decides": "yes",
        })
    rows += readme_rows(res)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for flag in ("yes", "no"):
        sub = [x for x in rows if x["decides"] == flag]
        print(f"decides={flag}: {sum(x['verdict'] == 'match' for x in sub)} match, "
              f"{sum(x['verdict'] == 'fail' for x in sub)} fail, "
              f"{sum(x['verdict'] == 'not judged' for x in sub)} not judged")


if __name__ == "__main__":
    main(*sys.argv[1:4])
