"""T1022: recount T1007 from its written rule. Usage: t1022_recount.py DATA_IVTFF OUT_DIR"""
import csv
import ctypes
import hashlib
import math
import os
import re
import sys
from collections import Counter
from fractions import Fraction

FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
# pages, cells, marked, X, E, p, cutoff; then top/middle/bottom/all as (marked, lines)
CLAIMS = {
    "ZL3b": {
        "info": dict(pages=33, cells=42, marked=56, X=35, E="25.91", p="0.00666", cutoff=33),
        "full": dict(pages=162, cells=798),
        "info_bands": dict(top=(19, 154), middle=(21, 345), bottom=(16, 115), all=(56, 614)),
        "full_bands": dict(top=(20, 831), middle=(25, 1904), bottom=(20, 831), all=(65, 3566)),
        "pilot": "40019af922cbe2f0e5369d1d522f44aad61e739eee7daea71857ec96b32d07c5",
    },
    "IT2a": {
        "info": dict(pages=25, cells=29, marked=37, X=23, E="17.42", p="0.03482", cutoff=23),
        "full": dict(pages=162, cells=815),
        "info_bands": dict(top=(12, 79), middle=(14, 173), bottom=(11, 57), all=(37, 309)),
        "full_bands": dict(top=(12, 831), middle=(15, 1903), bottom=(15, 831), all=(42, 3565)),
        "pilot": "2e5c1610f187299f4e0c2128437e8f1fe07ee42b80fb31463565c89329c89e41",
    },
}
# BASE holds the reviewed reader's conventions; each ALTERNATIVES entry changes one of them.
BASE = dict(apostrophe="count", end="anywhere", space="drop", empty="units", quarter_extra=0, drop_marks=False)
ALTERNATIVES = [
    ("apostrophe", "drop", "first pass: ' is not a unit"),
    ("end", "final", "<$> must close the record"),
    ("space", "count", "a blank counts as a unit"),
    ("empty", "text", "a record with any text is a line"),
]


def lower_priority():
    if os.name != "nt":
        os.nice(10)
        return
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    if not k.SetPriorityClass(k.GetCurrentProcess(), 0x4000):
        raise OSError(ctypes.get_last_error())


def records(path):
    """Ordinary pages -> P records as (line number, raw text), in file order."""
    pages = {}
    with open(path, encoding="ascii", errors="strict") as f:
        for no, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            if not line or line.startswith("#"):
                continue
            m = re.match(r"<(f[0-9A-Za-z]+)\.([0-9]+),[^A-Za-z]([A-Za-z])[0-9A-Za-z]>\s*(.*)$", line)
            if not m:
                if re.match(r"<f[0-9A-Za-z]+>", line):
                    continue
                raise ValueError(f"{path}:{no}: unread line")
            page, kind, text = m.group(1), m.group(3), m.group(4)
            if kind != "P" or not re.fullmatch(r"f[0-9]+[rv]", page) or page in ("f101r", "f101v"):
                continue
            pages.setdefault(page, []).append((no, text))
    return pages


def units(text, cfg):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    if cfg["apostrophe"] == "drop":
        text = text.replace("'", "")
    text = re.sub(r"@[0-9]+;", "\x01", text)
    if re.search(r"[<>\[\]]", text):
        raise ValueError("unparsed markup: " + text)
    return [c for c in text if c not in ".," and (cfg["space"] == "count" or not c.isspace())]


