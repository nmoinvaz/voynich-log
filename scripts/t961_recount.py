"""T961: independent recount of T954 (disputed word cuts in RF1b-er). Standard library only.

usage: t961_recount.py DATA_DIR OUT_DIR [--unstated=KEY=VAL ...] [--sweep]
DATA_DIR holds ivtff/ZL3b-n.txt, GC2a-n.txt, RF1b-er.txt. The GC key is read from results/t442/t442b_tables.json
next to this script's repository root. Writes sites.csv, summary.csv, coverage.csv, checks.csv in OUT_DIR
(with --sweep, unstated.csv). Reads no T954 or T442 script or table other than the GC key.
"""
import csv
import json
import os
import re
import sys

OPT = {"numeric": "rv1", "tags": "strip", "empty": "drop", "mark": "dot", "unmapped": "q", "plain": "az",
       "alt": "first", "brace": "keep", "baseline": "exact"}
CHOICES = {"numeric": ["rv1", "rv", "notRos"], "tags": ["strip", "keep"], "empty": ["drop", "keep"],
           "mark": ["dot", "first", "last", "comma"], "unmapped": ["q", "self"], "plain": ["az", "lower"],
           "alt": ["first", "second"], "brace": ["keep", "drop"], "baseline": ["exact", "fold"]}
FILES = {"ZL": "ZL3b-n.txt", "GC": "GC2a-n.txt", "RF": "RF1b-er.txt"}
LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s*(?P<text>.*)$")
ALT = re.compile(r"\[([^\[\]:]*):([^\[\]]*)\]")
SEP = re.compile(r"(\.|,|<->|<~>)")
CLAIM_SITES = {("ZL", "All"): (131, 118, 13, 0), ("ZL", "Definite"): (12, 0, 12, 0), ("ZL", "Doubtful"): (119, 118, 1, 0),
               ("GC", "All"): (830, 635, 195, 0), ("GC", "Definite"): (195, 0, 195, 0), ("GC", "Doubtful"): (635, 635, 0, 0)}
CLAIM_COV = [("missing", 0, 4119), ("drawing", 616, 3503), ("nonplain", 572, 2931), ("different", 1137, 1794)]


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def numeric_ok(p):
    if OPT["numeric"] == "rv1":
        return re.fullmatch(r"f[0-9]+[rv][0-9]?", p) is not None
    if OPT["numeric"] == "rv":
        return re.fullmatch(r"f[0-9]+[rv]", p) is not None
    return p != "fRos"


def parse_text(text, ln=0):
    """Cleaned text -> dict(gap, toks, seps)."""
    t = text.strip()
    t = re.sub(r"<![^>]*>", "", t)
    if OPT["tags"] == "strip":
        t = re.sub(r"<(?![-~]>)[^>]*>", "", t)
    k = 1 if OPT["alt"] == "first" else 2
    while True:
        new = ALT.sub(lambda m: m.group(k), t)
        if new == t:
            break
        t = new
    if OPT["brace"] == "keep":
        t = t.replace("{", "").replace("}", "")
    else:
        t = re.sub(r"\{[^{}]*\}", "", t)
    gap = "<->" in t or "<~>" in t
    parts = SEP.split(t)
    toks, seps, pend = [], [], []
    for i, x in enumerate(parts):
        if i % 2 == 0:
            if x == "" and OPT["empty"] == "drop":
                continue
            if toks:
                seps.append(pend)
            pend = []
            toks.append(x)
        else:
            pend.append(x)
    seps = [pick(s) for s in seps]
    return dict(gap=gap, toks=toks, seps=seps, line=ln)


def pick(seps):
    seps = [s for s in seps if s in (".", ",")] or [".", ","][:0] or seps
    if not seps:
        return ","
    if OPT["mark"] == "dot":
        return "." if "." in seps else ","
    if OPT["mark"] == "comma":
        return "," if "," in seps else "."
    return seps[0] if OPT["mark"] == "first" else seps[-1]


