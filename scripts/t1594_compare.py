"""Judge the recount against T654's logged values. Usage: DL_IVTFF OUT_DIR (run from the repo root)"""

import copy
import csv
import json
import math
import random
import re
import sys
from pathlib import Path
from statistics import stdev

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1594_recount as rc

TABLES = "results/t654/tables.md"
README = "results/t654/README.md"
FIRST_PASS = {"space": "split", "para": "tag", "repl": "weighted"}
TOGGLES = [("pages", "all"), ("tilde", "join"), ("t632_tilde", "split"), ("space", "split"),
           ("braces", "drop"), ("comma", "join"), ("para", "tag"), ("t632_open", "position1"),
           ("order", "name"), ("draw", "randrange"), ("repl", "weighted"),
           ("mix", "first_readable"), ("trials", "blocks")]


def number(text):
    return float(text.replace(",", "").rstrip("%"))


def half(text):
    """half a unit of the last printed digit"""
    m = re.search(r"\.(\d+)", text)
    return .5 * 10 ** -len(m[1]) if m else .5


def rows_of(path):
    """(line number, section heading, cells) for every table row"""
    head = ""
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("## "):
            head = line[3:]
        if line.startswith("|") and not line.startswith("| ---") and not line.startswith("|---"):
            yield n, head, [c.strip().strip("*") for c in line.strip("|").split("|")]


