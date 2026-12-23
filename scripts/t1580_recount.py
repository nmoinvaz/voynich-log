"""T1580: independent recount of T783's star and plant-ID comment stability across ZL editions.

Usage: python3 -I -B scripts/t1580_recount.py DL OUT
DL is the data folder (ivtff/ and t748_zl/ inside). OUT is the results folder.
Standard library only. Does not import or run any t781, t782 or t783 code.
"""
import csv
import hashlib
import os
import random
import re
import sys

DL = sys.argv[1]
OUT = sys.argv[2]

REF = "ivtff/ZL3b-n.txt"
EDITIONS = [
    ("1b", "t748_zl/ZL_ivtff_1b.txt"),
    ("1c", "t748_zl/ZL_ivtff_1c.txt"),
    ("1r", "t748_zl/ZL_ivtff_1r.txt"),
    ("2b", "t748_zl/ZL_ivtff_2b.txt"),
    ("3a", "t748_zl/ZL3a-n.txt"),
    ("3b", REF),
]
DROP_PAGES = {"f108v", "f111r", "f111v", "f116r"}

HDR = re.compile(r"^<([^>.,;]+)>\s+<!(.*)>\s*$")
LINE = re.compile(r"^<([^>.,;]+)\.(\d+)([,;:][^>]*)?>\s*(.*)$")
STAR = re.compile(r"^#\s*(Light|Dark|Darkish|Lightish)\s+star", re.I)
PLANT = re.compile(r"^#\s*Plant ID:\s*(.*?)\s*$", re.I)

VARIANTS = {
    "default": {},
    "planned_h3_only": {"pages": "h3"},
    "darkish_light": {"dark": {"dark"}},
    "dotq_dotted": {"dotq": "dotted"},
    "dotq_not": {"dotq": "not"},
    "pick_first": {"pick": "first"},
    "pick_rank": {"pick": "rank"},
    "lastline_own": {"lastline": "own"},
    "dotden_allstar": {"dotden": "allstar"},
}
BASE = {"pages": "all", "dark": {"dark", "darkish"}, "dotq": "exclude", "pick": "last",
        "lastline": "next", "dotden": "eligible"}


def read_lines(rel):
    with open(os.path.join(DL, rel), encoding="latin-1") as f:
        return f.read().split("\n")


def parse(lines):
    """pages: ordered list of dicts with hdr, lines, plant."""
    pages = []
    cur = None
    pend = []
    plant_open = None
    for i, raw in enumerate(lines, 1):
        ln = raw.rstrip()
        m = HDR.match(ln)
        if m:
            cur = {"name": m.group(1), "hdr": m.group(2), "lines": [], "plant": None,
                   "orphans": [], "ln": i}
            pages.append(cur)
            pend = []
            plant_open = None
            continue
        if cur is None:
            continue
        if ln.startswith("#"):
            pm = PLANT.match(ln)
            if pm:
                cur["plant"] = [pm.group(1), i]
                plant_open = cur["plant"] if pm.group(1).endswith(",") else None
                continue
            if plant_open is not None:
                plant_open[0] += " " + ln[1:].strip()
                plant_open = None
                continue
            if STAR.match(ln):
                pend.append((ln, i))
            continue
        plant_open = None
        m = LINE.match(ln)
        if m and m.group(1) == cur["name"]:
            cur["lines"].append({"n": int(m.group(2)), "flags": (m.group(3) or "")[1:],
                                 "text": m.group(4), "ln": i, "stars": pend})
            pend = []
    return pages


def paragraphs(page):
    """list of (first_index, last_index) over page['lines'], by end marks."""
    out = []
    start = 0
    ls = page["lines"]
    for j, l in enumerate(ls):
        if "<$>" in l["text"]:
            out.append((start, j))
            start = j + 1
    if start < len(ls):
        out.append((start, len(ls) - 1))
    return out