def load(path):
    recs, dups = {}, []
    for ln, line in enumerate(read_lines(path), 1):
        m = LOCUS.match(line)
        if not m or m.group("sfx") or m.group("type") != "P":
            continue
        if not numeric_ok(m.group("page")):
            continue
        key = (m.group("page"), int(m.group("num")))
        if key in recs:
            dups.append((key, ln))
            continue
        recs[key] = parse_text(m.group("text"), ln)
    return recs, dups


def units(tok):
    return re.findall(r"@[0-9]+;|.", tok, flags=re.S)


def render_gc(rec, table):
    """Returns (string per token, boundary set of interior offsets at unit ends, cut dict)."""
    parts, bounds, off = [], set(), 0
    for tok in rec["toks"]:
        s = ""
        for u in units(tok):
            r = table.get(u)
            if r is None:
                r = "?" if OPT["unmapped"] == "q" else u
            s += r
            off += len(r)
            bounds.add(off)
        parts.append(s)
    return parts, bounds


def cuts_of(parts, seps):
    out, off = {}, 0
    for i, p in enumerate(parts[:-1]):
        off += len(p)
        out[off] = seps[i]
    return out


def plain(tok):
    return re.fullmatch(r"[a-zA-Z]+" if OPT["plain"] == "az" else r"[a-z]+", tok) is not None


def analyze(zl, gc, rf, table, invert=False):
    """Returns dict with coverage, sites, summary."""
    keys_all = set(zl) | set(gc) | set(rf)
    common = [k for k in zl if k in gc and k in rf]
    cov = [("missing", len(keys_all) - len(common), len(common))]
    cur = common
    nxt = [k for k in cur if not (zl[k]["gap"] or gc[k]["gap"] or rf[k]["gap"])]
    cov.append(("drawing", len(cur) - len(nxt), len(nxt)))
    cur = nxt
    rend = {}
    nxt = []
    for k in cur:
        g, b = render_gc(gc[k], table)
        rend[k] = (g, b)
        ok = all(r["toks"] for r in (zl[k], gc[k], rf[k])) and all(
            plain(t) for t in zl[k]["toks"] + g + rf[k]["toks"])
        if ok:
            nxt.append(k)
    cov.append(("nonplain", len(cur) - len(nxt), len(nxt)))
    cur = nxt
    nxt = []
    for k in cur:
        a = "".join(zl[k]["toks"]).lower()
        b = "".join(rend[k][0]).lower()
        c = "".join(rf[k]["toks"]).lower()
        if a == b == c:
            nxt.append(k)
    cov.append(("different", len(cur) - len(nxt), len(nxt)))
    elig = nxt
    sites, inside, second = [], [], []
    for k in elig:
        zc = cuts_of(zl[k]["toks"], zl[k]["seps"])
        g, bounds = rend[k]
        gcut = cuts_of(g, gc[k]["seps"])
        rc = cuts_of(rf[k]["toks"], rf[k]["seps"])
        for off in sorted(set(zc) | set(gcut)):
            if off not in bounds:
                inside.append((k, off))
                continue
            if (off in zc) == (off in gcut):
                continue
            src = "ZL" if off in zc else "GC"
            mark = zc[off] if src == "ZL" else gcut[off]
            rfm = rc.get(off)
            if invert:
                rfm = None if rfm is not None else "."
            sites.append((k, src, off, mark, rfm))
        # second count: separator attached to each letter, with unit-end flags
        n = len("".join(zl[k]["toks"]))
        zsep, gsep, rsep = [None] * n, [None] * n, [None] * n
        for o, m in zc.items():
            zsep[o - 1] = m
        for o, m in gcut.items():
            gsep[o - 1] = m
        for o, m in rc.items():
            rsep[o - 1] = m
        unit_end = [False] * n
        for o in bounds:
            if 1 <= o <= n:
                unit_end[o - 1] = True
        for i in range(n - 1):
            if not unit_end[i] or (zsep[i] is None) == (gsep[i] is None):
                continue
            src = "ZL" if zsep[i] is not None else "GC"
            rfm = rsep[i]
            if invert:
                rfm = None if rfm is not None else "."
            second.append((k, src, i + 1, zsep[i] if src == "ZL" else gsep[i], rfm))
    return dict(cov=cov, elig=elig, sites=sites, inside=inside, second=second, zl=zl, common=common)


