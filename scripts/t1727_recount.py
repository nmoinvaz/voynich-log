"""T1727: independent recount of T801's paragraph-mark readers on IT2a (and ZL3b as the control source).

usage: python3 -B -u scripts/t1727_recount.py IVTFF_DIR OUT_DIR [RESULTS_DIR]
Standard library only. Reads IVTFF_DIR/IT2a-n.txt and ZL3b-n.txt, and RESULTS_DIR/t794/lines.csv
(a report table) for the role comparison. No t794 or t801 script is read, imported or run.
"""
import csv
import random
import re
import sys
from pathlib import Path

LINE = re.compile(r"^<([^.>,]+)\.(\d+)(?:;\w)?,(.)(.)(\w*)>\s?(.*)$")
HEAD = re.compile(r"^<([^.>,]+)>\s+<!(.*)>\s*$")
WORD = re.compile(r"[a-z]+")


def parse_text(text):
    """pages: list of dict(page, L, I, lines=[dict(key, page, loc, ltype, start, end, at, text)])"""
    pages = []
    cur = None
    for raw in text.splitlines():
        if not raw or raw.startswith("#"):
            continue
        m = HEAD.match(raw)
        if m:
            attrs = dict(re.findall(r"\$(\w)=(\S+)", m.group(2)))
            cur = dict(page=m.group(1), L=attrs.get("L", ""), I=attrs.get("I", ""), lines=[])
            pages.append(cur)
            continue
        m = LINE.match(raw)
        if not m:
            continue
        page, num, loc, ltype, _rest, body = m.groups()
        if cur is None or cur["page"] != page:
            raise ValueError("line before its page header: " + raw[:60])
        cur["lines"].append(dict(
            key=f"{page}.{num}", page=page, loc=loc, ltype=ltype,
            start="<%>" in body, end="<$>" in body, at=(loc == "@"), text=body))
    return pages


