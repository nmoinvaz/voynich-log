"""Judge the recount against T651's published tables.  usage: t1198_compare.py DL OUT"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t1198_recount as rc  # noqa: E402

PUBLISHED = os.path.join(HERE, "..", "results", "t651", "tables.md")
FIELDS = {"paragraphs": "Paragraphs", "F": "F", "R": "Reverse", "p_forward": "p-F",
          "p_orientation": "p-orientation", "D1": "D1", "D2": "D2", "D3": "D3",
          "rate1": "Rate1", "rate2": "Rate2", "rate3": "Rate3"}
AGREE = {"all": "All", "missing": "Missing", "different": "Different", "dropped": "Dropped", "kept": "Kept"}
PROMOTED = {"neither": "Neither", "upper": "Upper-only", "lower": "Lower-only", "both": "Both"}
JUDGED_ROWS = ("GC2a q>ch", "ZL-agree q>ch")
ALTERNATIVES = dict(rc.FIRST, pages="all", read="apostrophe", alt="second", roles="original")


def tables(path):
    out, title = {}, None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("## "):
                title = line[3:].strip()
            elif line.startswith("|") and not line.startswith("| ---"):
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                out.setdefault(title, []).append(cells)
    return {t: [dict(zip(rows[0], r)) for r in rows[1:]] for t, rows in out.items()}


def published():
    """{(row label, field): printed value}"""
    t = tables(PUBLISHED)
    out = {}
    for r in t["Within paragraphs"]:
        label = f"{r['Reading']} {r['Above']}>{r['Below']}"
        out.update({(label, f): r[head] for f, head in FIELDS.items()})
    (agree,), (promoted,) = t["ZL agreement by paragraph"], t["GC2a forward pairs by promoted word"]
    out.update({("agreement", f): agree[head] for f, head in AGREE.items()})
    out.update({("promotions", f): promoted[head] for f, head in PROMOTED.items()})
    return out


def values(result):
    out = {(label, f): str(row[f]) for label, row in result["rows"].items() for f in FIELDS}
    out.update({("agreement", f): str(result["agreement"][f]) for f in AGREE})
    out.update({("promotions", f): str(result["promotions"][f]) for f in PROMOTED})
    return out


def same(field, a, b):
    if field.startswith("p_"):
        return f"{float(a):.1e}" == f"{float(b):.1e}"
    if field.startswith("rate"):
        return f"{float(a):.7f}" == f"{float(b):.7f}"
    return int(a) == int(b)


def judged(key):
    return key[0] in JUDGED_ROWS or key[0] == "agreement"


def places(dl, conv, result):
    """Lines that define the parse: paragraph starts, dropped paragraphs and GC forward pairs."""
    out = set()
    for name in ("ZL", "GC"):
        out |= {f"{rc.FILES[name]}:{p[0][2]}" for p in rc.load(dl, name, conv)}
    out |= {f"{rc.FILES['ZL']}:{d[3]}" for d in result["dropped"]}
    return out | set(result["gc_forward"])


def reads(row, case):
    """Whether a changed line belongs to a transcription that the row is computed from."""
    if row.startswith(("GC2a", "promotions")):
        return case.startswith(rc.FILES["GC"])
    if row.startswith("ZL3b"):
        return case.startswith(rc.FILES["ZL"])
    return True


def order(case):
    name, line = case.rsplit(":", 1)
    return name, int(line)


def main(dl, out):
    rc.below_normal()
    want = published()
    base = rc.recount(dl, dict(rc.CONV))
    first = rc.recount(dl, dict(rc.CONV, **rc.FIRST))
    here, base_places = values(base), places(dl, rc.CONV, base)
    committed = os.path.join(HERE, "..", "results", "t1198", "first_pass", "counts.json")
    with open(committed, encoding="utf-8") as fh:
        assert values(json.load(fh)) == values(first), "first-pass switches do not give the committed counts"

    unstated, causes = [], {}
    for step, other in ALTERNATIVES.items():
        conv = dict(rc.CONV, **{step: other})
        result = rc.recount(dl, conv)
        moved = [k for k, v in values(result).items() if v != here[k] and judged(k)]
        cases = sorted(places(dl, conv, result) ^ base_places, key=order)
        got = values(result)
        for key in want:
            if got[key] != here[key] and not same(key[1], want[key], got[key]):
                causes.setdefault(key, set()).update(cases)
        failing = [k for k in moved if not same(k[1], want[k], got[k])]
        unstated.append([step, rc.CONV[step], other, rc.FIRST.get(step, rc.CONV[step]),
                         "; ".join(f"{a} {b} {here[a, b]} -> {values(result)[a, b]}" for a, b in moved),
                         len(failing), len(cases), " ".join(cases[:8])])

    checks, failed = [], {"reviewed": 0, "first": 0}
    for label, result in (("reviewed", base), ("first", first)):
        got = values(result)
        for key, printed in want.items():
            ok = same(key[1], printed, got[key])
            failed[label] += judged(key) and not ok
            cases = [] if ok else sorted((c for c in causes.get(key, ()) if reads(key[0], c)), key=order)
            assert ok or cases, (label, key)
            checks.append([label, key[0], key[1], printed, got[key], "yes" if ok else "no",
                           "yes" if judged(key) else "no", " ".join(cases)])

    paras = rc.load(dl, "GC", rc.CONV)
    swapped = rc.measure(paras, ("ch", "q"), rc.CONV)
    control = [f for f in FIELDS if not same(f, want["GC2a q>ch", f], str(swapped[f]))]
    assert {"F", "R", "D1", "p_forward", "p_orientation"} <= set(control), control

    os.makedirs(out, exist_ok=True)
    for name, head, rows in (
            ("checks.csv", "parse row field published recomputed match judged case", checks),
            ("unstated.csv", "step judged alternative first_pass judged_values_moved now_failing "
                             "parse_lines_changed first_lines", unstated)):
        with open(os.path.join(out, name), "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(head.split())
            writer.writerows(rows)
    total = sum(judged(k) for k in want)
    exact = sum(want[k] == values(base)[k] for k in want)
    print(f"judged: {total - failed['reviewed']}/{total} match; first pass: {total - failed['first']}/{total}")
    print(f"identical as printed (all rows, judged or not): {exact}/{len(want)}")
    print(f"swapped-direction control failed on: {' '.join(control)}")
    print("verdict:", "supported" if not failed["reviewed"] else "refuted")


if __name__ == "__main__":
    main(*sys.argv[1:3])