def targets():
    """(where, item, deciding, kind, logged text, getter)"""
    out = []

    def add(where, item, deciding, kind, logged, get):
        out.append((where, item, deciding, kind, logged, get))

    def cov(sec, key):
        return lambda r: r["coverage"][sec][key]

    def cell(name, key):
        return lambda r: r["rows"][name][key]

    for n, head, c in rows_of(TABLES):
        at = f"{TABLES}:{n}"
        if c[0] in ("Change", "Section", "Sample"):
            continue
        if head.startswith("Controls"):
            if c[0] == "None":
                a, b = re.findall(r"(\d+)/(\d+)", c[4])
                for label, pair, key in (("first", a, "first"), ("last", b, "last")):
                    add(at, f"self {label}", True, "exact", pair[0], lambda r, k=key: r["self"][k])
                    add(at, f"self {label} total", True, "exact", pair[1], lambda r: r["self"]["lines"])
            else:
                for key, i in (("min", 2), ("max", 3)):
                    add(at, f"control {c[0]} {key}", False, "control", c[i],
                        lambda r, m=c[0], k=key: r["controls"][m][k])
                add(at, f"control {c[0]} passes", True, "passes", c[4],
                    lambda r, m=c[0]: r["controls"][m]["passes"])
        elif head == "Coverage":
            for i, key in enumerate(("zl", "readable_start", "fraction", "included", "both_in",
                                     "excluded", "both_out"), 1):
                deciding = c[0] == "AB" and key in ("included", "both_in", "excluded", "both_out")
                add(at, f"coverage {c[0]} {key}", deciding,
                    "decimal" if key == "fraction" else "exact", c[i], cov(c[0], key))
        elif head.startswith("Gap"):
            name = f"{c[0]} {c[1]}"
            deciding = name == "Excluded AB"
            first, last = c[5].split("/"), c[7].split("/")
            for key, logged in (("pages", c[2]), ("lines", c[3]), ("single", c[4]),
                                ("first", first[0]), ("lines", first[1]), ("last", last[0]),
                                ("lines", last[1])):
                add(at, f"{name} {key}", deciding, "exact", logged, cell(name, key))
            for key, i in (("first_pct", 6), ("last_pct", 8), ("gap", 9)):
                add(at, f"{name} {key}", deciding, "decimal", c[i], cell(name, key))
            for key, i in (("low", 10), ("high", 11)):
                add(at, f"{name} {key}", deciding, "bound", c[i], cell(name, key))
            add(at, f"{name} call", deciding, "text", c[12], cell(name, "call"))
        elif head.startswith("Unanimous"):
            key = f"{c[0]} {c[1]}"
            base = lambda r, k=key: r["t632_all"][k][0] / r["t632_all"][k][1]
            share = lambda r, k=key: r["t632_unanimous"][k][0] / r["t632_unanimous"][k][1]
            add(at, f"{key} T632", False, "decimal", c[2], lambda r, b=base: 100 * b(r))
            got = c[3].split("/")
            for i in (0, 1):
                add(at, f"{key} unanimous {('open', 'total')[i]}", False, "exact", got[i],
                    lambda r, k=key, i=i: r["t632_unanimous"][k][i])
            add(at, f"{key} share", False, "decimal", c[4], lambda r, s=share: 100 * s(r))
            add(at, f"{key} change", False, "decimal", c[5],
                lambda r, s=share, b=base: 100 * (s(r) / b(r) - 1))
            add(at, f"{key} within 20%", False, "text", c[6],
                lambda r, s=share, b=base: "yes" if abs(s(r) / b(r) - 1) <= .2 else "no")

    for n, _, c in rows_of(README):
        if c[0] not in ("Excluded A", "Excluded B", "Pooled"):
            continue
        at, name = f"{README}:{n}", "Excluded AB" if c[0] == "Pooled" else c[0]
        deciding = c[0] == "Pooled"
        add(at, f"{name} lines", deciding, "exact", c[1], cell(name, "lines"))
        for key, logged in (("first_pct", c[2]), ("last_pct", c[3]), ("gap", c[4])):
            add(at, f"{name} {key}", deciding, "decimal", logged, cell(name, key))
        for key, logged in zip(("low", "high"), c[5].split(" to ")):
            add(at, f"{name} {key}", deciding, "bound", logged, cell(name, key))

    lines = Path(README).read_text(encoding="utf-8").splitlines()

    def prose(pattern, item, kind, get, deciding=False):
        found = [(n, m) for n, line in enumerate(lines, 1) for m in re.finditer(pattern, line)]
        if len(found) != 1:
            raise SystemExit(f"{item}: {len(found)} matches in the report")
        n, m = found[0]
        add(f"{README}:{n}", item, deciding, kind, m[1], get)

    prose(r"in (98\.32)%", "headline first share", "decimal", cell("Excluded AB", "first_pct"), True)
    prose(r"falls to (77\.48)%", "headline last share", "decimal", cell("Excluded AB", "last_pct"), True)
    prose(r"on (3,902) of", "readable openings", "exact", cov("AB", "readable_start"))
    prose(r"of (4,024)$", "ZL lines", "exact", cov("AB", "zl"))
    prose(r"\((96\.97)%\)", "readable fraction", "decimal", cov("AB", "fraction"))
    prose(r"use (1,905) of", "eligible excluded lines", "exact", cov("AB", "both_out"), True)
    prose(r"the (2,148) lines", "excluded lines", "exact", cov("AB", "excluded"), True)
    prose(r"(Twenty) of these", "single-word lines", "word", cell("Excluded AB", "single"))
    prose(r"gap of \+(20\.96)", "unequal-count gap", "decimal", cell("Unequal-multi AB", "gap"))
    prose(r"On the (1,782) T653", "included eligible lines", "exact", cov("AB", "both_in"))
    prose(r"gap is \+(0\.90) points", "included gap", "decimal", cell("Included AB", "gap"))

    ledger = Path("findings.csv").read_text(encoding="utf-8").splitlines()
    n, line = next((n, x) for n, x in enumerate(ledger, 1) if x.startswith("F734,"))
    at = f"findings.csv:{n}"
    for pattern, item, kind, get in (
            (r"lines \(([\d.]+)%", "F734 first share", "decimal", cell("Excluded AB", "first_pct")),
            (r"%, ([\d,]+) of", "F734 first count", "exact", cell("Excluded AB", "first")),
            (r"of ([\d,]+)\)", "F734 lines", "exact", cell("Excluded AB", "lines")),
            (r"far less \(([\d.]+)%", "F734 last share", "decimal", cell("Excluded AB", "last_pct")),
            (r"gap \(\+([\d.]+) points", "F734 gap", "decimal", cell("Excluded AB", "gap")),
            (r"interval \+([\d.]+) to", "F734 low", "bound", cell("Excluded AB", "low")),
            (r"to \+([\d.]+)\)", "F734 high", "bound", cell("Excluded AB", "high"))):
        add(at, item, True, kind, re.search(pattern, line)[1], get)

    for item, ok in (("included count is 1876", lambda r: r["coverage"]["AB"]["included"] == 1876),
                     ("included gap positive", lambda r: r["rows"]["Included AB"]["gap"] > 0),
                     ("ZL self agreement perfect",
                      lambda r: r["self"]["first"] == r["self"]["last"] == r["self"]["lines"]),
                     ("opening control 20/20", lambda r: r["controls"]["Opening"]["passes"] == 20),
                     ("all-position control >= 18/20", lambda r: r["controls"]["All"]["passes"] >= 18),
                     ("call undecided", lambda r: r["rows"]["Excluded AB"]["call"] == "undecided")):
        add("results/t654/plan.md", f"gate: {item}", True, "gate", "True", ok)
    return out


def spreads(dl, boot_runs=100, batches=200):
    """SD of each bootstrap bound and control extreme over further independent runs"""
    _, lines = rc.load(dl)
    _, _, groups = rc.samples(lines)
    se = {}
    for label in ("A", "B", "AB"):
        for name, rows in groups.items():
            pages = rc.by_page([x for x in rows if x["lang"] in label])
            got = [rc.bootstrap(pages, random.Random(f"t1594:boot:{name}:{label}:{k}"))
                   for k in range(boot_runs)]
            se[f"{name} {label}"] = {"low": stdev(g[0] for g in got), "high": stdev(g[1] for g in got)}
    inv = rc.control_inventory(lines)
    mix = rc.mixes(inv, lines)
    got = [rc.controls(inv, mix, random.Random(f"t1594:control:{k}")) for k in range(batches)]
    for mode in ("Opening", "All"):
        se[mode] = {key: stdev(g[mode][key] for g in got) for key in ("min", "max")}
        se[mode]["passes_all_batches"] = [min(g[mode]["passes"] for g in got),
                                          max(g[mode]["passes"] for g in got)]
    return se


