"""T1046: independent recount of T832's P-line ID pairing. Standard library only.

Usage: t1046_recount.py IVTFF_DIR TABLES_JSON OUT_DIR [--bracket=first|second] [--brace=keep|atomic|drop]
       [--apos=literal|drop] [--gccode=literal|unknown] [--fros] [--tag=NAME]
Writes OUT_DIR/<tag>/{checks.csv,pairs.csv,log.txt}. The default reading is the one fixed in plan.md.
"""
import csv, json, os, random, re, sys
from fractions import Fraction

OPTS = {"bracket": "first", "brace": "keep", "apos": "literal", "fros": False, "gccode": "literal", "tag": "default"}
args = [a for a in sys.argv[1:] if not a.startswith("--")]
for a in sys.argv[1:]:
    if a.startswith("--"):
        k, _, v = a[2:].partition("=")
        OPTS[k] = v if v else True
IVTFF, TABLES, OUT = args[0], args[1], args[2]
OUT = os.path.join(OUT, OPTS["tag"])
os.makedirs(OUT, exist_ok=True)

FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt", "GC": "GC2a-n.txt"}
GC = json.load(open(TABLES))["GC"]
MIN_UNITS = 15
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s, flush=True)


HEAD = re.compile(r"^<([^.,>]+)>\s+<!(.*)>")
LOCUS = re.compile(r"^<([^.>]+)\.([^,>]+),(\S+)>\s*(.*)$")
CODE = re.compile(r"@\d+;")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")


def read(reading):
    lang, loci = {}, []
    with open(os.path.join(IVTFF, FILES[reading])) as f:
        for n, ln in enumerate(f, 1):
            ln = ln.rstrip("\n")
            m = HEAD.match(ln)
            if m:
                v = re.search(r"\$L=(\S)", m.group(2))
                lang[m.group(1)] = v.group(1) if v else None
                continue
            m = LOCUS.match(ln)
            if m:
                loci.append((m.group(1), m.group(2), m.group(3), m.group(4), n))
    return lang, loci


def clean(text, reading):
    text = re.sub(r"<[^>]*>", "", text)
    if reading == "ZL":
        def alt(m):
            parts = m.group(1).split(":")
            return parts[0] if OPTS["bracket"] == "first" else parts[-1]
        text = re.sub(r"\[([^\]]*)\]", alt, text)
        if OPTS["brace"] == "drop":
            text = re.sub(r"\{[^}]*\}", "", text)
        elif OPTS["brace"] == "atomic":
            text = re.sub(r"\{([^}]*)\}", lambda m: "\x01" + m.group(1) + "\x02", text)
        else:
            text = text.replace("{", "").replace("}", "")
    return text.replace(".", "").replace(",", "")


def to_items(text, reading):
    items = []

    def add_letters(s):
        if items and items[-1][0] == "L":
            items[-1] = ("L", items[-1][1] + s)
        else:
            items.append(("L", s))

    k = 0
    while k < len(text):
        c = text[k]
        m = CODE.match(text, k)
        if m:
            items.append(("X", "?" if reading == "GC" and OPTS["gccode"] == "unknown" else m.group(0)))
            k = m.end()
            continue
        if c == "\x01":
            e = text.index("\x02", k)
            items.append(("X", "{" + text[k + 1:e] + "}"))
            k = e + 1
            continue
        if reading == "GC":
            v = GC.get(c, "?")
            if v == "?":
                items.append(("X", "?"))
            else:
                add_letters(v)
        elif "a" <= c <= "z":
            add_letters(c)
        elif c == "'" and OPTS["apos"] == "drop":
            pass
        else:
            items.append(("X", c))
        k += 1
    return items


def units(text, reading):
    out = []
    for kind, s in to_items(clean(text, reading), reading):
        if kind == "L":
            out.extend(GLYPH.findall(s))
        else:
            out.append(s)
    return tuple(out)


def lev(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y)))
        prev = cur
    return prev[-1]


def lev_matrix(a, b):
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i
    for j in range(len(b) + 1):
        d[0][j] = j
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
    return d[-1][-1]


