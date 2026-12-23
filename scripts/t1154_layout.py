"""T1154 library and runner: quire, sheet and hand map from ZL3b page headers.
Standard library only. No import of reviewed code.
Usage: t1154_layout.py ZL3B_FILE T465_LAYOUT_JSON OUT_DIR
"""
import csv, json, math, re, sys
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

Q_SCOPE = set("DEFGHQ")
HDR = re.compile(r"^<(f\d+[rv]\d*)>\s+<!(.*)>\s*$")
LOC = re.compile(r"^<(f\d+[rv]\d*)\.([^,>]+),(.)(.)([^>]*)>")


def parse(lines):
    """{panel: {tags, line, n_p, loci:Counter(type letter)}} from header and locus lines."""
    out = {}
    for no, raw in enumerate(lines, 1):
        m = HDR.match(raw)
        if m:
            out[m[1]] = {"tags": dict(re.findall(r"\$(\w)=([^\s>]+)", m[2])), "line": no, "loci": Counter()}
    orphans = []
    for no, raw in enumerate(lines, 1):
        m = LOC.match(raw)
        if m:
            if m[1] in out:
                out[m[1]]["loci"][m[4]] += 1
            else:
                orphans.append((no, m[1]))
    return out, orphans


def leaf(panel):
    return int(re.match(r"f(\d+)", panel)[1])


def eligible_P(p):
    return p["loci"]["P"] > 0


def eligible_all(p):
    return True


def mirror_std(lo, hi, f):
    return lo + hi - f


def mirror_off_by_one(lo, hi, f):
    return lo + hi - f + 1


def build(panels, quires, eligible=eligible_P, mirror=mirror_std, bounds="all", fill_L=False):
    """Per quire: bounds, nominal sheets and per-sheet records."""
    res = {}
    for q in quires:
        mem = {k: v for k, v in panels.items() if v["tags"].get("Q") == q}
        if not mem:
            res[q] = None
            continue
        use = mem if bounds == "all" else {k: v for k, v in mem.items() if eligible(v)}
        lo, hi = min(leaf(k) for k in use), max(leaf(k) for k in use)
        nominal = []
        seen = set()
        for f in range(lo, hi + 1):
            g = mirror(lo, hi, f)
            key = tuple(sorted((f, g)))
            if key in seen:
                continue
            seen.add(key)
            nominal.append(key)
        nominal.sort()
        outside = sorted(k for k in mem if not lo <= leaf(k) <= hi)
        modal_L = {}
        if fill_L:
            tmp = defaultdict(Counter)
            for v in mem.values():
                if v["tags"].get("L"):
                    tmp[v["tags"].get("H")][v["tags"]["L"]] += 1
            modal_L = {h: c.most_common(1)[0][0] for h, c in tmp.items()}
        sheets = []
        for a, b in nominal:
            raw = sorted((k for k in mem if leaf(k) in (a, b)), key=panel_key)
            ret = [k for k in raw if eligible(mem[k])]
            hs = Counter(mem[k]["tags"].get("H") for k in ret if mem[k]["tags"].get("H"))
            top = hs.most_common()
            tie = len(top) > 1 and top[0][1] == top[1][1]
            langs = set()
            for k in ret:
                t = mem[k]["tags"]
                L = t.get("L") or (modal_L.get(t.get("H")) if fill_L else None)
                if L:
                    langs.add(L)
            sheets.append({
                "leaves": [a, b], "raw": raw, "pages": ret,
                "raw_hands": sorted({mem[k]["tags"].get("H") for k in raw if mem[k]["tags"].get("H")}),
                "hand": None if not top else top[0][0], "tie": tie,
                "hands_disagree": len(hs) > 1,
                "hands_all_raw_disagree": len({mem[k]["tags"].get("H") for k in raw if mem[k]["tags"].get("H")}) > 1,
                "lang": sorted(langs),
                "sec": sorted({mem[k]["tags"].get("I") for k in ret if mem[k]["tags"].get("I")}),
                "missing_L": [k for k in ret if not mem[k]["tags"].get("L")],
            })
        res[q] = {"lo": lo, "hi": hi, "sheets": sheets, "raw": sorted(mem, key=panel_key),
                  "retained": [k for k in sorted(mem, key=panel_key) if eligible(mem[k])], "outside": outside,
                  "odd_center": (hi - lo + 1) % 2 == 1}
    return res