def words_ok(body, variant):
    t = body.replace("<%>", "").replace("<$>", "")
    t = re.sub(r"<[^>]*>", "", t)
    if variant == "V1":
        pass
    elif variant == "V2":
        t = re.sub(r"\{[^}]*\}", "", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    elif variant == "V4":
        t = re.sub(r"\{([^}]*)\}", r"\1", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    elif variant == "V3":
        t = re.sub(r"\{([^}]*)\}", lambda m: m.group(1).replace("'", ""), t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    else:
        raise ValueError(variant)
    return any(WORD.fullmatch(tok) for tok in re.split(r"[.,\s]+", t) if tok)


def roles_of(n):
    if n == 1:
        return ["only"]
    out = ["first"]
    for i in range(1, n):
        if i == n - 1:
            out.append("last")
        elif i == 1:
            out.append("second")
        else:
            out.append("middle")
    return out


def read(pages, ab_only, wordvar, use_at, end_splits, sec_only=None):
    """-> (units, nread, skipped_keys). unit = list of line dicts (with 'page_info')."""
    units = []
    skipped = []
    prev = None
    nread = 0
    for pg in pages:
        if ab_only and pg["L"] not in ("A", "B"):
            continue
        for ln in pg["lines"]:
            if ln["ltype"] != "P":
                continue
            if wordvar and not words_ok(ln["text"], wordvar):
                skipped.append(ln["key"])
                continue
            nread += 1
            new = (prev is None or prev["page"] != ln["page"] or ln["start"]
                   or (use_at and ln["at"]) or (end_splits and prev["end"]))
            if new:
                units.append([])
            ln = dict(ln, I=pg["I"], L=pg["L"])
            units[-1].append(ln)
            prev = ln
    return units, nread, skipped


def role_map(units):
    out = {}
    for u in units:
        for ln, r in zip(u, roles_of(len(u))):
            out[ln["key"]] = r
    return out


READERS = {
    "S": dict(ab_only=True, use_at=True, end_splits=False),
    "T625": dict(ab_only=False, use_at=True, end_splits=False),
    "E": dict(ab_only=True, use_at=False, end_splits=True),
}


def run(pages, name, wordvar):
    spec = dict(READERS[name])
    if name == "E":
        wv = None
    elif name == "S":
        wv = wordvar
    else:
        wv = wordvar or "V2"
    return read(pages, wordvar=wv, **spec)


def breaks(units):
    pages = [u[0]["page"] for u in units]
    return len(units) - len(set(pages))


def twins(a_units, b_units):
    keyset = {tuple(l["key"] for l in u) for u in b_units}
    return sum(1 for u in a_units if tuple(l["key"] for l in u) in keyset)


# ---------------------------------------------------------------- controls
SYN = """\
<fA>  <! $L=A $I=T>
<fA.1,@P0> <%>aa
<fA.2,+P0> bb
<fA.3,+P0> cc
<fA.4,=Pt> dd<$>
<fA.5,+P0> ee
<fA.6,@P0> ff
<fA.7,+P0> gg<$>
<fA.8,+L0> label
<fB>  <! $L=C $I=S>
<fB.1,@P0> <%>xx
<fB.2,+P0> yy<$>
<fC>  <! $L=B $I=H>
<fC.1,*P0> <%>aa<$>
<fC.2,*P0> <%>bb
<fC.3,+P0> cc<$>
<fD>  <! $L=B $I=H>
<fD.1,+P0> pp
<fD.2,+P0> qq<->rr
<fD.3,+P0> q?q
<fE>  <! $L=A $I=H>
<fE.1,@P0> <%>zz
<fE.2,+P0> y{c'th}y
"""


def exp_roles(reader, wordvar):
    if reader == "E":
        return dict(zip(["fA.1", "fA.2", "fA.3", "fA.4", "fA.5", "fA.6", "fA.7"],
                        ["first", "second", "middle", "last", "first", "second", "last"]),
                    **dict(zip(["fC.1", "fC.2", "fC.3"], ["only", "first", "last"])),
                    **dict(zip(["fD.1", "fD.2", "fD.3"], ["first", "second", "last"])),
                    **dict(zip(["fE.1", "fE.2"], ["first", "last"])))
    base = dict(zip(["fA.1", "fA.2", "fA.3", "fA.4", "fA.5", "fA.6", "fA.7"],
                    ["first", "second", "middle", "middle", "last", "first", "last"]))
    base.update(zip(["fC.1", "fC.2", "fC.3"], ["only", "first", "last"]))
    skip_fD3 = reader == "T625" or wordvar
    base.update(zip(["fD.1", "fD.2"], ["first", "last" if skip_fD3 else "second"]))
    if not skip_fD3:
        base["fD.3"] = "last"
    if reader == "T625":
        base.update(zip(["fB.1", "fB.2"], ["first", "last"]))
    filtering = reader == "T625" or bool(wordvar)
    keep_fE2 = (not filtering) or wordvar != "V1"
    base.update({"fE.1": "first", "fE.2": "last"} if keep_fE2 else {"fE.1": "only"})
    return base


def controls(it2a_pages, rows):
    ok = True
    pages = parse_text(SYN)
    for reader, wv in (("E", None), ("S", None), ("S", "V1"), ("S", "V2"), ("S", "V3"),
                       ("T625", "V1"), ("T625", "V2"), ("T625", "V3")):
        spec = dict(READERS[reader])
        w = None if reader == "E" else wv
        units, _n, _sk = read(pages, wordvar=w, **spec)
        got = role_map(units)
        want = exp_roles(reader, w)
        good = got == want
        ok &= good
        rows.append(("C1 synthetic roles", f"{reader}/{wv}", int(good), "got=" + ";".join(f"{k}:{v}" for k, v in got.items()) if not good else "match"))
    sec = [u for u in read(pages, wordvar="V2", **READERS["T625"])[0] if u[0]["I"] == "S"]
    good = len(sec) == 1
    ok &= good
    rows.append(("C1 synthetic roles", "T625 section S units", int(good), str(len(sec))))

    rng = random.Random(1727)
    base = {r: len(run(it2a_pages, r, "V2")[0]) for r in READERS}
    eunits = run(it2a_pages, "E", None)[0]
    cand = [u for i, u in enumerate(eunits) if i and eunits[i - 1][0]["page"] == u[0]["page"] and u[0]["start"]]
    chosen = rng.sample(cand, 25)
    plant = {u[0]["key"]: eunits[eunits.index(u) - 1][-1]["key"] for u in chosen}
    pl_pages = []
    for pg in it2a_pages:
        lines = []
        for ln in pg["lines"]:
            ln = dict(ln)
            if ln["key"] in plant:
                ln["start"] = False
                ln["at"] = False
            if ln["key"] in plant.values():
                ln["end"] = False
            lines.append(ln)
        pl_pages.append(dict(pg, lines=lines))
    for r in READERS:
        n = len(run(pl_pages, r, "V2")[0])
        good = base[r] - n == 25
        ok &= good
        rows.append(("C2 planted merges", r, int(good), f"{base[r]} -> {n} (expect -25)"))
    for r in READERS:
        a = role_map(run(it2a_pages, r, "V2")[0])
        b = role_map(run(it2a_pages, r, "V2")[0])
        d = sum(1 for k in a if a[k] != b[k])
        good = d == 0
        ok &= good
        rows.append(("C3 self comparison", r, int(good), f"{d} differences"))
    return ok


def main():
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    resdir = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    out.mkdir(parents=True, exist_ok=True)
    it = parse_text((ivtff / "IT2a-n.txt").read_text(encoding="utf-8", errors="replace"))
    zl = parse_text((ivtff / "ZL3b-n.txt").read_text(encoding="utf-8", errors="replace"))

    crow = []
    ok = controls(it, crow)
    with open(out / "controls.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["control", "case", "pass", "detail"])
        w.writerows(crow)
    print("controls:", "PASS" if ok else "FAIL")
    if not ok:
        print("control failed; IT2a not scored")
        return 2

    counts = []

    def add(id_, reader, variant, value, tag=""):
        counts.append((id_, reader, variant, value, tag))

    nP = sum(1 for pg in it for ln in pg["lines"] if ln["ltype"] == "P")
    nAB = sum(1 for pg in it if pg["L"] in ("A", "B") for ln in pg["lines"] if ln["ltype"] == "P")
    add("D1", "all", "", f"P_lines={nP}")
    add("D1", "all", "", f"P_lines_AB={nAB}")
    add("D1", "all", "", f"P_lines_not_AB={nP - nAB}")
    markup_it = sum(1 for pg in it for ln in pg["lines"] if re.search(r"[{}\[\]]", ln["text"]))
    add("X1", "IT2a", "", f"lines_with_brace_or_bracket={markup_it}")

    res = {}
    zl_noros = [pg for pg in zl if pg["page"] != "fRos"]
    arms = (("ZLall", zl, ""), ("ZLnoRos", zl_noros, "posthoc"))
    for variant in ("V1", "V2", "V3", "V4"):
        tag = "posthoc" if variant == "V4" else ""
        for r in READERS:
            iu, inr, isk = run(it, r, variant)
            ir = role_map(iu)
            res[(r, variant)] = (iu, None, ir, None)
            add("D2", r, variant, f"it_read={inr};it_skipped={'|'.join(isk)}", tag)
            add("D3", r, variant, f"it_paragraphs={len(iu)}", tag)
            if r == "E":
                ca = sum(1 for u in iu if u[0]["L"] == "A")
                cb = sum(1 for u in iu if u[0]["L"] == "B")
                add("D3", r, variant, f"heads_A={ca};heads_B={cb}", tag)
            if r == "T625":
                add("D4", r, variant, f"section_S_paragraphs={sum(1 for u in iu if u[0]['I'] == 'S')}", tag)
            if r != "E":
                add("D9", r, variant, f"it_breaks={breaks(iu)};it_links={inr - len(iu)}", tag)
            for arm, zpages, atag in arms:
                zu, znr, zsk = run(zpages, r, variant)
                zr = role_map(zu)
                both = [k for k in ir if k in zr]
                diff = [k for k in both if ir[k] != zr[k]]
                t2 = "posthoc" if (tag or atag) else ""
                add("D6", r, f"{variant}/{arm}", f"zl_vs_it_compared={len(both)};differ={len(diff)}", t2)
                add("D7", r, f"{variant}/{arm}", f"zl_read={znr};zl_skipped={len(zsk)};zl_paragraphs={len(zu)}", t2)
                add("D8", r, f"{variant}/{arm}", f"it_with_zl_twin={twins(iu, zu)}", t2)
                if r != "E":
                    add("D9", r, f"{variant}/{arm}", f"zl_breaks={breaks(zu)}", t2)

    run_keys = {(r, v): set(res[(r, v)][2]) for (r, v) in res}
    # role differences against T794's IT2a roles (report table)
    t794 = {}
    if resdir:
        with open(resdir / "t794" / "lines.csv", newline="") as f:
            for row in csv.DictReader(f):
                if row["edition"] == "IT2a-n" and row["mode"] in ("start-only", "explicit"):
                    t794[(row["mode"], row["locus"])] = row["role"]
    for r, mode in (("S", "start-only"), ("T625", "start-only"), ("E", "explicit")):
        ir = res[(r, "V2")][2]
        diff = [(k, ir[k], t794.get((mode, k))) for k in ir if t794.get((mode, k)) != ir[k]]
        add("D5", r, "V2", f"vs_t794_roles_compared={len(ir)};differ={len(diff)};" +
            "|".join(f"{k}:{a}!={b}" for k, a, b in diff))
        t_only = [k for (m, k) in t794 if m == mode and k not in ir]
        add("D5", r, "V2", f"t794_lines_not_read_by_reader={len(t794) and len(t_only)}")

    for r, mode in (("S", "start-only"), ("T625", "start-only"), ("E", "explicit")):
        for variant in ("V2", "V4"):
            zu = run(zl_noros, r, variant)[0]
            zr = role_map(zu)
            both = [k for k in zr if (mode, k) in t794 and run_keys[(r, variant)].__contains__(k)]
            diff = [k for k in both if zr[k] != t794[(mode, k)]]
            add("D6b", r, f"{variant}/ZLnoRos", f"zl_vs_t794_it2a_compared={len(both)};differ={len(diff)}", "posthoc")

    with open(out / "counts.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "reader", "variant", "value", "tag"])
        w.writerows(counts)

    def get(id_, reader, variant, key):
        for c in counts:
            if c[0] == id_ and c[1] == reader and c[2] == variant and key + "=" in c[3]:
                return dict(kv.split("=", 1) for kv in c[3].split(";") if "=" in kv)[key]
        return None

    # blind rows: pre-registered conventions only (V1 to V3, ZL read with every page including fRos).
    # Each ZL row is judged under the variant that matches best; all variants stay in counts.csv.
    targets = [
        ("D1 P lines", "4118", lambda: get("D1", "all", "", "P_lines")),
        ("D1 P lines on A/B pages", "4023", lambda: get("D1", "all", "", "P_lines_AB")),
        ("D1 P lines off A/B pages", "95", lambda: get("D1", "all", "", "P_lines_not_AB")),
        ("D2 T625 lines read", "4117", lambda: get("D2", "T625", "V2", "it_read")),
        ("D2 T625 lines skipped", "f67r2.51", lambda: get("D2", "T625", "V2", "it_skipped")),
        ("D2 S lines read", "4023", lambda: get("D2", "S", "V2", "it_read")),
        ("D2 E lines read", "4023", lambda: get("D2", "E", "V2", "it_read")),
        ("D3 S paragraphs", "746", lambda: get("D3", "S", "V2", "it_paragraphs")),
        ("D3 T625 paragraphs", "774", lambda: get("D3", "T625", "V2", "it_paragraphs")),
        ("D3 E paragraphs", "744", lambda: get("D3", "E", "V2", "it_paragraphs")),
        ("D3 E heads A", "253", lambda: get("D3", "E", "V2", "heads_A")),
        ("D3 E heads B", "491", lambda: get("D3", "E", "V2", "heads_B")),
        ("D4 T625 section S paragraphs", "298", lambda: get("D4", "T625", "V2", "section_S_paragraphs")),
        ("D5 S role differences vs T794", "0", lambda: get("D5", "S", "V2", "differ")),
        ("D5 E role differences vs T794", "0", lambda: get("D5", "E", "V2", "differ")),
        ("D5 T625 role differences vs T794", "1", lambda: get("D5", "T625", "V2", "differ")),
    ]
    zl_targets = [
        ("D6 S ZL vs IT2a compared", "4022", "S", "D6", "zl_vs_it_compared"),
        ("D6 S ZL vs IT2a differ", "133", "S", "D6", "differ"),
        ("D6 T625 ZL vs IT2a compared", "4116", "T625", "D6", "zl_vs_it_compared"),
        ("D6 T625 ZL vs IT2a differ", "133", "T625", "D6", "differ"),
        ("D6 E ZL vs IT2a compared", "4023", "E", "D6", "zl_vs_it_compared"),
        ("D6 E ZL vs IT2a differ", "139", "E", "D6", "differ"),
        ("D7 S ZL paragraphs", "712", "S", "D7", "zl_paragraphs"),
        ("D7 T625 ZL paragraphs", "740", "T625", "D7", "zl_paragraphs"),
        ("D7 E ZL paragraphs", "710", "E", "D7", "zl_paragraphs"),
    ]
    blind = []
    for name, tgt, fn in targets:
        v = fn()
        blind.append((name, tgt, v, "exact", "pass" if v == tgt else "fail", "V2 (IT2a rows do not depend on the variant)"))
    for name, tgt, r, id_, key in zl_targets:
        vals = {v: get(id_, r, f"{v}/ZLall", key) for v in ("V1", "V2", "V3")}
        hit = [v for v, x in vals.items() if x == tgt]
        best = hit[0] if hit else "V2"
        blind.append((name, tgt, vals[best], "exact", "pass" if hit else "fail",
                      "variants " + ",".join(f"{v}={x}" for v, x in vals.items())))
    with open(out / "blind.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["row", "target", "mine", "tolerance", "result", "note"])
        w.writerows(blind)

    for c in counts:
        print(*c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