def classify(ids, D):
    """Per id: (nearest id or None on a tie, matched, swap, flag, tie)."""
    nearest, colnear, out = {}, {}, {}
    for i in ids:
        best = min(D[i, j] for j in ids)
        who = [j for j in ids if D[i, j] == best]
        nearest[i] = who[0] if len(who) == 1 else None
    for j in ids:
        best = min(D[k, j] for k in ids)
        who = [k for k in ids if D[k, j] == best]
        colnear[j] = who[0] if len(who) == 1 else None
    for i in ids:
        nb = nearest[i]
        matched = nb == i
        swap = nb is not None and nb != i and nearest[nb] == i and colnear[i] == nb
        flag = False
        if nb is not None and nb != i and colnear[nb] == i and len(ids) >= 2:
            d = D[i, nb]
            row = sorted(D[i, j] for j in ids)
            col = sorted(D[k, nb] for k in ids)
            flag = (d <= Fraction(1, 10) and row[1] - d >= Fraction(15, 100)
                    and col[1] - d >= Fraction(15, 100) and D[i, i] >= Fraction(3, 10))
        out[i] = (nb, matched, swap, flag, nb is None)
    return out


def pid_str(i):
    return f"{i[0]}.{i[1]}"


def audit(zl_units, ot_units):
    """zl_units {id: (units, lineno)}; ot_units {id: [(units, lineno), ...]}"""
    status, elig = {}, {}
    for pid, (u, _) in zl_units.items():
        c = ot_units.get(pid, [])
        if not c:
            status[pid] = "missing"
        elif len(c) > 1:
            status[pid] = "duplicate"
        elif len(u) < MIN_UNITS or len(c[0][0]) < MIN_UNITS:
            status[pid] = "short"
        else:
            status[pid] = "eligible"
            elig.setdefault(pid[0], []).append(pid)
    rows = []
    tot = {"matched": 0, "tie": 0, "swap": 0, "flag": 0, "other": 0}
    for page, ids in elig.items():
        D = {}
        for i in ids:
            for j in ids:
                a, b = zl_units[i][0], ot_units[j][0][0]
                D[i, j] = Fraction(lev(a, b), max(len(a), len(b)))
        cl = classify(ids, D)
        for i in ids:
            nb, matched, swap, flag, tie = cl[i]
            res = "match" if matched else ("tie" if tie else "other")
            tot["matched" if matched else ("tie" if tie else "other")] += 1
            tot["swap"] += swap
            tot["flag"] += flag
            row = sorted(D[i, j] for j in ids)
            rows.append((pid_str(i), "eligible", zl_units[i][1], ot_units[i][0][1], len(zl_units[i][0]),
                         len(ot_units[i][0][0]), f"{float(D[i, i]):.4f}", pid_str(nb) if nb else "", len(ids),
                         res, int(swap), int(flag), f"{float(row[1] - row[0]):.4f}" if len(row) > 1 else ""))
    for pid, s in status.items():
        if s != "eligible":
            o = ot_units.get(pid)
            rows.append((pid_str(pid), s, zl_units[pid][1], o[0][1] if o else "", len(zl_units[pid][0]),
                         len(o[0][0]) if o else "", "", "", "", s, 0, 0, ""))
    cnt = {s: sum(1 for v in status.values() if v == s) for s in ("missing", "duplicate", "short", "eligible")}
    return status, rows, cnt, tot


def build(reading):
    lang, loci = read(reading)
    out = {}
    for page, num, typ, text, ln in loci:
        if typ[1:2] == "P":
            out.setdefault((page, num), []).append((units(text, reading), ln))
    return lang, out