def lines_of(pages, cfg):
    """(page, line number, quarter, band, end, flag) for each nonempty line of a page with n >= 8."""
    out = []
    for page, recs in pages.items():
        n = len(recs)
        if n < 8:
            continue
        k = n // 4 + cfg["quarter_extra"]
        for i, (no, text) in enumerate(recs):
            u = units(text, cfg)
            if not u and not (cfg["empty"] == "text" and text):
                continue
            quarter = "top" if i < k else "bottom" if i >= n - k else "middle"
            if cfg["end"] == "anywhere":
                end = int("<$>" in text)
            else:
                end = int(text.rstrip().endswith("<$>"))
            out.append((page, no, quarter, max(len(u) - 1, 0) // 10, end, int("?" in u and not cfg["drop_marks"])))
    return out


def strata(lines):
    cells = {}
    for page, _, quarter, band, end, flag in lines:
        c = cells.setdefault((page, band, end), [0, 0, 0])
        c[0 if quarter != "middle" else 1] += 1
        c[2] += flag
    return cells


def informative(c):
    a, b, d = c
    return a > 0 and b > 0 and 0 < d < a + b


def analyze(lines):
    cells = strata(lines)
    info = {k for k, c in cells.items() if informative(c)}
    dist, total, mean = [1], 1, Fraction(0)
    for key in sorted(info):
        a, b, d = cells[key]
        w = [math.comb(a, x) * math.comb(b, d - x) if d >= x else 0 for x in range(min(a, d) + 1)]
        new = [0] * (len(dist) + len(w) - 1)
        for i, u in enumerate(dist):
            for j, v in enumerate(w):
                new[i + j] += u * v
        dist, total, mean = new, total * math.comb(a + b, d), mean + Fraction(a * d, a + b)
    assert sum(dist) == total
    inside = [ln for ln in lines if (ln[0], ln[3], ln[4]) in info]
    X = sum(ln[5] for ln in inside if ln[2] != "middle")
    p = Fraction(sum(dist[X:]), total)
    cutoff = next((c for c in range(len(dist) + 1) if Fraction(sum(dist[c:]), total) <= Fraction(1, 20)), None)

    def bands(rows):
        out = {q: (sum(r[5] for r in rows if r[2] == q), sum(r[2] == q for r in rows))
               for q in ("top", "middle", "bottom")}
        out["all"] = (sum(r[5] for r in rows), len(rows))
        return out

    return {
        "cells": cells,
        "info_keys": info,
        "info": dict(pages=len({k[0] for k in info}), cells=len(info),
                     marked=sum(cells[k][2] for k in info), X=X, E=mean, p=p, cutoff=cutoff),
        "full": dict(pages=len({ln[0] for ln in lines}), cells=len(cells)),
        "info_bands": bands(inside),
        "full_bands": bands(lines),
    }


def fixed(x, places):
    """Exact fraction rounded half up."""
    q = 10 ** places
    n = (x.numerator * q * 2 + x.denominator) // (2 * x.denominator)
    return f"{n // q}.{n % q:0{places}d}"


def compare(name, res):
    """Rows of (reading, scope, quantity, claimed, recomputed, pass)."""
    claim, rows = CLAIMS[name], []

    def add(scope, quantity, claimed, got):
        rows.append((name, scope, quantity, claimed, got, "pass" if str(claimed) == str(got) else "fail"))

    for q, v in claim["info"].items():
        got = res["info"][q]
        if q == "E":
            add("informative", q, v, fixed(got, 2))
        elif q == "p":
            add("informative", "p (4 dp)", fixed(Fraction(v), 4), fixed(got, 4))
            add("informative", "p (5 dp)", v, "0" + fixed(got, 5)[1:])
        else:
            add("informative", q, v, got)
    for q, v in claim["full"].items():
        add("full", q, v, res["full"][q])
    for scope, key in (("informative", "info_bands"), ("full", "full_bands")):
        for q, (m, n) in claim[key].items():
            add(scope, q + " marked/lines", f"{m}/{n}", "{}/{}".format(*res[key][q]))
    return rows


def pilot_digests(cells):
    rows = sorted((k, *c) for k, c in cells.items())
    forms = {
        "list, end int": rows,
        "tuple, end int": tuple(rows),
        "list, end bool": [((k[0], k[1], bool(k[2])), *c) for k, *c in rows],
        "tuple, end bool": tuple(((k[0], k[1], bool(k[2])), *c) for k, *c in rows),
    }
    return {n: hashlib.sha256(repr(v).encode("utf-8")).hexdigest() for n, v in forms.items()}


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def run(path, **change):
    cfg = {**BASE, **change}
    lines = lines_of(records(path), cfg)
    return lines, analyze(lines)


def moved(path, base_lines, **change):
    """file:line of every line whose stratum or presence differs from the base reading."""
    a = {ln[1]: (ln[0], ln[3], ln[4]) for ln in base_lines}
    b = {ln[1]: (ln[0], ln[3], ln[4]) for ln in run(path, **change)[0]}
    name = os.path.basename(path)
    return " ".join(f"{name}:{n}" for n in sorted(a.keys() | b.keys()) if a.get(n) != b.get(n))


def main(data, out):
    lower_priority()
    os.makedirs(out, exist_ok=True)
    checks, cell_rows, marked_rows, digest_rows, sweep = [], [], [], [], []
    for name, fname in FILES.items():
        path = os.path.join(data, fname)
        lines, res = run(path)
        for row in compare(name, res):
            checks.append(("reviewed", *row, ""))
        outer = Counter((ln[0], ln[3], ln[4]) for ln in lines if ln[5] and ln[2] != "middle")
        for key, (a, b, d) in sorted(res["cells"].items()):
            cell_rows.append((name, *key, a, b, d, outer[key], int(key in res["info_keys"])))
        for page, no, quarter, band, end, flag in lines:
            if flag:
                marked_rows.append((name, f"{fname}:{no}", page, quarter, band, end,
                                    int((page, band, end) in res["info_keys"])))
        for form, digest in pilot_digests(res["cells"]).items():
            digest_rows.append((name, form, digest, "match" if digest == CLAIMS[name]["pilot"] else "differs"))
        for step, value, note in ALTERNATIVES:
            _, alt = run(path, **{step: value})
            failed = [r for r in compare(name, alt) if r[-1] == "fail"]
            cases = moved(path, lines, **{step: value}) if failed else ""
            for row in failed:
                checks.append((f"{step}={value}", *row, cases))
            sweep.append((step, value, note, name, alt["info"]["cells"], alt["info"]["marked"], alt["info"]["X"],
                          fixed(alt["info"]["E"], 2), fixed(alt["info"]["p"], 5),
                          int(alt["info"]["p"] <= Fraction(1, 20)), alt["full"]["cells"], len(failed)))
    write(os.path.join(out, "checks.csv"),
          ["convention", "reading", "scope", "quantity", "claimed", "recomputed", "result", "cases"], checks)
    write(os.path.join(out, "cells.csv"),
          ["reading", "page", "band", "end", "outer", "middle", "flagged", "outer_flagged", "informative"], cell_rows)
    write(os.path.join(out, "marked.csv"),
          ["reading", "case", "page", "quarter", "band", "end", "informative"], marked_rows)
    write(os.path.join(out, "digests.csv"), ["reading", "repr_form", "sha256", "result"], digest_rows)
    write(os.path.join(out, "sweep.csv"),
          ["step", "value", "meaning", "reading", "cells", "marked", "X", "E", "p", "call", "full_cells",
           "failed_checks"], sweep)
    for r in checks:
        if r[-2] == "fail":
            print(",".join(map(str, r)))
    print(sum(r[0] == "reviewed" for r in checks), "reviewed checks,",
          sum(r[0] == "reviewed" and r[-2] == "fail" for r in checks), "failed")
    for r in sweep:
        print(",".join(map(str, r)))
    for r in digest_rows:
        if r[1] == "list, end int":
            print(",".join(map(str, r)))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