def panel_key(p):
    m = re.match(r"f(\d+)([rv])(\d*)", p)
    return int(m[1]), m[2], m[3]


def hand_string(qrec):
    assert not any(s["tie"] for s in qrec["sheets"]), "modal hand tie"
    return "".join(s["hand"] for s in qrec["sheets"] if s["pages"] and s["hand"])


def multinomial(s):
    n = math.factorial(len(s))
    for c in Counter(s).values():
        n //= math.factorial(c)
    return n


def enumerate_distinct(s):
    return len(set(permutations(s)))


def partitions_agree(panels, pages):
    """Equal-H and equal-L partitions on retained panels carrying both tags. None if fewer than 2."""
    tagged = [k for k in pages if panels[k]["tags"].get("H") and panels[k]["tags"].get("L")]
    if len(tagged) < 2:
        return None, tagged
    def part(tag):
        d = defaultdict(set)
        for k in tagged:
            d[panels[k]["tags"][tag]].add(k)
        return {frozenset(v) for v in d.values()}
    return part("H") == part("L"), tagged


def hand_lang_map(panels, res):
    m = defaultdict(lambda: defaultdict(set))
    for q, r in res.items():
        if not r:
            continue
        for k in r["retained"]:
            t = panels[k]["tags"]
            if t.get("H") and t.get("L"):
                m[t["H"]][q].add(t["L"])
    return {h: {q: sorted(v) for q, v in sorted(d.items())} for h, d in sorted(m.items())}