def main():
    log("options", OPTS)
    lang_zl, zl = build("ZL")
    _, it = build("IT")
    _, gc = build("GC")
    inv = {}
    for (page, num), v in zl.items():
        if lang_zl.get(page) in ("A", "B") and (OPTS["fros"] or page != "fRos"):
            inv[page, num] = v[0]
    sec = {s: sum(1 for (p, _) in inv if lang_zl[p] == s) for s in "AB"}
    log("inventory", len(inv), sec, "ZL duplicate ids", sum(1 for v in zl.values() if len(v) > 1))
    checks = []

    def chk(name, expected, observed, case=""):
        ok = "pass" if str(expected) == str(observed) else "FAIL"
        checks.append((name, expected, observed, ok, case))
        log("check", name, "| expected", expected, "| observed", observed, "|", ok, case)

    log("-- controls")
    for a, b, d in [("kitten", "sitting", 3), ("", "abc", 3), ("abc", "abc", 0), ("flaw", "lawn", 2), ("ab", "ba", 2)]:
        chk(f"lev {a!r} {b!r}", d, lev(tuple(a), tuple(b)))
    rnd = random.Random(1046)
    bad = 0
    for _ in range(200):
        a = tuple(rnd.choice("abcd") for _ in range(rnd.randint(0, 12)))
        b = tuple(rnd.choice("abcd") for _ in range(rnd.randint(0, 12)))
        bad += lev(a, b) != lev_matrix(a, b)
    chk("lev routines disagree on 200 pairs", 0, bad)
    chk("glyphs cthar", ("cth", "a", "r"), units("cthar", "ZL"))
    chk("glyphs shckhy", ("sh", "ckh", "y"), units("shckhy", "ZL"))
    chk("glyphs across separators", ("cph", "f", "y"), units("c.p,hfy", "ZL"))
    chk("code is one literal", ("o", "@164;", "r"), units("o.@164;.r", "ZL"))
    chk("GC units convert", ("ch", "o", "y"), units("1o9", "GC"))
    base = {str(k): tuple(rnd.choice("abcdefgh") for _ in range(20 + k)) for k in range(1, 7)}
    toy_zl = {("t", k): (v, int(k)) for k, v in base.items()}
    t_ot = {("t", k): [(v, int(k))] for k, v in base.items()}
    t_ot[("t", "1")], t_ot[("t", "2")] = [(base["2"], 2)], [(base["1"], 1)]
    t_ot[("t", "3")] = [(base["3"][:5], 3)]
    del t_ot[("t", "6")]
    t_ot[("t", "5")] = t_ot[("t", "5")] + [(base["5"], 9)]
    st, rows, cnt, tot = audit(toy_zl, t_ot)
    chk("toy missing/duplicate/short/eligible", (1, 1, 1, 3),
        (cnt["missing"], cnt["duplicate"], cnt["short"], cnt["eligible"]))
    chk("toy swap: matched, swapped IDs", (1, 2), (tot["matched"], tot["swap"]))
    st, rows, cnt, tot = audit(dict(inv), {k: [v] for k, v in inv.items()})
    log("self ZL", cnt, tot)
    chk("self control: swaps and flags", 0, tot["flag"] + tot["swap"])
    chk("self control: own number nearest or tied", cnt["eligible"], tot["matched"] + tot["tie"])
    mut, pages = {}, {}
    for k in inv:
        pages.setdefault(k[0], []).append(k)
        mut[k] = [inv[k]]
    for ks in pages.values():
        if len(ks) >= 2:
            mut[ks[0]], mut[ks[1]] = [inv[ks[1]]], [inv[ks[0]]]
    st, rows, cnt, tot = audit(dict(inv), mut)
    chk("mutation (first two IDs per page swapped) lowers matches", True, tot["matched"] < cnt["eligible"])
    log("mutation", cnt, tot)
    if any(c[3] == "FAIL" for c in checks):
        log("CONTROL FAILED; not scoring")
        write(checks, [])
        return

    exp = {"IT": dict(union=4024, missing=1, duplicate=0, short=164, eligible=3859, matched=3859),
           "GC": dict(union=4024, missing=0, duplicate=0, short=166, eligible=3858, matched=3858)}
    allrows = []
    for tag, other in (("IT", it), ("GC", gc)):
        log("-- scoring ZL3b vs", tag)
        st, rows, cnt, tot = audit(inv, other)
        e = exp[tag]
        chk(f"{tag} union IDs", e["union"], len(inv))
        for s in ("missing", "duplicate", "short", "eligible"):
            ids = [f"{pid_str(k)}@{FILES['ZL']}:{inv[k][1]}" for k, v in st.items() if v == s]
            case = " ".join(ids) if s == "missing" else (" ".join(ids[:6]) if cnt[s] != e[s] else "")
            chk(f"{tag} {s}", e[s], cnt[s], case)
        chk(f"{tag} own number is the unique nearest line", e["matched"], tot["matched"])
        chk(f"{tag} reciprocal swaps", 0, tot["swap"])
        chk(f"{tag} flags", 0, tot["flag"])
        chk(f"{tag} ties", 0, tot["tie"])
        chk(f"{tag} nearest is another line", 0, tot["other"])
        for r in rows:
            if r[9] in ("tie", "other"):
                log("fail case", tag, r[0], f"{FILES['ZL']}:{r[2]}", f"{FILES[tag]}:{r[3]}", r[9], "d", r[6], "nearest", r[7])
                checks.append((f"{tag} case {r[9]}", "match", r[9], "FAIL", f"{FILES['ZL']}:{r[2]} {FILES[tag]}:{r[3]} {r[0]}"))
        allrows += [(tag,) + r for r in rows]
    write(checks, allrows)


def write(checks, rows):
    with open(os.path.join(OUT, "checks.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["check", "expected", "observed", "result", "case"])
        w.writerows(checks)
    with open(os.path.join(OUT, "pairs.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["reading", "id", "status", "zl_line", "other_line", "zl_units", "other_units", "nominal_dist",
                    "nearest", "page_candidates", "result", "swap", "flag", "margin"])
        w.writerows(rows)
    with open(os.path.join(OUT, "log.txt"), "w") as f:
        f.write("\n".join(LOG) + "\n")


main()
