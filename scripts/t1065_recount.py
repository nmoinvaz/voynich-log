"""T1065: independent recount of T840's label word-division audit (stdlib only)."""
import csv
import os
import re
import sys

DEFAULTS = {
    "loc": "strict",    # strict | any: marker pattern of an L locus
    "alt": "1",         # 1 | 2: which [a:b] reading
    "brk": "dot",       # dot | drop: <-> handling
    "brace": "keep",    # keep | drop: {x} contents
    "atnum": "keep",    # keep | drop: @NNN; tokens
    "glyph": "tok",     # tok | chsh | letter
    "page": "any",      # any | rv: which page names
}

LOCUS = re.compile(r"^<([A-Za-z0-9]+)\.(\d+),([^>]*)>\s*(.*?)\s*$")
STRICT = re.compile(r"^[@+*=&~]L[a-z0-9]$")
ANYMARK = re.compile(r"^.L.$")
COMMENT = re.compile(r"<![^>]*>")
ALT = re.compile(r"\[([^\]:]*)(?::([^\]]*))?\]")
TAG = re.compile(r"<[^>]*>")
GLYPHS = {
    "tok": re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]"),
    "chsh": re.compile(r"ch|sh|[a-z]"),
    "letter": re.compile(r"[a-z]"),
}
CLASSES = ["missing", "duplicate", "unreadable", "different", "identical"]


def lower_priority():
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def clean(text, o):
    s = COMMENT.sub("", text)
    s = s.replace("<->", "." if o["brk"] == "dot" else "")
    if o["alt"] == "1":
        s = ALT.sub(lambda m: m.group(1), s)
    else:
        s = ALT.sub(lambda m: m.group(2) if m.group(2) is not None else m.group(1), s)
    if o["brace"] == "drop":
        s = re.sub(r"\{[^}]*\}", "", s)
    else:
        s = s.replace("{", "").replace("}", "")
    s = TAG.sub("", s)
    if o["atnum"] == "drop":
        s = re.sub(r"@\d+;", "", s)
    return re.sub(r"\s+", "", s)


def pieces_of(cleaned):
    return [p for p in re.split(r"[.,]", cleaned) if p]