def star_class(text, opt):
    m = STAR.match(text)
    shade = m.group(1).lower()
    dark = shade in opt["dark"]
    pm = re.search(r"([\[\d/?|\]]*\d[\d/?|\]]*)\s+points", text)
    pts = None
    if pm and pm.group(1) in ("7", "8"):
        pts = int(pm.group(1))
    dm = re.search(r"dotted(\?)?", text, re.I)
    if dm is None:
        dotted = False
    elif dm.group(1):
        dotted = {"exclude": None, "dotted": True, "not": False}[opt["dotq"]]
    else:
        dotted = True
    return {"dark": dark, "points": pts, "dotted": dotted, "text": text}


def paragraph_stars(page, opt):
    """returns list per paragraph: star class dict or None; plus orphans count."""
    paras = paragraphs(page)
    owned = [[] for _ in paras]
    orphans = 0
    for k, (a, b) in enumerate(paras):
        for j in range(a, b + 1):
            for (t, ln) in page["lines"][j]["stars"]:
                if j == a:
                    owner = k
                elif j == b and opt["lastline"] == "next":
                    owner = k + 1
                else:
                    owner = k
                if owner >= len(paras):
                    orphans += 1
                    continue
                rank = 2 if j == a else (1 if (j == b and opt["lastline"] == "next") else 0)
                owned[owner].append((j, t, ln, rank))
    res = []
    for k in range(len(paras)):
        if not owned[k]:
            res.append(None)
            continue
        if opt["pick"] == "rank":
            owned[k].sort(key=lambda x: (x[3], x[2]))
        else:
            owned[k].sort(key=lambda x: x[2])
        pick = owned[k][0] if opt["pick"] == "first" else owned[k][-1]
        c = star_class(pick[1], opt)
        c["ln"] = pick[2]
        c["all_ln"] = [x[2] for x in owned[k]]
        res.append(c)
    return res, orphans


def edition_view(pages, opt):
    """key -> dict(star class, first line ln, index in page, npara) for every paragraph."""
    view = {}
    orph = 0
    for p in pages:
        stars, o = paragraph_stars(p, opt)
        orph += o
        paras = paragraphs(p)
        for k, (a, b) in enumerate(paras):
            first = p["lines"][a]
            view[(p["name"], first["n"])] = {"star": stars[k], "ln": first["ln"], "k": k,
                                              "page": p["name"]}
    return view, orph


def ref_units(pages, view, opt):
    """reference points and dot units from the 3b pages."""
    pts, dots = [], []
    pageinfo = {}
    use = [p for p in pages if "Q=T" in p["hdr"] and "L=B" in p["hdr"]
           and (opt["pages"] == "all" or "H=3" in p["hdr"]) and p["name"] not in DROP_PAGES]
    for p in use:
        paras = paragraphs(p)
        elig, allstar = [], []
        for k, (a, b) in enumerate(paras):
            if k == 0:
                continue
            key = (p["name"], p["lines"][a]["n"])
            st = view[key]["star"]
            if st is None:
                continue
            allstar.append(key)
            if st["points"] in (7, 8):
                pts.append(key)
            if not st["dark"] and st["dotted"] is not None:
                elig.append(key)
        den = elig if opt["dotden"] == "eligible" else allstar
        nd = sum(1 for key in elig if view[key]["star"]["dotted"])
        frac = nd / len(den) if den else 0.0
        pageinfo[p["name"]] = {"elig": len(elig), "dotted": nd, "frac": frac}
        if frac >= 0.4:
            dots.extend(elig)
    return use, pts, dots, pageinfo


def status(view, key, kind):
    """class of a key in an edition view, or None if not a unit there."""
    v = view.get(key)
    if v is None:
        return ("lost", "no paragraph")
    st = v["star"]
    if st is None:
        return ("lost", "no star comment")
    if kind == "pts":
        if st["points"] in (7, 8):
            return ("unit", st["points"])
        return ("lost", "points not 7 or 8")
    if st["dark"]:
        return ("lost", "dark")
    if st["dotted"] is None:
        return ("lost", "dotted unclear")
    return ("unit", st["dotted"])


def compare(ref_view, ed_view, keys, kind):
    res = {}
    for key in keys:
        r = status(ref_view, key, kind)
        e = status(ed_view, key, kind)
        if e[0] == "lost":
            res[key] = ("lost", e[1])
        elif e[1] == r[1]:
            res[key] = ("match", "")
        else:
            res[key] = ("changed", "%s>%s" % (r[1], e[1]))
    return res