def summarize(sites):
    rows = {}
    for src in ("ZL", "GC"):
        for kind, marks in (("All", ".,"), ("Definite", "."), ("Doubtful", ",")):
            sel = [s for s in sites if s[1] == src and s[3] in marks]
            rows[(src, kind)] = (len({s[0] for s in sel}), len(sel), sum(1 for s in sel if s[4] is None),
                                 sum(1 for s in sel if s[4] == ","), sum(1 for s in sel if s[4] == "."))
    return rows


def verdict(sites_zl, join_zl, sites_gc, join_gc):
    if sites_zl < 50 or sites_gc < 50:
        return "untestable"
    a, b = 3 * join_zl >= 2 * sites_zl, 3 * join_gc >= 2 * sites_gc
    return "supported" if a and b else ("refuted" if not a and not b else "undecided")


def pct(a, b):
    n = (a * 10000 * 2 + b) // (b * 2)
    return "%d.%02d%%" % (n // 100, n % 100)


def baseline(zl, rf):
    common = [k for k in zl if k in rf]
    eq = comp = same = 0
    for k in common:
        a, b = zl[k]["toks"], rf[k]["toks"]
        if OPT["baseline"] == "fold":
            a, b = [x.lower() for x in a], [x.lower() for x in b]
        if len(a) == len(b):
            eq += 1
            comp += len(a)
            same += sum(1 for x, y in zip(a, b) if x == y)
    return len(common), eq, comp, same


def fixtures(table, chk):
    def recs(d):
        return {("f1r", i + 1): parse_text(t, i + 1) for i, t in enumerate(d)}

    def run(z, g, r, invert=False):
        res = analyze(recs(z), recs(g), recs(r), table, invert)
        return res, summarize(res["sites"])

    # following ZL alone: RF keeps the dot
    res, s = run(["oa.si"], ["oasi"], ["oa.si"])
    chk("fixture-follows-ZL", s[("ZL", "Definite")] == (1, 1, 0, 0, 1) and s[("GC", "All")][1] == 0, str(s[("ZL", "All")]))
    # joins all doubtful and definite cuts
    res, s = run(["oa,si", "oa.si"], ["oasi", "oasi"], ["oasi", "oasi"])
    chk("fixture-join-all", s[("ZL", "All")] == (2, 2, 2, 0, 0), str(s[("ZL", "All")]))
    res_i, s_i = run(["oa,si", "oa.si"], ["oasi", "oasi"], ["oasi", "oasi"], invert=True)
    chk("fixture-invert-must-fail", s_i[("ZL", "All")] != s[("ZL", "All")], "inverted joins %s" % str(s_i[("ZL", "All")]))
    # GC cut, ZL none, mixed marks, RF comma
    res, s = run(["oasi", "oasi"], ["oa.si", "o,asi"], ["oa,si", "oasi"])
    chk("fixture-gc-marks", s[("GC", "Definite")] == (1, 1, 0, 1, 0) and s[("GC", "Doubtful")] == (1, 1, 1, 0, 0), str((s[("GC", "Definite")], s[("GC", "Doubtful")])))
    # drawing breaks, also at a line edge
    res, s = run(["oa<->sy", "<~>oasy", "oasy"], ["oasy"] * 3, ["oasy"] * 3)
    chk("fixture-drawing-gap", dict(res["cov"])["drawing"] if False else res["cov"][1][1] == 2, str(res["cov"][1]))
    # high codes and unmapped units become question marks
    res, s = run(["oasy"], ["oa@253;y"], ["oasy"])
    chk("fixture-high-code", res["cov"][2][1] == 1, str(res["cov"][2]))
    # missing key
    z, g, r = recs(["oa.sy", "oa.sy"]), recs(["oasy"]), recs(["oasy", "oasy"])
    res = analyze(z, g, r, table)
    chk("fixture-missing-key", res["cov"][0] == ("missing", 1, 1), str(res["cov"][0]))
    # duplicate keys in a file
    tmp = os.path.join(os.environ.get("TEMP", "."), "t961_dup.txt")
    with open(tmp, "w") as fh:
        fh.write("<f1r.1,@P0>  oa.sy\n<f1r.1,+P0>  oa.sy\n")
    _, dups = load(tmp)
    os.remove(tmp)
    chk("fixture-duplicate-key", len(dups) == 1, str(dups))
    # internal offset of a multi-letter GC unit: d renders eee
    res, s = run(["ee.ei", "eee.i"], ["di", "di"], ["eeei", "eeei"])
    chk("fixture-inside-gc-unit", s[("ZL", "All")][1] == 1 and len(res["inside"]) == 1, "sites %d inside %d" % (s[("ZL", "All")][1], len(res["inside"])))
    # the letterwise count agrees on the fixtures
    res, s = run(["oa,si", "oa.si", "eee.i"], ["oasi", "oasi", "di"], ["oasi", "oa.si", "eeei"])
    chk("fixture-two-counts-agree", sorted(res["sites"]) == sorted(res["second"]), "%d sites" % len(res["sites"]))
    # thresholds
    cases = [((49, 49, 50, 50), "untestable"), ((50, 34, 50, 34), "supported"), ((50, 33, 50, 34), "undecided"),
             ((50, 33, 50, 33), "refuted"), ((50, 34, 49, 49), "untestable"), ((100, 67, 300, 200), "supported"),
             ((100, 66, 300, 200), "undecided")]
    bad = [c for c, v in cases if verdict(*c) != v]
    chk("fixture-thresholds", not bad, "%d of %d boundary cases" % (len(cases) - len(bad), len(cases)))


def run(data, root, out):
    table = json.load(open(os.path.join(root, "results", "t442", "t442b_tables.json")))["GC"]
    checks = []

    def chk(name, ok, detail):
        checks.append((name, "pass" if ok else "FAIL", detail))

    recs = {}
    for rd, fn in FILES.items():
        recs[rd], dups = load(os.path.join(data, "ivtff", fn))
        chk("%s-duplicate-keys" % rd, not dups, "%d duplicates%s" % (len(dups), "".join(" %s:%d" % (fn, ln) for _, ln in dups[:5])))
    res = analyze(recs["ZL"], recs["GC"], recs["RF"], table)
    for (name, ex_e, ex_r), (nm, e, r) in zip(CLAIM_COV, res["cov"]):
        chk("coverage-%s" % name, (e, r) == (ex_e, ex_r), "got excluded %d remaining %d expect %d %d" % (e, r, ex_e, ex_r))
    summ = summarize(res["sites"])
    for key, ex in CLAIM_SITES.items():
        got = summ[key][1:]
        chk("sites-%s-%s" % key, got == ex, "got sites/joined/comma/dot %s expect %s" % (got, ex))
    lines_with = len({s[0] for s in res["sites"]})
    chk("lines-with-disputed-site", lines_with == 680, "got %d expect 680" % lines_with)
    chk("site-decisions", len(res["sites"]) == 961, "got %d expect 961" % len(res["sites"]))
    chk("inside-gc-unit", len(res["inside"]) == 0, "got %d expect 0" % len(res["inside"]))
    chk("two-counts-agree", sorted(res["sites"]) == sorted(res["second"]), "%d vs %d sites" % (len(res["sites"]), len(res["second"])))
    defin = [s for s in res["sites"] if s[3] == "."]
    doub = [s for s in res["sites"] if s[3] == ","]
    chk("definite-all-kept-as-comma", len(defin) == 207 and all(s[4] == "," for s in defin), "%d definite, %d comma" % (len(defin), sum(1 for s in defin if s[4] == ",")))
    chk("doubtful-753-of-754-joined", len(doub) == 754 and sum(1 for s in doub if s[4] is None) == 753,
        "%d doubtful, %d joined" % (len(doub), sum(1 for s in doub if s[4] is None)))
    exc = [s for s in doub if s[4] is not None]
    exs = ["%s.%d after letter %d (%s:%d), source %s, RF %s" % (s[0][0], s[0][1], s[2], FILES["ZL"], res["zl"][s[0]]["line"], s[1], s[4]) for s in exc]
    chk("exception-f89v2.22-after-52", len(exc) == 1 and exc[0][0] == ("f89v2", 22) and exc[0][2] == 52 and exc[0][1] == "ZL" and exc[0][4] == ",", "; ".join(exs))
    chk("no-dot-in-RF", all(s[4] != "." for s in res["sites"]), "%d RF dots" % sum(1 for s in res["sites"] if s[4] == "."))
    chk("join-share-ZL", pct(summ[("ZL", "All")][2], summ[("ZL", "All")][1]) == "90.08%", pct(summ[("ZL", "All")][2], summ[("ZL", "All")][1]))
    chk("join-share-GC", pct(summ[("GC", "All")][2], summ[("GC", "All")][1]) == "76.51%", pct(summ[("GC", "All")][2], summ[("GC", "All")][1]))
    v = verdict(summ[("ZL", "All")][1], summ[("ZL", "All")][2], summ[("GC", "All")][1], summ[("GC", "All")][2])
    chk("verdict-supported", v == "supported", v)
    nc, eq, comp, same = baseline(recs["ZL"], recs["RF"])
    chk("baseline-common-keys", nc == 4119, "got %d expect 4119 (not decisive)" % nc)
    chk("baseline-equal-token-counts", "%.3f" % (eq / nc) == "0.732", "got %.3f expect .732 (not decisive)" % (eq / nc))
    chk("baseline-compared-tokens", comp == 24507, "got %d expect 24507 (not decisive)" % comp)
    chk("baseline-word-identity", "%.3f" % (same / comp) == "0.933", "got %.3f expect .933 (not decisive)" % (same / comp))
    fixtures(table, chk)
    if out:
        os.makedirs(out, exist_ok=True)

        def wr(name, head, rows):
            with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as fh:
                w = csv.writer(fh, lineterminator="\n")
                w.writerow(head)
                w.writerows(rows)

        wr("sites.csv", ["page", "line", "source", "offset", "source_mark", "rf_mark", "zl_file_line"],
           [[k[0], k[1], src, off, mark, "" if rfm is None else rfm, "%s:%d" % (FILES["ZL"], res["zl"][k]["line"])]
            for k, src, off, mark, rfm in res["sites"]])
        wr("summary.csv", ["source", "kind", "lines", "sites", "joins", "rf_comma", "rf_dot", "join_share"],
           [[s, k, v[0], v[1], v[2], v[3], v[4], pct(v[2], v[1]) if v[1] else ""] for (s, k), v in summ.items()])
        wr("coverage.csv", ["step", "excluded", "remaining"], res["cov"])
        wr("checks.csv", ["check", "result", "detail"], checks)
    return checks, summ, res


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    sweep = False
    for a in sys.argv[1:]:
        if a == "--sweep":
            sweep = True
        elif a.startswith("--unstated="):
            k, v = a[len("--unstated="):].split("=")
            assert k in OPT and v in CHOICES[k], a
            OPT[k] = v
    data, out = args[0], args[1]
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    if not sweep:
        checks, summ, res = run(data, root, out)
        for c in checks:
            if c[1] == "FAIL":
                print(*c, sep="\t")
        print("coverage:", res["cov"])
        print("summary:", {"%s-%s" % k: v[1:] for k, v in summ.items()})
        return
    base = dict(OPT)
    rows = []
    for key, vals in CHOICES.items():
        for v in vals:
            OPT.clear()
            OPT.update(base)
            OPT[key] = v
            try:
                checks, summ, res = run(data, root, None)
            except Exception as exc:
                rows.append([key, v, "default" if v == base[key] else "variant", "n/a", type(exc).__name__, ""])
                continue
            fails = [c[0] for c in checks if c[1] == "FAIL"]
            rows.append([key, v, "default" if v == base[key] else "variant", len(fails), " ".join(fails[:6]),
                         "elig %d ZL %d/%d GC %d/%d" % (len(res["elig"]), summ[("ZL", "All")][1], summ[("ZL", "All")][2],
                                                       summ[("GC", "All")][1], summ[("GC", "All")][2])])
    OPT.clear()
    OPT.update(base)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "unstated.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "value", "kind", "failing_checks", "first_failures", "eligible and sites/joined"])
        w.writerows(rows)


if __name__ == "__main__":
    main()