def read(path, o, admit_all=False):
    """Return (records, excluded). A record is a dict in file order."""
    recs, excl = [], []
    pat = ANYMARK if o["loc"] == "any" else STRICT
    with open(path, encoding="utf-8", newline="") as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip("\r\n")
            m = LOCUS.match(line)
            if not m:
                continue
            page, num, mark, text = m.groups()
            if len(mark) < 2 or mark[1] != "L":
                continue
            if o["page"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            c = clean(text, o)
            ps = pieces_of(c)
            rec = {"line": ln, "page": page, "num": int(num), "mark": mark,
                   "clean": c, "pieces": ps}
            if admit_all or pat.match(mark):
                recs.append(rec)
            else:
                excl.append(rec)
    return recs, excl


def eligible(ps, o):
    g = GLYPHS[o["glyph"]]
    return [p for p in ps if re.fullmatch(r"[a-z]+", p) and len(g.findall(p)) >= 2]


def build(recs):
    d = {}
    for r in recs:
        d.setdefault((r["page"], r["num"]), []).append(r)
    return d


def side(rs, o):
    if rs is None:
        return None
    ps = [p for r in rs for p in r["pieces"]]
    cat = "".join(ps)
    return {"n": len(rs), "raw": len(ps), "elig": len(eligible(ps, o)), "cat": cat,
            "readable": bool(re.fullmatch(r"[a-z]+", cat)),
            "comma": any("," in r["clean"] for r in rs),
            "line": rs[0]["line"]}


def classify(a, b):
    if a is None or b is None:
        return "missing"
    if a["n"] > 1 or b["n"] > 1:
        return "duplicate"
    if not a["readable"] or not b["readable"]:
        return "unreadable"
    return "identical" if a["cat"] == b["cat"] else "different"


def compare(recs_a, recs_b, o):
    da, db = build(recs_a), build(recs_b)
    keys = list(da)
    keys += [k for k in db if k not in da]
    rows = []
    for k in keys:
        a, b = side(da.get(k), o), side(db.get(k), o)
        ea = a["elig"] if a else 0
        eb = b["elig"] if b else 0
        rows.append({
            "page": k[0], "num": k[1], "cls": classify(a, b),
            "a_line": a["line"] if a else "", "b_line": b["line"] if b else "",
            "a_raw": a["raw"] if a else 0, "b_raw": b["raw"] if b else 0,
            "a_elig": ea, "b_elig": eb,
            "comma": bool((a and a["comma"]) or (b and b["comma"])),
        })
    return rows


def summarize(rows, comma_free=False):
    sel = [r for r in rows if not (comma_free and r["comma"])]
    out = {}
    for c in CLASSES:
        rs = [r for r in sel if r["cls"] == c]
        out[c] = {
            "keys": len(rs),
            "a": sum(r["a_elig"] for r in rs), "b": sum(r["b_elig"] for r in rs),
            "a_gain": sum(max(r["a_elig"] - r["b_elig"], 0) for r in rs),
            "b_gain": sum(max(r["b_elig"] - r["a_elig"], 0) for r in rs),
            "raw": sum(r["a_raw"] - r["b_raw"] for r in rs),
        }
        out[c]["net"] = out[c]["a"] - out[c]["b"]
    out["all"] = {k: sum(out[c][k] for c in CLASSES)
                  for k in ("keys", "a", "b", "a_gain", "b_gain", "raw", "net")}
    out["D"] = out["identical"]["net"]
    out["filter"] = out["identical"]["net"] - out["identical"]["raw"]
    return out


def run(dl, o, swap=False, selfcopy=False, admit_all=False):
    zl, zx = read(os.path.join(dl, "ZL3b-n.txt"), o, admit_all)
    it, ix = read(os.path.join(dl, "IT2a-n.txt"), o, admit_all)
    assert len(zl) > 700 and len(it) > 700, (len(zl), len(it))
    if selfcopy:
        it = zl
    if swap:
        zl, it = it, zl
    rows = compare(zl, it, o)
    return rows, summarize(rows), summarize(rows, True), (zl, zx, it, ix)


def write_csv(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main(argv):
    lower_priority()
    dl, out = argv[1], argv[2]
    o = dict(DEFAULTS)
    for a in argv[3:]:
        if a == "--set":
            continue
        k, v = a.split("=")
        assert k in o, k
        o[k] = v
    os.makedirs(out, exist_ok=True)
    rows, s, sc, (zl, zx, it, ix) = run(dl, o)
    _, sall, _, _ = run(dl, o, admit_all=True)[0:4]
    write_csv(os.path.join(out, "loci.csv"),
              ["page", "num", "cls", "zl_line", "it_line", "zl_raw", "it_raw",
               "zl_elig", "it_elig", "comma"],
              [[r["page"], r["num"], r["cls"], r["a_line"], r["b_line"], r["a_raw"],
                r["b_raw"], r["a_elig"], r["b_elig"], int(r["comma"])] for r in rows])
    hdr = ["class", "keys", "zl_words", "it_words", "zl_gain", "it_gain", "net", "raw_net"]
    for name, ss in (("classes.csv", s), ("classes_nocomma.csv", sc), ("classes_alllocators.csv", sall)):
        write_csv(os.path.join(out, name), hdr,
                  [[c, ss[c]["keys"], ss[c]["a"], ss[c]["b"], ss[c]["a_gain"], ss[c]["b_gain"],
                    ss[c]["net"], ss[c]["raw"]] for c in CLASSES + ["all"]])
    ex = [["zl", r["page"], r["num"], r["mark"], r["line"], len(r["pieces"])] for r in zx]
    ex += [["it", r["page"], r["num"], r["mark"], r["line"], len(r["pieces"])] for r in ix]
    write_csv(os.path.join(out, "excluded.csv"), ["file", "page", "num", "marker", "line", "raw_pieces"], ex)
    print("loci", len(zl), len(it), "excluded", len(zx), len(ix))
    for c in CLASSES + ["all"]:
        print(c, s[c])
    print("D", s["D"], "filter", s["filter"], "raw", s["identical"]["raw"])
    print("nocomma identical", sc["identical"]["keys"], "D", sc["D"], "all net", sc["all"]["net"])
    print("alllocators identical", sall["identical"]["keys"], "D", sall["D"], "all net", sall["all"]["net"])


if __name__ == "__main__":
    main(sys.argv)
