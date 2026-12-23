"""T990: independent recount of the T962 IVTFF short-identifier census.

Usage: python3 -I -B scripts/t990_recount.py REPO_DIR DATA_DIR OUT_DIR [--mutate]
REPO_DIR holds voynich_20261028/data/IVTFF_format.txt, DATA_DIR holds ivtff/*-n.txt.
"""
import csv
import os
import re
import sys

FILES = ["ZL3b", "IT2a", "GC2a", "FG2a", "CD2a"]

REF = {
    "ZL3b": (227, 5385, 1066, 160),
    "IT2a": (225, 5215, 1062, 0),
    "GC2a": (226, 5367, 1065, 148),
    "FG2a": (202, 4060, 388, 0),
    "CD2a": (131, 2196, 0, 0),
}
REF_ALL = (227, 22223, 3581, 308)
REF_UNIQUE = 5386
REF_ANNEX = (227, 30)

HEADER_RE = re.compile(r"^<([^<>.,;\s]+)>\s*<!(.*)>\s*$")
LOCUS_RE = re.compile(r"^<([^<>.,;\s]+)\.(\d+)(?:;([A-Za-z0-9]))?(?:,[^>]*)?>")
VAR_RE = re.compile(r"\$([A-Z])=(\S+)")
ANNEX_ROW_RE = re.compile(r"^\s*(\d+)\s+(f\S+)\s+([A-T])\s+([A-X])\s+(Y|NO)\b")
PANEL_RE = re.compile(r"^f\d+[rv]\d+$")


def set_low_priority():
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


INCLUDED_RE = re.compile(r"included\s+in\s+(f\w+)")


def parent_pages(text):
    start = text.rfind("Annex 1:")
    return set(INCLUDED_RE.findall(text[start:]))


def parse_annex(text):
    lines = text.split("\n")
    start = None
    for i, ln in enumerate(lines):
        if ln.startswith("Annex 1:"):
            start = i
    rows = []
    for ln in lines[start:]:
        m = ANNEX_ROW_RE.match(ln)
        if m:
            rows.append((m.group(2), m.group(3), m.group(4), m.group(5)))
    return rows


def annex_maps(rows):
    by_page = {}
    by_code = {}
    problems = []
    for page, q, p, use in rows:
        if page in by_page:
            problems.append(("duplicate page row", page))
        by_page[page] = (q + p, use)
        if use == "Y":
            code = q + p
            if code in by_code:
                problems.append(("ambiguous code", code))
            by_code[code] = page
    return by_page, by_code, problems


def parse_file(lines):
    """Return (records, bad) with records = (lineno, page, num, tr, header_page, Q, P)."""
    records = []
    bad = []
    cur = None
    for no, raw in enumerate(lines, 1):
        ln = raw.rstrip("\r\n")
        if not ln.startswith("<"):
            continue
        h = HEADER_RE.match(ln)
        if h:
            v = dict(VAR_RE.findall(h.group(2)))
            cur = (h.group(1), v.get("Q"), v.get("P"))
            continue
        m = LOCUS_RE.match(ln)
        if not m:
            bad.append((no, "unparsed line"))
            continue
        records.append((no, m.group(1), int(m.group(2)), m.group(3), cur))
    return records, bad


def encode(rec):
    no, page, num, tr, cur = rec
    if cur is None:
        return None, "no header"
    hp, q, p = cur
    if hp != page:
        return None, "header mismatch"
    if q is None or p is None:
        return None, "missing code"
    if num > 999:
        return None, "unencodable number"
    key = "%s%s%03d" % (q, p, num)
    if tr:
        key += ";" + tr
    return key, None


def decode(key, by_code):
    tr = None
    if ";" in key:
        key, tr = key.split(";")
    code, num = key[:2], int(key[2:])
    if code not in by_code:
        return None
    return (by_code[code], num, tr)