def run_variant(name, over, cache):
    opt = dict(BASE)
    opt.update(over)
    views = {}
    for ed, rel in EDITIONS:
        views[ed] = edition_view(cache[ed], opt)
    ref_view = views["3b"][0]
    use, pts, dots, pageinfo = ref_units(cache["3b"], ref_view, opt)
    results = {}
    for ed, _ in EDITIONS:
        results[ed] = {"pts": compare(ref_view, views[ed][0], pts, "pts"),
                       "dot": compare(ref_view, views[ed][0], dots, "dot")}
    nstar = 0
    for p in use:
        st, _ = paragraph_stars(p, opt)
        nstar += sum(1 for x in st[1:] if x)
    return {"nstar": nstar, "opt": opt, "views": views, "use": use, "pts": pts, "dots": dots,
            "pageinfo": pageinfo, "results": results}



# the reviewed code's reading, written here from its description: the latest star comment
# stays pending until a paragraph starts and is stored on that paragraph's first line
def conv_entries(pages, direct):
    out = {}
    for p in pages:
        h = p["hdr"]
        if "Q=T" not in h or "I=S" not in h or p["name"] in DROP_PAGES:
            continue
        first, pending, at_start = False, None, True
        for l in p["lines"]:
            if l["stars"]:
                pending = " ".join(l["stars"][-1][0][1:].lower().split())
            start = ("<%>" in l["text"]) if direct else at_start
            at_start = "<$>" in l["text"]
            if not start:
                continue
            if first and pending:
                out[(p["name"], l["n"])] = (pending, l["ln"])
            first = True
            pending = None
    return out


def conv_design(entries):
    n, dotted = {}, {}
    pts, dot = {}, {}
    for key, (note, _) in entries.items():
        n[key[0]] = n.get(key[0], 0) + 1
        if "dotted" in note and "dark" not in note:
            dotted[key[0]] = dotted.get(key[0], 0) + 1
        m = re.search(r"(?:^|\s)([78]) points?\b", note)
        if m:
            pts[key] = m.group(1)
    for key, (note, _) in entries.items():
        if 5 * dotted.get(key[0], 0) >= 2 * n[key[0]] and "dark" not in note:
            dot[key] = "dotted" if "dotted" in note else "undotted"
    return {"pts": pts, "dot": dot}

# plant part ---------------------------------------------------------------

GROUPS = [
    ("scabiosa", r"scabiosa"),
    ("silene", r"silene"),
    ("thistle", r"thistle"),
    ("primula", r"primul"),
    ("boragine", r"boragine"),
    ("tamus", r"tamus"),
    ("herba paris", r"herba\W+paris|\[herba\]\s*paris"),
    ("crassulatea", r"crassulatea"),
    ("arum", r"\barum\b"),
    ("artichoke", r"artichoke"),
]
# page pairs from the T782 report table, with its "Apart" column
T782_PAIRS = [
    ("scabiosa", "f10r", "f33v", 45), ("scabiosa", "f10r", "f34r", 46),
    ("silene", "f8v", "f11r", 5), ("thistle", "f40v", "f54r", 27),
    ("thistle", "f41r", "f54r", 26), ("boragine", "f30v", "f46v", 32),
    ("boragine", "f30v", "f56r", 51), ("boragine", "f46v", "f56r", 19),
    ("tamus", "f17v", "f49r", 63), ("herba paris", "f5r", "f15v", 19),
    ("crassulatea", "f3r", "f13v", 19), ("arum", "f27r", "f42r", 30),
    ("arum", "f28r", "f42r", 28), ("artichoke", "f40v", "f50r", 19),
]
T782_ADJ = [("scabiosa", "f33v", "f34r"), ("thistle", "f40v", "f41r"),
            ("primula", "f39v", "f40r"), ("arum", "f27r", "f28r")]