def main(zl, layout, out):
    lines = open(zl, encoding="utf-8").read().split("\n")
    panels, orphans = parse(lines)
    res = build(panels, list("DEFGHQ"))
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    checks = []

    def chk(cid, case, target, obs, ok, where=""):
        checks.append({"id": cid, "case": case, "target": json.dumps(target), "observed": json.dumps(obs),
                       "status": "pass" if ok else "FAIL", "where": where})

    hdr_lines = [(n, l) for n, l in enumerate(lines, 1) if re.match(r"^<f[^>.]*>\s+<!", l)]
    unmatched = [(n, l.split(">")[0] + ">") for n, l in hdr_lines if not HDR.match(l)]
    scoped = [(n, h) for n, h in unmatched if (re.search(r"\$Q=(\w)", lines[n - 1]) or [0, ""])[1] in Q_SCOPE]
    # post-run amendment: first run expected every header to match; fRos (Q=N) does not
    chk("C00", "header regex misses no header tagged to D,E,F,G,H,Q (unmatched listed)", 0, len(scoped), not scoped,
        ";".join(f"{Path(zl).name}:{n}" for n, _ in unmatched))
    chk("C00b", "unmatched headers (report)", "report", [h for _, h in unmatched], True)
    chk("C01", "every locus belongs to a header", 0, len(orphans), not orphans,
        ";".join(f"{Path(zl).name}:{n}" for n, _ in orphans[:5]))
    Q = list("DEFGHQ")
    rawn = [len(res[q]["raw"]) for q in Q]
    retn = [len(res[q]["retained"]) for q in Q]
    chk("T01", "raw header panels in D,E,F,G,H,Q", 82, sum(rawn), sum(rawn) == 82)
    chk("T02", "retained (P-locus) panels", 80, sum(retn), sum(retn) == 80)
    chk("T03", "retained by quire D,E,F,G,H,Q", [16, 16, 16, 16, 6, 10], retn, retn == [16, 16, 16, 16, 6, 10])
    chk("T03b", "raw by quire (report)", "report", rawn, True)
    outs = {q: res[q]["outside"] for q in Q if res[q]["outside"]}
    chk("T04", "no panel tagged to a quire lies outside its mirror bounds", {}, outs, not outs)
    bounds = {q: [res[q]["lo"], res[q]["hi"]] for q in Q}
    chk("T05", "bounds from all headers (report)", "report", bounds, True)
    sheets_ret = {q: [s for s in res[q]["sheets"] if s["pages"]] for q in Q}
    ns = [len(sheets_ret[q]) for q in Q]
    chk("T06", "retained sheets by quire", [4, 4, 4, 4, 2, 2], ns, ns == [4, 4, 4, 4, 2, 2])
    nom = [len(res[q]["sheets"]) for q in Q]
    chk("T06b", "nominal sheets by quire (report)", "report", nom, True)
    hs = [hand_string(res[q]) for q in Q]
    exp = ["1211", "2211", "5121", "1211", "53", "13"]
    chk("T07", "hand strings by lower leaf", exp, hs, hs == exp,
        ";".join(f"{Path(zl).name}:{panels[res[q]['retained'][0]]['line']}" for q, h, e in zip(Q, hs, exp) if h != e))
    mult = [multinomial(h) for h in hs]
    enum = [enumerate_distinct(h) for h in hs]
    chk("T08", "distinct allocations (enumerated)", [4, 6, 12, 4, 2, 2], enum, enum == [4, 6, 12, 4, 2, 2])
    chk("T08b", "enumeration equals multinomial", mult, enum, mult == enum)
    pooled = math.prod(enum)
    chk("T09", "pooled allocations", 4608, pooled, pooled == 4608)
    allsingle = all(not s["hands_disagree"] for q in Q for s in sheets_ret[q])
    n_single = sum(1 for q in Q for s in sheets_ret[q] if not s["hands_disagree"])
    chk("T10", "retained sheets single-hand", 20, n_single, n_single == 20 and allsingle)
    mixed_raw = [(q, s["leaves"]) for q in Q for s in res[q]["sheets"] if s["hands_all_raw_disagree"]]
    chk("T11", "sheets mixed before filtering", [["H", [57, 66]]], mixed_raw, mixed_raw == [("H", [57, 66])])
    H = {k: panels[k]["tags"] for k in res["H"]["raw"]}
    f57 = {k: H[k].get("H") for k in ("f57r", "f57v", "f66r", "f66v")}
    chk("T12", "f57v H=1 excluded; f57r,f66r,f66v H=5 retained",
        {"f57r": "5", "f57v": "1", "f66r": "5", "f66v": "5", "retained": [True, False, True, True]},
        dict(f57, retained=[k in res["H"]["retained"] for k in ("f57r", "f57v", "f66r", "f66v")]),
        f57 == {"f57r": "5", "f57v": "1", "f66r": "5", "f66v": "5"} and "f57v" not in res["H"]["retained"]
        and all(k in res["H"]["retained"] for k in ("f57r", "f66r", "f66v")),
        f"{Path(zl).name}:{panels['f57v']['line']}")
    t58 = {k: (H[k].get("H"), H[k].get("L")) for k in ("f58r", "f58v")}
    chk("T13", "f58r and f58v H=3 L=A", {"f58r": ["3", "A"], "f58v": ["3", "A"]}, t58,
        all(v == ("3", "A") for v in t58.values()), f"{Path(zl).name}:{panels['f58r']['line']}")
    t65 = {k: H[k].get("L") for k in ("f65r", "f65v")}
    chk("T14", "f65r,f65v missing L; f65r excluded, f65v retained", {"L": [None, None], "ret": [False, True]},
        {"L": list(t65.values()), "ret": [k in res["H"]["retained"] for k in ("f65r", "f65v")]},
        all(v is None for v in t65.values()) and "f65r" not in res["H"]["retained"] and "f65v" in res["H"]["retained"],
        f"{Path(zl).name}:{panels['f65r']['line']}")
    Qs = {k: (panels[k]["tags"].get("H"), panels[k]["tags"].get("L")) for k in res["Q"]["retained"]}
    h3 = {k: v for k, v in Qs.items() if v[0] == "3"}
    chk("T15", "quire Q hand 3 is language B on every hand-3 panel", "all B",
        {k: v[1] for k, v in h3.items()}, bool(h3) and all(v[1] == "B" for v in h3.values()))
    f95 = {k: Qs.get(k) for k in res["Q"]["raw"] if leaf(k) == 95}
    s95 = [s["leaves"] for s in res["Q"]["sheets"] if any(leaf(k) == 95 for k in s["raw"])]
    chk("T16", "f95: four panels, one sheet (94,95), all H=3 L=B retained",
        {"n": 4, "sheet": [[94, 95]]}, {"n": len(f95), "sheet": s95, "panels": f95},
        len(f95) == 4 and s95 == [[94, 95]] and all(v == ("3", "B") for v in f95.values()))
    agree = {}
    for q in Q:
        a, tg = partitions_agree(panels, res[q]["retained"])
        agree[q] = {"agree": a, "tagged": len(tg), "retained": len(res[q]["retained"])}
    nagree = sum(1 for v in agree.values() if v["agree"])
    chk("T17", "H and L partitions agree in 5 of 6 quires, F the exception",
        {"agree": 5, "exception": ["F"]}, {"agree": nagree, "exception": [q for q in Q if agree[q]["agree"] is not True], "detail": agree},
        nagree == 5 and [q for q in Q if agree[q]["agree"] is not True] == ["F"])
    hl = hand_lang_map(panels, res)
    chk("T18", "hand 3 changes language across quires (no global map; report)", "report", hl, True)
    # F562 stays control-failed: read stored result only
    try:
        t465 = json.load(open(Path(layout).parent / "t465.json"))
        ctl = json.dumps(t465)
        passed = re.search(r'"controls?_pass(?:ed)?":\s*(true|false)', ctl)
        chk("T19", "F562 control-failed (stored result, not recomputed)", "false", passed[1] if passed else "key not found",
            bool(passed) and passed[1] == "false", f"{Path(layout).parent.name}/t465.json")
    except Exception as e:
        chk("T19", "F562 control-failed (stored result, not recomputed)", "false", f"unreadable: {e}", False)

    # comparison with stored layout
    stored = json.load(open(layout))
    ltext = open(layout).read().split("\n")
    where = {}
    cur = None
    for i, l in enumerate(ltext, 1):
        m = re.match(r'^ "(\w)": \{', l)
        if m:
            cur = m[1]
        if l.strip() == '"leaves": [' and cur:
            key = (cur, int(ltext[i].strip().rstrip(",")), int(ltext[i + 1].strip().rstrip(",")))
            where[key] = i
            for j in range(i, min(i + 40, len(ltext))):
                m2 = re.match(r'^\s*"(\w+)":', ltext[j])
                if m2 and m2[1] in ("lang", "sec", "hand", "hands_disagree", "pages"):
                    where.setdefault(key + (m2[1],), j + 1)
    cmpn = 0
    for q in Q:
        mine = {tuple(s["leaves"]): s for s in sheets_ret[q]}
        theirs = {tuple(b["leaves"]): b for b in stored[q]["bifolios"]}
        loc = lambda lv, fld=None: f"{Path(layout).parent.parent.name}/{Path(layout).parent.name}/{Path(layout).name}:{where.get((q,)+tuple(lv)+((fld,) if fld else ()), '?')}"
        chk(f"L{q}0", f"{q}: stored pair set equals rebuilt retained sheets", sorted(map(list, mine)), sorted(map(list, theirs)),
            set(mine) == set(theirs), loc(min(theirs)) if theirs else "")
        chk(f"L{q}1", f"{q}: stored relabelings", enum[Q.index(q)], stored[q].get("relabelings"),
            stored[q].get("relabelings") == enum[Q.index(q)])
        for lv in sorted(set(mine) & set(theirs)):
            s, b = mine[lv], theirs[lv]
            cmpn += 1
            for fld, mv, tv in (("pages", s["pages"], b["pages"]), ("hand", s["hand"], b["hand"]),
                                ("hands_disagree", s["hands_disagree"], b["hands_disagree"]),
                                ("lang", s["lang"], b["lang"]), ("sec", s["sec"], b["sec"])):
                ok = sorted(mv) == sorted(tv) if isinstance(mv, list) else mv == tv
                chk(f"P{q}{lv[0]}.{fld}", f"{q} sheet {lv[0]}/{lv[1]} {fld}", tv, mv, ok, loc(lv, fld))
    chk("L99", "stored pairs compared", 20, cmpn, cmpn == 20)

    rec = {"bounds": bounds, "quires": {q: {k: v for k, v in res[q].items() if k != "sheets"} for q in Q},
           "sheets": {q: res[q]["sheets"] for q in Q}, "agree": agree, "hand_language": hl,
           "hand_strings": dict(zip(Q, hs))}
    (out / "layout.json").write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["id", "case", "target", "observed", "status", "where"], lineterminator="\n")
        w.writeheader(); w.writerows(checks)
    fails = [c for c in checks if c["status"] == "FAIL"]
    log = [f"checks {len(checks)}  fail {len(fails)}"] + [f"{c['status']:4} {c['id']:10} {c['case']} | want {c['target']} got {c['observed']} {c['where']}" for c in checks]
    (out / "run.log").write_text("\n".join(log) + "\n")
    print("\n".join(log))


if __name__ == "__main__":
    main(*sys.argv[1:4])