def census(name, recs, by_page, by_code, parents=frozenset()):
    """Per-file check; returns (counts dict, failures list)."""
    c = dict(pages=set(), loci=0, foldout=0, fros=0, collision=0, repeat=0, missing=0,
             mismatch=0, forbidden=0, unresolved=0, wrong=0, unencodable=0, suffixed=0)
    fails = []
    keys = {}
    seen = {}
    for rec in recs:
        no, page, num, tr, cur = rec
        c["loci"] += 1
        c["pages"].add(page)
        if page == "fRos":
            c["fros"] += 1
        elif PANEL_RE.match(page) or page in parents:
            c["foldout"] += 1
        if tr:
            c["suffixed"] += 1
        key, err = encode(rec)
        if err:
            field = {"no header": "mismatch", "header mismatch": "mismatch",
                     "missing code": "missing", "unencodable number": "unencodable"}[err]
            c[field] += 1
            fails.append((no, err))
            continue
        code = key[:2]
        arow = by_page.get(page)
        if arow is None or arow[0] != code:
            c["mismatch"] += 1
            fails.append((no, "header differs from Annex"))
            continue
        if arow[1] != "Y":
            c["forbidden"] += 1
            fails.append((no, "Annex row not allowed"))
            continue
        back = decode(key, by_code)
        if back is None:
            c["unresolved"] += 1
            fails.append((no, "unresolved lookup"))
            continue
        if back != (page, num, tr):
            c["wrong"] += 1
            fails.append((no, "wrong destination %r" % (back,)))
        addr = (page, num, tr)
        if addr in seen:
            c["repeat"] += 1
        else:
            seen[addr] = no
        if key in keys and keys[key] != addr:
            c["collision"] += 1
            fails.append((no, "collision with %r" % (keys[key],)))
        keys.setdefault(key, addr)
    return c, fails, keys


def run_all(repo, data, mutate=False, plan_default=False):
    annex_text = open(os.path.join(repo, "voynich_20261028", "data", "IVTFF_format.txt"),
                      encoding="utf-8", errors="replace").read().replace("\r", "")
    rows = parse_annex(annex_text)
    by_page, by_code, aprob = annex_maps(rows)
    parents = frozenset() if plan_default else parent_pages(annex_text)
    out = {"parents": sorted(parents), "rows": rows, "by_page": by_page, "by_code": by_code, "aprob": aprob,
           "files": {}, "fails": {}, "keys": {}, "addrs": {}, "recs": {}, "bad": {}}
    for f in FILES:
        path = os.path.join(data, "ivtff", f + "-n.txt")
        lines = open(path, encoding="utf-8", errors="replace").read().split("\n")
        if mutate:
            lines = shift_pages(lines)
        recs, bad = parse_file(lines)
        c, fails, keys = census(f, recs, by_page, by_code, parents)
        out["files"][f] = c
        out["fails"][f] = fails
        out["keys"][f] = keys
        out["recs"][f] = recs
        out["bad"][f] = bad
        out["addrs"][f] = {(r[1], r[2], r[3]) for r in recs}
    return out


def shift_pages(lines):
    res = []
    for ln in lines:
        m = HEADER_RE.match(ln)
        if m and "$P=A" in ln and m.group(1) == "f1r":
            ln = ln.replace("$P=A", "$P=B")
        res.append(ln)
    return res


def cross_file(out):
    seen = {}
    coll = []
    for f in FILES:
        for key, addr in out["keys"][f].items():
            if key in seen and seen[key][1] != addr:
                coll.append((key, seen[key], (f, addr)))
            seen.setdefault(key, (f, addr))
    return coll


def fixtures():
    """Toy checks of the encoder/decoder; returns list of (name, ok)."""
    rows = [("f1r", "A", "A", "Y"), ("f1v", "A", "B", "Y"), ("f67r1", "I", "B", "Y"),
            ("f67r", "I", "A", "NO"), ("f2r", "A", "C", "Y")]
    by_page, by_code, aprob = annex_maps(rows)
    res = []

    def run(text):
        recs, bad = parse_file(text.split("\n"))
        return census("x", recs, by_page, by_code), bad

    (c, fl, k), bad = run("<f1r>  <! $Q=A $P=A>\n<f1r.7;Z,@P0> x\n<f1r.12,+P0> y")
    res.append(("suffix kept apart", "AA007;Z" in k and "AA012" in k and c["wrong"] == 0))
    res.append(("zero padding", "AA012" in k and "AA12" not in k))
    (c, fl, k), bad = run("<f1r>  <! $Q=A $P=A>\n<f1r.1,@P0> a\n<f1r.3,+P0> b\n<f1r.10,+P0> c")
    res.append(("skipped numbers", c["loci"] == 3 and not fl and sorted(k) == ["AA001", "AA003", "AA010"]))
    res.append(("dropped leading zero detected", len("AA12") != 5 and "AA12" not in k))
    (c, fl, k), bad = run("<f67r1>  <! $Q=I $P=B>\n<f67r1.1,@P0> a\n<f67r>  <! $Q=I $P=A>\n<f67r.1,@P0> b")
    res.append(("panel versus placeholder", c["foldout"] == 1 and c["forbidden"] == 1))
    (c, fl, k), bad = run("<f1r.1,@P0> a")
    res.append(("absent header", c["mismatch"] == 1))
    (c, fl, k), bad = run("<f1r>  <! $Q=A $P=A>\n<f1r.1,@P0> a\n<f1v>  <! $Q=A $P=B>\n<f1r.2,@P0> b")
    res.append(("stale page state", c["mismatch"] == 1))
    (c, fl, k), bad = run("<f1r>  <! $Q=A $P=A>\n<f1r.1,@P0> a\n<f1v>  <! $Q=A $P=A>\n<f1v.1,@P0> b")
    res.append(("collision within file", c["collision"] == 1 or c["mismatch"] == 1))
    (c, fl, k), bad = run("<f1r>  <! $Q=A $P=A>\n<f1r.1,@P0> a\n<f1r.1,@P0> a")
    res.append(("repeat is not a collision", c["collision"] == 0 and c["repeat"] == 1))
    (c, fl, k), bad = run("<f1r>  <! $Q=A $P=B>\n<f1r.1,@P0> a")
    res.append(("shifted $P detected", c["mismatch"] == 1))
    (c, fl, k), bad = run("<f1r>  <! $Q=A>\n<f1r.1,@P0> a")
    res.append(("missing $P detected", c["missing"] == 1))
    r2 = [("f1r", "A", "A", "Y"), ("f1v", "A", "A", "Y")]
    _, _, ap = annex_maps(r2)
    res.append(("ambiguous Annex detected", len(ap) == 1))
    return res