def judge(res, se, items):
    out = []
    for where, item, deciding, kind, logged, get in items:
        own = get(res)
        diff = tol = ""
        if kind == "exact":
            diff, tol = abs(own - number(logged)), 0
            ok = diff == 0
        elif kind == "decimal":
            diff, tol = abs(own - number(logged)), half(logged)
            ok = diff <= tol + 1e-12
        elif kind in ("bound", "control"):
            words = item.split()
            if kind == "control":
                sd = se[words[1]][words[2]]
            else:
                name = "Excluded AB" if words[0] == "F734" else " ".join(words[:2])
                sd = se[name][words[-1]]
            diff, tol = abs(own - number(logged)), 4 * math.sqrt(2) * sd + half(logged)
            ok = diff <= tol + 1e-12
        elif kind == "passes":
            pbar = (own + int(logged) + 1) / 42
            diff = abs(own - int(logged)) / 20
            tol = 4 * math.sqrt(2 * pbar * (1 - pbar) / 20)
            ok = diff <= tol
        elif kind == "word":
            ok = {"Twenty": 20}[logged] == own
        else:
            ok = str(own) == logged
        show = f"{own:.6f}" if isinstance(own, float) else str(own)
        out.append({"where": where, "item": item, "deciding": "yes" if deciding else "no",
                    "kind": kind, "logged": logged, "own": show,
                    "diff": f"{diff:.6f}" if diff != "" else "",
                    "tolerance": f"{tol:.6f}" if tol != "" else "",
                    "result": "pass" if ok else "FAIL"})
    return out


def fixture():
    def line(zl, it, gc, present=True):
        return {"r": [zl, it, gc], "present": present, "lang": "A", "page": "p"}

    data = [line(["qt"], ["x", "qt"], ["qt", "dt"]),       # unequal counts, right aligned
            line(["qt", "d?"], ["qt", "dt"], ["qt", "dt"]),  # unreadable last word
            line(["qt", "qt"], ["qt", "qt"], ["qt", "qt"]),  # included
            line(["qt", "qt"], [], [], False)]               # missing reading
    inc, exc, groups = rc.samples(data)
    first = data[0]
    assert inc == [data[2]] and len(exc) == 3 and groups["Excluded"] == [first]
    assert rc.agree(first, 0) is False and rc.agree(first, -1) is False
    assert rc.agree(line(["a", "qt"], ["qt"], ["d", "qo"]), -1) is True
    assert [rc.glyph(w) for w in ("chy", "shy", "ckhy", "cthy", "cphy", "cfhy", "a?")] == [
        "ch", "sh", "ckh", "cth", "cph", "cfh", None]


def write(path, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, rows[0], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    rc.below_normal()
    dl, out = sys.argv[1], Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    fixture()
    items = targets()
    judged_conf = dict(rc.CONF)
    res = rc.run(dl)
    se = spreads(dl)
    checks = judge(res, se, items)
    write(out / "checks.csv", checks)

    failed = [c for c in checks if c["result"] == "FAIL"]
    bad = [c for c in failed if c["deciding"] == "yes"]
    text = [f"checks {len(checks)}, deciding {sum(c['deciding'] == 'yes' for c in checks)}",
            f"failed {len(failed)}, deciding failed {len(bad)}"]
    text += [f"FAIL {c['where']} {c['item']}: logged {c['logged']}, own {c['own']}" for c in failed]

    planted = copy.deepcopy(res)
    planted["rows"]["Excluded AB"]["first"] -= 1
    planted["rows"]["Excluded AB"]["low"] += 1
    caught = [c for c in judge(planted, se, items) if c["result"] == "FAIL" and c["deciding"] == "yes"]
    if {c["item"] for c in caught} < {"Excluded AB first", "Excluded AB low"}:
        raise SystemExit("negative control missed a planted error")
    text.append(f"negative control: {len(caught)} deciding checks fail on the planted copy")

    toggles = []
    for label, change in ([("first pass", FIRST_PASS)]
                          + [(f"{k}={v}", {k: v}) for k, v in TOGGLES]):
        rc.CONF.clear()
        rc.CONF.update(judged_conf, **change)
        alt = judge(rc.run(dl), se, items)
        moved = [a for a, b in zip(alt, checks) if a["own"] != b["own"]]
        miss = [a for a in alt if a["result"] == "FAIL"]
        toggles.append({"setting": label, "values moved": len(moved), "failed": len(miss),
                        "deciding failed": sum(a["deciding"] == "yes" for a in miss),
                        "examples": "; ".join(f"{a['item']} {a['own']}" for a in moved[:3])})
    rc.CONF.clear()
    rc.CONF.update(judged_conf)
    write(out / "toggles.csv", toggles)

    (out / "spreads.json").write_text(json.dumps(se, indent=1) + "\n", encoding="utf-8", newline="\n")
    (out / "summary.txt").write_text("\n".join(text) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(text))
    for t in toggles:
        print(t["setting"], t["values moved"], t["failed"], t["deciding failed"], t["examples"])
    for k, v in se.items():
        print(k, v)


if __name__ == "__main__":
    main()