def para_words(page):
    n = 0
    for l in page["lines"]:
        fl = l["flags"]
        if len(fl) < 2 or fl[1] != "P":
            continue
        t = l["text"]
        t = re.sub(r"<[-~]>", ".", t)
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\[([^\]:|]*)[:|][^\]]*\]", r"\1", t)
        t = t.replace("{", "").replace("}", "").replace("'", "")
        t = re.sub(r"@\d+;", "", t)
        n += len([w for w in re.split(r"[.,]", t) if w.strip()])
    return n


def herbal_order(pages):
    out = []
    for p in pages:
        h = p["hdr"]
        if "I=H" in h and re.search(r"L=[AB]\b", h) and para_words(p) >= 40:
            out.append(p["name"])
    return out


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def main():
    os.makedirs(OUT, exist_ok=True)
    raw = {ed: read_lines(rel) for ed, rel in EDITIONS}
    cache = {ed: parse(raw[ed]) for ed, _ in EDITIONS}
    shas = {ed: hashlib.sha256("\n".join(raw[ed]).encode("latin-1")).hexdigest()[:16]
            for ed, _ in EDITIONS}

    checks = []

    def chk(cid, claim, stated, observed, ok, where=""):
        checks.append([cid, claim, stated, observed, "pass" if ok else "FAIL", where])

    plan_path = os.path.join(OUT, "plan.md")
    with open(plan_path, "rb") as f:
        chk("plan_sha", "plan.md present before scoring", "", hashlib.sha256(f.read()).hexdigest(),
            True)

    results = {n: run_variant(n, o, cache) for n, o in VARIANTS.items()}
    d = results["default"]
    ref_view = d["views"]["3b"][0]

    # controls ---------------------------------------------------------------
    controls = []

    def ctl(name, expected, observed):
        controls.append([name, expected, observed, "pass" if expected == observed else "FAIL"])

    selfp = d["results"]["3b"]
    ctl("self_match_points_lost_or_changed", 0,
        sum(1 for v in selfp["pts"].values() if v[0] != "match"))
    ctl("self_match_dot_lost_or_changed", 0,
        sum(1 for v in selfp["dot"].values() if v[0] != "match"))
    pct = {}
    for p in cache["3b"]:
        pct[p["name"]] = [l["n"] for l in p["lines"] if "<%>" in l["text"]]
    mism = 0
    mism_all = 0
    names18 = {p["name"] for p in d["use"]}
    for p in cache["3b"]:
        ends = [p["lines"][a]["n"] for a, b in paragraphs(p)]
        bad = 0 if ends == pct[p["name"]] else 1
        mism_all += bad
        if p["name"] in names18:
            mism += bad
    ctl("pct_starts_equal_endmark_starts_pages_differing_18_pages", 0, mism)

    rnd = random.Random(1580)
    keys = list(d["pts"])
    flip = rnd.sample(keys, 5)
    rest = [k for k in keys if k not in flip]
    dele = rnd.sample(rest, 5)
    mod = list(raw["3b"])
    for k in flip:
        ln = ref_view[k]["star"]["ln"]
        t = mod[ln - 1]
        mod[ln - 1] = t.replace("7 points", "@@").replace("8 points", "7 points").replace(
            "@@", "8 points")
    for k in dele:
        for ln in ref_view[k]["star"]["all_ln"]:
            mod[ln - 1] = "#"
    mpages = parse(mod)
    mview, _ = edition_view(mpages, d["opt"])
    cmp_ = compare(ref_view, mview, d["pts"], "pts")
    ctl("planted_class_flips_counted_changed", 5, sum(1 for v in cmp_.values() if v[0] == "changed"))
    ctl("planted_deletions_counted_lost", 5, sum(1 for v in cmp_.values() if v[0] == "lost"))
    with open(os.path.join(OUT, "controls.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["control", "expected", "observed", "status"])
        w.writerows(controls)
    if any(c[3] != "pass" for c in controls):
        chk("controls", "all controls pass", "pass", "FAIL", False)
        write_checks(checks)
        print("control failed; stopping before scoring")
        return

    chk("pct_all_pages", "end-mark starts equal <%> starts on all 3b pages (information)", 0,
        mism_all, True)
    # star totals ------------------------------------------------------------
    t_pages = [p for p in cache["3b"] if "Q=T" in p["hdr"]]
    stars_all = 0
    orph = 0
    for p in t_pages:
        s, o = paragraph_stars(p, d["opt"])
        stars_all += sum(1 for x in s if x)
        orph += o
    use18 = d["use"]
    stars18 = 0
    for p in use18:
        s, _ = paragraph_stars(p, d["opt"])
        stars18 += sum(1 for x in s if x)
    chk("star_starts", "233 star starts reconstructed in 3b", 233,
        "quire T all 24 pages: %d; analysis pages: %d (non-first %d); orphans: %d" % (
            stars_all, stars18, d["nstar"], orph),
        d["nstar"] == 233, "dl/ivtff/ZL3b-n.txt:6683")

    npts = len(d["pts"])
    n7 = sum(1 for k in d["pts"] if ref_view[k]["star"]["points"] == 7)
    n8 = npts - n7
    pages_both = sum(1 for p in use18 if len({ref_view[k]["star"]["points"]
                                              for k in d["pts"] if k[0] == p["name"]}) == 2)
    chk("points_units", "214 points units (128 seven, 86 eight)", "214 (128, 86)",
        "%d (%d, %d)" % (npts, n7, n8), (npts, n7, n8) == (214, 128, 86),
        "dl/ivtff/ZL3b-n.txt:6683; dl/ivtff/ZL3b-n.txt:6800")
    chk("points_pages", "18 pages with both classes", 18, pages_both, pages_both == 18)
    ndot = len(d["dots"])
    dpages = sum(1 for v in d["pageinfo"].values() if v["frac"] >= 0.4)
    chk("dot_units", "191 dot units", 191, ndot, ndot == 191, "not located")
    chk("dot_pages", "16 pages with 40% or more dotted", 16, dpages, dpages == 16)

    # per-edition counts -----------------------------------------------------
    stated = {"1b": 5, "1c": 4, "1r": 4, "2b": 0, "3a": 0, "3b": 0}
    crow = []
    for vname, v in results.items():
        for ed, _ in EDITIONS:
            for kind, label, tot in (("pts", "points", len(v["pts"])), ("dot", "dot", len(v["dots"]))):
                r = v["results"][ed][kind]
                lost = sum(1 for x in r.values() if x[0] == "lost")
                chg = sum(1 for x in r.values() if x[0] == "changed")
                crow.append([vname, ed, label, tot, lost, chg, lost + chg,
                             "%.4f" % ((lost + chg) / tot if tot else 0.0)])
    with open(os.path.join(OUT, "counts.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "edition", "comparison", "units", "lost", "changed",
                    "lost_or_changed", "share"])
        w.writerows(crow)

    for ed, _ in EDITIONS:
        for kind, label in (("pts", "points"), ("dot", "dot")):
            r = d["results"][ed][kind]
            lost = sum(1 for x in r.values() if x[0] == "lost")
            chg = sum(1 for x in r.values() if x[0] == "changed")
            chk("lost_%s_%s" % (label, ed), "%s units lost in %s" % (label, ed), stated[ed],
                lost, lost == stated[ed])
            chk("changed_%s_%s" % (label, ed), "%s units changing class in %s" % (label, ed), 0,
                chg, chg == 0)
    worst = max(sum(1 for x in d["results"][ed][k].values() if x[0] != "match")
                / len(d["pts"] if k == "pts" else d["dots"])
                for ed, _ in EDITIONS for k in ("pts", "dot"))
    chk("five_percent", "no edition changes more than 5% of units", "<= 0.05",
        "%.4f" % worst, worst <= 0.05)


    # the reviewed code's conventions --------------------------------------
    centries = {ed: conv_entries(cache[ed], ed != "1b") for ed, _ in EDITIONS}
    cdes = {ed: conv_design(centries[ed]) for ed, _ in EDITIONS}
    base = cdes["3b"]
    c7 = sum(1 for v in base["pts"].values() if v == "7")
    chk("conv_units", "reviewed reading: 214 points (128 seven, 86 eight), 191 dot units",
        "214 (128, 86); 191",
        "%d (%d, %d); %d" % (len(base["pts"]), c7, len(base["pts"]) - c7, len(base["dot"])),
        (len(base["pts"]), c7, len(base["dot"])) == (214, 128, 191))
    chk("conv_star_starts", "reviewed reading: 233 star starts", 233, len(centries["3b"]),
        len(centries["3b"]) == 233)
    cpages = len({k[0] for k in base["dot"]})
    chk("conv_dot_pages", "reviewed reading: 16 dot pages", 16, cpages, cpages == 16)
    for ed, _ in EDITIONS:
        for kind, label in (("pts", "points"), ("dot", "dot")):
            cur = cdes[ed][kind]
            drop = sum(1 for k in base[kind] if k not in cur)
            chg = sum(1 for k, v in base[kind].items() if k in cur and cur[k] != v)
            crow.append(["conv_t783", ed, label, len(base[kind]), drop, chg, drop + chg,
                         "%.4f" % ((drop + chg) / len(base[kind]))])
            chk("conv_lost_%s_%s" % (label, ed), "reviewed reading: %s units lost or changed in %s"
                % (label, ed), stated[ed], drop + chg, drop + chg == stated[ed])
            chk("conv_changed_%s_%s" % (label, ed), "reviewed reading: %s units changed class in %s"
                % (label, ed), 0, chg, chg == 0)
            if ed in ("1b", "1c", "1r"):
                for k in sorted(base[kind]):
                    if k not in cur or cur[k] != base[kind][k]:
                        chk("conv_unit_%s_%s_%s.%d" % (label, ed, k[0], k[1]),
                            "unit not matched in %s (reviewed reading)" % ed, "match",
                            "missing" if k not in cur else "changed", False,
                            "dl/%s:%d" % (REF, centries["3b"][k][1]))
    with open(os.path.join(OUT, "counts.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "edition", "comparison", "units", "lost", "changed",
                    "lost_or_changed", "share"])
        w.writerows(crow)

    # failing units as file:line ---------------------------------------------
    edfile = dict(EDITIONS)
    unitrows = []
    for kind, keys in (("pts", d["pts"]), ("dot", d["dots"])):
        for key in keys:
            row = [kind, key[0] + "." + str(key[1]), "dl/" + REF + ":%d" % ref_view[key]["ln"]]
            rs = ref_view[key]["star"]
            row.append(rs["points"] if kind == "pts" else ("dotted" if rs["dotted"] else "plain"))
            first = ""
            for ed, _ in EDITIONS:
                r = d["results"][ed][kind][key]
                row.append(r[0] + (":" + r[1] if r[1] else ""))
                if first == "" and r[0] == "match":
                    first = ed
                if r[0] != "match" and ed != "3b":
                    ev = d["views"][ed][0].get(key)
                    where = "dl/%s:%d" % (edfile[ed], ev["ln"]) if ev else \
                        "dl/%s:%d" % (REF, ref_view[key]["ln"])
                    chk("unit_%s_%s_%s" % (kind, ed, row[1]), "unit not matched in %s" % ed,
                        "match", r[0] + (":" + r[1] if r[1] else ""), False, where)
            row.append(first)
            unitrows.append(row)
    with open(os.path.join(OUT, "units.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["comparison", "key", "ref_location", "class"] + [e for e, _ in EDITIONS]
                   + ["first_match"])
        w.writerows(unitrows)

    pts_rows = [r for r in unitrows if r[0] == "pts"]
    first_of = {r[1]: r[-1] for r in pts_rows}
    chk("first_match_f107r.34", "f107r.34 first matches in 1c", "1c",
        first_of.get("f107r.34", "absent"), first_of.get("f107r.34") == "1c")
    for k in ("f105r.11", "f112r.42", "f112v.45", "f114v.8"):
        chk("first_match_" + k, "%s first matches in 2b" % k, "2b", first_of.get(k, "absent"),
            first_of.get(k) == "2b")
    lost1b = sorted(r[1] for r in pts_rows if r[4] != "match")
    chk("lost_set_1b", "1b lost points units (listing)", "5", " ".join(lost1b),
        len(lost1b) == 5)
    sames = sorted(r[1] for r in unitrows if r[0] == "dot" and r[4] != "match")
    same_pts = [k for k in lost1b if k in sames]
    chk("same_keys_both", "same missing keys affect both comparisons", "all",
        "%d of %d lost dot keys are lost points keys" % (len(same_pts), len(sames)),
        len(same_pts) == len(sames) and len(sames) > 0)

    # variants ---------------------------------------------------------------
    for vname, v in results.items():
        if vname == "default":
            continue
        obs = "units pts=%d dot=%d; lost pts %s; lost dot %s; non-first star paragraphs %d" % (
            len(v["pts"]), len(v["dots"]),
            "/".join(str(sum(1 for x in v["results"][e]["pts"].values() if x[0] != "match"))
                     for e, _ in EDITIONS),
            "/".join(str(sum(1 for x in v["results"][e]["dot"].values() if x[0] != "match"))
                     for e, _ in EDITIONS), v["nstar"])
        ok = (len(v["pts"]) == 214 and len(v["dots"]) == 191 and "5/4/4/0/0/0" in obs.split(";")[1]
              and "5/4/4/0/0/0" in obs.split(";")[2])
        chk("variant_" + vname, "variant reproduces stated counts (sensitivity, not the rule)",
            "214/191, 5/4/4/0/0/0 both", obs, ok)

    # other IVTFF files ------------------------------------------------------
    for name in sorted(os.listdir(os.path.join(DL, "ivtff"))):
        ls = read_lines("ivtff/" + name)
        ns = sum(1 for l in ls if re.match(r"^#\s*(Light|Dark|Darkish|Lightish) star", l, re.I))
        npl = sum(1 for l in ls if PLANT.match(l))
        if name == "ZL3b-n.txt":
            chk("ivtff_" + name, "ZL3b carries both record types", "yes",
                "stars %d, plant %d" % (ns, npl), ns > 0 and npl > 0)
        else:
            chk("ivtff_" + name, "no star or plant comment records", "0, 0",
                "stars %d, plant %d" % (ns, npl), ns == 0 and npl == 0,
                "" if ns == 0 and npl == 0 else "dl/ivtff/" + name)

    # plant ------------------------------------------------------------------
    prow = []
    pages3b = {p["name"]: p for p in cache["3b"]}
    herb = herbal_order(cache["3b"])
    hl = {"A": 0, "B": 0}
    for n in herb:
        m = re.search(r"L=([AB])", pages3b[n]["hdr"])
        hl[m.group(1)] += 1
    chk("herbal_pages", "127 herbal pages (95 A, 32 B)", "127 (95, 32)",
        "%d (%d, %d)" % (len(herb), hl["A"], hl["B"]),
        (len(herb), hl["A"], hl["B"]) == (127, 95, 32))
    idx = {n: i for i, n in enumerate(herb)}
    members = {}
    for g, rxg in GROUPS:
        members[g] = [n for n in herb if pages3b[n]["plant"]
                      and re.search(rxg, pages3b[n]["plant"][0], re.I)]
    cand = []
    for g, pg in members.items():
        for i in range(len(pg)):
            for j in range(i + 1, len(pg)):
                cand.append((g, pg[i], pg[j], abs(idx[pg[i]] - idx[pg[j]])))
    kept = [c for c in cand if c[3] >= 4]
    ngroups = len({c[0] for c in cand})
    kgroups = len({c[0] for c in kept})
    chk("plant_candidates", "18 candidates in ten groups", "18 in 10",
        "%d in %d" % (len(cand), ngroups), (len(cand), ngroups) == (18, 10))
    chk("plant_kept", "14 pairs in nine groups after the 4-page spacing rule", "14 in 9",
        "%d in %d" % (len(kept), kgroups), (len(kept), kgroups) == (14, 9))
    extra = sorted({p for c in cand for p in c[1:3]}
                   - {p for _, a, b, _ in T782_PAIRS for p in (a, b)}
                   - {p for _, a, b in T782_ADJ for p in (a, b)})
    chk("plant_membership_extra", "pages my keywords add to T782's groups (information)", "none",
        " ".join(extra), True)
    mine = sorted((c[0], c[1], c[2]) for c in kept)
    theirs = sorted((g, a, b) for g, a, b, _ in T782_PAIRS)
    chk("plant_same_pairs", "my kept pairs equal T782's table", "equal",
        "equal" if mine == theirs else "differ", mine == theirs)
    for g, a, b, ap in T782_PAIRS:
        mapart = abs(idx[a] - idx[b]) if a in idx and b in idx else None
        chk("plant_apart_%s_%s" % (a, b), "herbal pages apart (%s)" % g, ap, mapart, mapart == ap,
            "" if mapart == ap else "dl/%s:%d" % (REF, pages3b[a]["ln"]))
    rx = dict(GROUPS)
    for ed, _ in EDITIONS:
        ep = {p["name"]: p for p in cache[ed]}
        changed = strict = 0
        for g, a, b, ap in T782_PAIRS:
            ok = True
            same = True
            for pg in (a, b):
                pl = ep[pg]["plant"] if pg in ep else None
                rl = pages3b[pg]["plant"]
                if pl is None:
                    ok = same = False
                    chk("plant_%s_%s_%s" % (ed, g, pg), "note present", "present", "absent", False,
                        "dl/%s:%d" % (REF, rl[1]))
                    continue
                if bool(re.search(rx[g], pl[0], re.I)) != bool(re.search(rx[g], rl[0], re.I)):
                    ok = False
                if norm(pl[0]) != norm(rl[0]):
                    same = False
            prow.append([ed, g, a, b, "kept" if ok else "not kept",
                         "identical" if same else "differs"])
            if not ok:
                changed += 1
                chk("plant_pair_%s_%s_%s_%s" % (ed, g, a, b), "pair keeps its 3b keyword status",
                    "kept", "not kept", False,
                    "dl/%s:%d" % (edfile[ed], ep[a]["plant"][1] if a in ep and ep[a]["plant"] else 0))
            if not same:
                strict += 1
        chk("plant_%s" % ed,
            "scored pairs changed or lost in %s (note present, keyword status as in 3b)" % ed, 0,
            changed, changed == 0)
        chk("plant_text_%s" % ed, "scored pairs whose notes differ in text from 3b in %s" % ed,
            "0 (informational)", strict, True)
        for pg in sorted({p for _, a, b, _ in T782_PAIRS for p in (a, b)}):
            pl = ep[pg]["plant"] if pg in ep else None
            rl = pages3b[pg]["plant"]
            if pl and norm(pl[0]) != norm(rl[0]):
                chk("plant_text_diff_%s_%s" % (ed, pg), "note text equals 3b (informational)",
                    rl[0], pl[0], False, "dl/%s:%d" % (edfile[ed], pl[1]))
    for ed, _ in EDITIONS:
        ep = {p["name"]: p for p in cache[ed]}
        t27 = ep["f27r"]["plant"][0]
        t42 = ep["f42r"]["plant"][0]
        lit = bool(re.search(r"\barum\b", t27, re.I)) and bool(re.search(r"\barum\b", t42, re.I))
        sub = "arum" in t27.lower()
        chk("arum_literal_%s" % ed, "f27r-f42r lacks a literal Arum match (word)", "lacks",
            "has" if lit else "lacks", not lit)
        chk("arum_substring_%s" % ed, "f27r note contains 'arum' as substring (F878 spells Asarum)",
            "no", "yes" if sub else "no", not sub, "dl/%s:%d" % (edfile[ed], ep["f27r"]["plant"][1]))
    with open(os.path.join(OUT, "pairs.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["edition", "group", "page_a", "page_b", "group_keyword", "note_text"])
        w.writerows(prow)
    for ed, rel in EDITIONS:
        chk("source_" + ed, "sha256 prefix of dl/" + rel, "", shas[ed], True)

    write_checks(checks)
    print("checks:", len(checks), "FAIL:", sum(1 for c in checks if c[4] == "FAIL"))


def write_checks(checks):
    with open(os.path.join(OUT, "checks.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["check", "claim", "stated", "observed", "status", "file_line"])
        w.writerows(checks)


main()