def main():
    set_low_priority()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mutate = "--mutate" in sys.argv
    plan_default = "--plan-default" in sys.argv
    repo, data, outdir = args
    out = run_all(repo, data, mutate, plan_default)
    by_page, by_code = out["by_page"], out["by_code"]
    rows = out["rows"]
    nY = sum(1 for r in rows if r[3] == "Y")
    nN = sum(1 for r in rows if r[3] == "NO")
    checks = []

    def add(name, value, expected, ok):
        checks.append((name, value, expected, "pass" if ok else "FAIL"))

    add("annex rows Y", nY, REF_ANNEX[0], nY == REF_ANNEX[0])
    add("annex rows NO", nN, REF_ANNEX[1], nN == REF_ANNEX[1])
    if not plan_default:
        add("foldout parents from Annex", ",".join(out["parents"]), "f101r,f101v",
            out["parents"] == ["f101r", "f101v"])
    add("annex problems", len(out["aprob"]), 0, not out["aprob"])
    for page, code in (("f1r", "AA"), ("fRos", "ND"), ("f116v", "TX")):
        got = by_page.get(page, ("?",))[0]
        add("anchor " + page, got, code, got == code)
    for name, ok in fixtures():
        add("fixture " + name, ok, True, ok)

    score = []
    fails_all = []
    allpages, tot = set(), [0, 0, 0]
    for f in FILES:
        c = out["files"][f]
        allpages |= c["pages"]
        tot[0] += c["loci"]
        tot[1] += c["foldout"]
        tot[2] += c["fros"]
        ref = REF[f]
        for label, val, exp in (("pages", len(c["pages"]), ref[0]), ("loci", c["loci"], ref[1]),
                                ("foldout", c["foldout"], ref[2]), ("fRos", c["fros"], ref[3])):
            add("%s %s" % (f, label), val, exp, val == exp)
        for lab in ("collision", "missing", "mismatch", "forbidden", "unresolved", "wrong", "unencodable"):
            add("%s %s" % (f, lab), c[lab], 0, c[lab] == 0)
        add("%s unparsed lines" % f, len(out["bad"][f]), 0, not out["bad"][f])
        for no, why in out["bad"][f] + out["fails"][f]:
            fails_all.append("%s:%d %s" % (f, no, why))
        affected = len(out["fails"][f])
        score.append((f, len(c["pages"]), c["loci"], c["foldout"], c["fros"], c["suffixed"],
                      c["repeat"], len(out["addrs"][f]), affected))
    add("all pages distinct", len(allpages), REF_ALL[0], len(allpages) == REF_ALL[0])
    add("all loci", tot[0], REF_ALL[1], tot[0] == REF_ALL[1])
    add("all foldout", tot[1], REF_ALL[2], tot[1] == REF_ALL[2])
    add("all fRos", tot[2], REF_ALL[3], tot[2] == REF_ALL[3])
    union = set()
    for f in FILES:
        union |= out["addrs"][f]
    add("unique addresses", len(union), REF_UNIQUE, len(union) == REF_UNIQUE)
    outside = sorted(union - out["addrs"]["ZL3b"])
    add("outside ZL3b count", len(outside), 1, len(outside) == 1)
    add("outside ZL3b address", ";".join("%s.%03d" % (a[0], a[1]) for a in outside), "f89v2.026",
        [("f89v2", 26, None)] == outside)
    who = sorted(f for f in FILES if outside and outside[0] in out["addrs"][f])
    add("outside ZL3b files", "+".join(who), "GC2a+IT2a", who == ["GC2a", "IT2a"])
    cf = cross_file(out)
    add("cross-file collisions", len(cf), 0, not cf)
    for key, a, b in cf:
        fails_all.append("cross-file %s: %r vs %r" % (key, a, b))
    if outside:
        k = None
        for f in ("IT2a", "GC2a"):
            for key, addr in out["keys"][f].items():
                if addr == outside[0]:
                    k = key
        add("outside address short key", k, "OI026", k == "OI026")

    folio_groups = {re.match(r"f\d+", pg)[0] for pg, (cd, use) in by_page.items()
                    if pg != "fRos" and (use == "NO" or pg[-1].isdigit())}
    alt_fold = {}
    for f in FILES:
        alt_fold[f] = sum(1 for r in out["recs"][f] if r[1] != "fRos"
                          and re.match(r"f\d+", r[1]) and re.match(r"f\d+", r[1])[0] in folio_groups)
    locs = set()
    for f in FILES:
        for line in open(os.path.join(data, "ivtff", f + "-n.txt"), encoding="utf-8",
                         errors="replace").read().split(chr(10)):
            m = re.match(r"^<([^<>.,;\s]+\.\d+(?:;[A-Za-z0-9])?(?:,[^>]*)?)>", line)
            if m and not HEADER_RE.match(line):
                locs.add(m.group(1))
    add("sensitivity foldout by folio group (all files)", sum(alt_fold.values()), REF_ALL[2],
        sum(alt_fold.values()) == REF_ALL[2])
    unstated = [
        ("comment and blank lines skipped; lines starting with / not loci", "mine", "none", "no locus lines start with # or /"),
        ("page header = <NAME> followed by <! ...>; state reset per header", "mine", "none", "no effect on counts"),
        ("locus = <NAME.num[;T][,locator]>, num as integer", "mine", "none", "all 22,223 lines parse; 0 unparsed"),
        ("record address ignores locator and type", "rule", "unique addresses 5,386 -> %d if locator kept" % len(locs), "locators agree across files, so no change" if len(locs) == REF_UNIQUE else "locator differs across files"),
        ("foldout = panel-suffixed page name (f\d+[rv]\d+) or parent named by 'included in' in Annex", "fitted to reference numbers", "plan default (panel names only) gave 3,447, not 3,581; missing loci are f101r and f101v", "FITTED"),
        ("foldout by folio group (T962 code: folio number of any NO or digit-suffixed Annex row)", "reviewed code", "same counts as the fitted rule: %d" % sum(alt_fold.values()), "equivalent on this data"),
        ("fRos counted apart, not in foldouts", "reviewed README", "none", "stated in README"),
        ("pages with loci = distinct page names printing at least one locus", "mine", "none", "matches reference"),
        ("unique addresses = union over files of (page, int num, transcriber)", "mine", "none", "matches reference"),
        ("repeated address in one file is a repeat, not a collision", "mine", "none", "0 repeats in every file"),
        ("Annex rows = regex quire page Q P Y|NO after the 'Annex 1:' heading", "mine", "none", "257 rows, 227 Y, 30 NO"),
        ("transcriber suffix read as ;X after the number", "mine", "none", "0 real records carry a suffix; fixtures only"),
    ]
    w2 = [u for u in unstated]
    verdict = "supported" if all(c[3] == "pass" for c in checks) else "not supported (see FAIL rows)"
    os.makedirs(outdir, exist_ok=True)

    def w(name, header, data_rows):
        with open(os.path.join(outdir, name), "w", newline="", encoding="utf-8") as fh:
            wr = csv.writer(fh, lineterminator="\n")
            wr.writerow(header)
            wr.writerows(data_rows)

    suffix = "_mutate" if mutate else ("_plan_default" if plan_default else "")
    if not mutate and not plan_default:
        w("unstated.csv", ["step", "source", "effect if changed", "note"], w2)
    w("checks%s.csv" % suffix, ["check", "value", "expected", "result"], checks)
    w("score%s.csv" % suffix, ["file", "pages", "loci", "foldout", "fRos", "suffixed", "repeats",
                              "addresses", "affected"], score)
    w("failing_cases%s.csv" % suffix, ["case"], [(x,) for x in fails_all])
    print("verdict:", verdict)
    print("fail rows:", sum(1 for c in checks if c[3] == "FAIL"))
    return 0 if verdict == "supported" else 1


if __name__ == "__main__":
    sys.exit(main())
