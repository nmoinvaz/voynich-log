"""T742. Do the opening pairs hold in the FSG and Currier transcriptions? Plan: results/t742/plan.md.

Usage: t742_pairs.py REPO BIBLES SCRIPTS DL OUTDIR fixture|pre|freeze|score|report
fixture: reader tests and controls on ZL3b, IT2a, GC2a (published values). pre: map check, part b gap share and gates; no FG2a or CD2a
seven-pair total is computed. freeze: sha256 of plan, script, table, map and gates. score: refuses to run if the freeze changed.
Rows are T343's margin rows (page, opener class above, opener class below) over continuing paragraph lines; statistic, null, plant and
bootstrap are T705's, T708's and T721's. Native alphabets are mapped by T442b's table, first unit of a line-initial token only.
"""
import hashlib
import json
import re
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t721_post as T  # noqa: E402
import t442_ivtff as V  # noqa: E402
import t442b_map as M  # noqa: E402
import vx  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t658_screen import NAME, classify  # noqa: E402
sys.argv = ARGS

B, G = T.B, T.G
SEED, TRIALS, HITS, LEVEL, RATIO = 742, 20, 16, .05, 1.37
SEVEN, SEVEN_NAMES = B.SEVEN, B.SEVEN_NAMES
STOP_SHARE, COPY_SHARE = .85, .90
KEEP8 = {"y", "o", "d", "s", "q", "ch", "sh"}
READINGS = {"ZL3b": ("ZL3b-n.txt", None), "IT2a": ("IT2a-n.txt", None), "GC2a": ("GC2a-n.txt", "GC"),
            "FG2a": ("FG2a-n.txt", "FG"), "CD2a": ("CD2a-n.txt", "CD")}
TESTED = ("FG2a", "CD2a")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
HEADL = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
PLAIN = re.compile("[a-z]+")
GAPCH = "\x01"
PUBLISHED = dict(ZL3b=647, IT2a=648, GC2a=629)
OUT = Path(ARGS[5]).resolve() if len(ARGS) > 5 else None
DL = Path(ARGS[4]).resolve() if len(ARGS) > 4 else None


def table_json(dl):
    return json.loads((HERE.parent / "results/t442/t442b_tables.json").read_text())


def read_records(path, key):
    """P-locus records. toks: unit tuples of every token. events: tokens and gap marks in line order. gapidx: tokens before each <->.
    Same cleaning order as T328's line reader. FG units merge DZ, HZ, PZ, FZ."""
    lang, out = {}, []
    eva = key is None
    for raw in open(path, encoding="utf-8"):
        h = HEADL.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOCUS.match(raw.rstrip("\n"))
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4])
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        t = t.replace("<->", GAPCH)
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        events, toks, gapidx = [], [], []
        for part in re.split(f"([.,{GAPCH}])", t):
            if part == GAPCH:
                events.append("G")
                gapidx.append(len(toks))
            elif part in (".", ",") or not part:
                continue
            else:
                s = part if eva else "".join(part.split())
                if not s:
                    continue
                units = (s,) if eva else tuple(V.UNIT.findall(s))
                if key == "FG":
                    units = M.units("FG", [units])[0]
                toks.append(units)
                events.append(units)
        out.append(dict(page=m[1], num=int(m[2]), lang=None, start=start, end=end, toks=toks, events=events, gapidx=gapidx,
                        ngap=t.count(GAPCH)))
    for r in out:
        r["lang"] = lang.get(r["page"])
    return out


def glyph_of(units, table):
    """First EVA glyph of a token, or None. EVA route: the token must be plain a-z. Native route: first unit through the table."""
    if table is None:
        s = units[0]
        return vx.glyphs(s)[0] if PLAIN.fullmatch(s) else None
    s = table.get(units[0])
    return vx.glyphs(s)[0] if s and s != "?" else None


def line_list(recs, table):
    """T328's line tuples (lang, page, words, gap flags, start, end); each word is its first glyph, enough for T343's rows."""
    L = []
    for r in recs:
        ws, gaps, g = [], [], False
        for ev in r["events"]:
            if ev == "G":
                g = True
                continue
            gl = glyph_of(ev, table)
            if gl is None:
                continue
            ws.append([gl])
            gaps.append(g and bool(ws[:-1]))
            g = False
        if ws and r["lang"]:
            L.append((r["lang"], r["page"], ws, gaps, r["start"], r["end"]))
    return L


def load_lines(dl, name):
    fname, key = READINGS[name]
    path = dl / "ivtff" / fname
    if key is None and name in ("ZL3b", "IT2a"):
        return lines(path)
    return line_list(read_records(path, key), table_json(dl)[key])


def rows_for(dl, name):
    post, _, margin = T.rows_of(load_lines(dl, name))
    return post, margin


def class8(g):
    n = NAME[classify(g)]
    return n if n in KEEP8 else "other"


def class12(g):
    return NAME[classify(g)]


def aligned(dl, name):
    """Native first-token class against ZL's on paragraph loci with the same token count; ZL's first token must be plain a-z."""
    fname, key = READINGS[name]
    ref = {(r["page"], r["num"]): r for r in read_records(dl / "ivtff/ZL3b-n.txt", None)}
    table = None if key is None else table_json(dl)[key]
    recs = read_records(dl / "ivtff" / fname, key)
    c8, c12, conf, n, un, same8, same12 = Counter(), Counter(), Counter(), 0, 0, 0, 0
    used = Counter()
    for r in recs:
        z = ref.get((r["page"], r["num"]))
        if not z or len(z["toks"]) != len(r["toks"]) or not r["toks"]:
            continue
        zg = glyph_of(z["toks"][0], None)
        if zg is None:
            continue
        n += 1
        ng = glyph_of(r["toks"][0], table)
        if key is not None:
            used[r["toks"][0][0]] += 1
        if ng is None:
            un += 1
            conf[class8(zg), "unmapped"] += 1
            continue
        same8 += class8(zg) == class8(ng)
        same12 += class12(zg) == class12(ng)
        conf[class8(zg), class8(ng)] += 1
    return dict(name=name, aligned=n, unmapped=un, agree8=same8, agree12=same12, share8=same8 / n if n else 0, share12=same12 / n if n else 0,
                share8_mapped=same8 / (n - un) if n > un else 0, confusion={f"{a}|{b}": v for (a, b), v in sorted(conf.items())},
                first_units=dict(used.most_common()))


def initial_summary(dl, name):
    """Line-initial opener unit of each paragraph line (the unit that decides a class) with its EVA string, class and count."""
    fname, key = READINGS[name]
    table = table_json(dl)[key]
    cnt, skipped, lines_n, nolines = Counter(), 0, 0, 0
    for r in read_records(dl / "ivtff" / fname, key):
        if not r["toks"] or not r["lang"]:
            continue
        lines_n += 1
        kept = [ev for ev in r["events"] if ev != "G" and glyph_of(ev, table) is not None]
        if not kept:
            nolines += 1
            continue
        skipped += kept[0] is not r["toks"][0]
        cnt[kept[0][0]] += 1
    return dict(lines=lines_n, no_opener=nolines, first_token_skipped=skipped,
                units=[dict(unit=u, eva=table.get(u, "?"), cls=class12(vx.glyphs(table[u])[0]) if table.get(u, "?") != "?" else "unmapped", count=c)
                       for u, c in cnt.most_common()])


def gap_share(dl):
    zl = {(r["page"], r["num"]): r for r in read_records(dl / "ivtff/ZL3b-n.txt", None)}
    cd = read_records(dl / "ivtff/CD2a-n.txt", "CD")
    tot = line_hit = idx_hit = eq_tot = eq_idx = 0
    lines_cd = lines_hit = 0
    for r in cd:
        if not r["ngap"]:
            continue
        z = zl.get((r["page"], r["num"]))
        lines_cd += 1
        lines_hit += bool(z and z["ngap"])
        for k in r["gapidx"]:
            tot += 1
            line_hit += bool(z and z["ngap"])
            idx_hit += bool(z and k in z["gapidx"])
            if z and len(z["toks"]) == len(r["toks"]):
                eq_tot += 1
                eq_idx += k in z["gapidx"]
    zl_gaps = sum(z["ngap"] for z in zl.values())
    return dict(cd_gaps=tot, cd_gap_lines=lines_cd, zl_gaps=zl_gaps, zl_gap_lines=sum(bool(z["ngap"]) for z in zl.values()),
                at_line=line_hit, share_line=line_hit / tot if tot else 0, lines_at_line=lines_hit,
                at_index=idx_hit, share_index=idx_hit / tot if tot else 0, equal_count=eq_tot, equal_count_at_index=eq_idx,
                share_equal_count=eq_idx / eq_tot if eq_tot else 0)


def binomial(n, p, rng):
    return sum(rng.random() < p for _ in range(n))


def run_gate(rows, name):
    by = B.strata(rows)
    rng = Random(SEED)
    null = B.null_of(by, rng)
    e = sum(B.expected(by))
    n = sum(len(a) for a, _ in by.values())
    mean = sum(null) / B.DRAWS
    sd = (sum((x - mean) ** 2 for x in null) / B.DRAWS) ** .5
    if abs(mean - e) > 4 * sd / B.DRAWS ** .5 + 1e-9:
        raise ValueError(f"{name}: null mean {mean} differs from exact {e}")
    cut = next((x for x in range(n + 2) if B.T.tail(null, x) < LEVEL), None)
    pb = min(1.0, RATIO * e / n)
    det = done = false = 0
    plants = []
    for _ in range(TRIALS):
        fresh = B.exchanged(by, rng)
        false += cut is not None and B.total(fresh) >= cut
        goal = binomial(n, pb, rng)
        text, ok = G.plant(fresh, goal, rng)
        B.check_plant(fresh, text)
        done += ok
        hit = bool(ok and cut is not None and B.total(text) >= cut)
        det += hit
        plants.append(dict(goal=goal, planted=B.total(text), completed=bool(ok), detected=hit))
    return dict(reading=name, rows=n, pages=len(by), expected=e, null_sd=sd, cut=cut, mean_goal=sum(p["goal"] for p in plants) / TRIALS,
                completed=done, detected=det, false=false, testable=det >= HITS, trials=plants)


def run_stat(rows):
    by = B.strata(rows)
    null = B.null_of(by, Random(SEED))
    o, e = B.total(by), sum(B.expected(by))
    lo, hi = T.bootstrap(by, SEED)
    tab = T.pair_tab(by, SEVEN)
    return dict(rows=sum(len(a) for a, _ in by.values()), pages=len(by), total=o, expected=e, oe=o / e if e else None, p=B.T.tail(null, o),
                lo=lo, hi=hi, counts=[t[0] for t in tab], exp_by_pair=[t[1] for t in tab])


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen_files():
    return [OUT / "plan.md", Path(__file__).resolve(), HERE.parent / "results/t442/t442b_tables.json", OUT / "pre.json"]


def fixture_checks():
    T.fixture()
    tab = {"2": "s", "4": "q", "8": "d", "9": "y", "S": "ch", "O": "o", "?": "?", "Q": "cth", "F": "k", "K": "x"}
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "x.txt"
        p.write_text("<f1r>      <! $L=A>\n"
                     "<f1r.1,@P0>      <%>4OD.SAR<->9O,8A<~>M.?O9\n"
                     "<f1r.2,+P0>      ?O.2A.8O<$>\n"
                     "<f1r.3,+P0>      <%>FOD<->QA.9<$>\n"
                     "<f1r.4,+P0>      ???.???\n"
                     "<f2r>      <! $L=B>\n"
                     "<f2r.1,@P0>      9O\n", encoding="utf-8")
        recs = read_records(p, "CD")
        if [len(r["toks"]) for r in recs] != [5, 3, 3, 2, 1] or recs[0]["gapidx"] != [2] or recs[2]["gapidx"] != [1] or recs[0]["ngap"] != 1:
            raise ValueError(f"reader fixture differs: {[(len(r['toks']), r['gapidx']) for r in recs]}")
        if not (recs[0]["start"] and recs[1]["end"] and recs[2]["start"] and not recs[1]["start"]):
            raise ValueError("paragraph flag fixture differs")
        L = line_list(recs, tab)
        got = [[w[0] for w in r[2]] for r in L]
        if got != [["q", "ch", "y", "d"], ["s", "d"], ["k", "cth", "y"], ["y"]]:
            raise ValueError(f"line fixture differs: {got}")
        if [r[3] for r in L] != [[False, False, True, False], [False, False], [False, True, False], [False]] or L[3][1] != "f2r" or not L[1][5]:
            raise ValueError(f"gap fixture differs: {[r[3] for r in L]}")
        rows = T.rows_of(L)[2]
        if rows != [("f1r", classify("q"), classify("s"))]:
            raise ValueError(f"margin fixture differs: {rows}")
    if class8("t") != "other" or class8("ch") != "ch" or class12("t") != "t":
        raise ValueError("class fixture differs")
    rng = Random(1)
    if abs(sum(binomial(100, .3, rng) for _ in range(2000)) / 2000 - 30) > .5:
        raise ValueError("binomial fixture differs")


def controls(dl, out):
    res = {}
    zl_rows = T.reading_rows(dl, "ZL3b")
    mine_post, mine_margin = split_rows(read_records(dl / "ivtff/ZL3b-n.txt", None), None)
    same = mine_margin == zl_rows[3] and mine_post == zl_rows[0]
    tot = B.total(B.strata(mine_margin))
    res["c1"] = dict(same_rows=same, rows=len(mine_margin), total=tot, published=PUBLISHED["ZL3b"], passed=same and tot == PUBLISHED["ZL3b"])
    it = B.total(B.strata(T.reading_rows(dl, "IT2a")[3]))
    res["c2"] = dict(total=it, published=PUBLISHED["IT2a"], passed=it == PUBLISHED["IT2a"])
    gc_post, gc_margin = rows_for(dl, "GC2a")
    gct = B.total(B.strata(gc_margin))
    res["c3"] = dict(total=gct, published=PUBLISHED["GC2a"], rows=len(gc_margin), low=PUBLISHED["GC2a"] * .95, high=PUBLISHED["GC2a"] * 1.05,
                     passed=PUBLISHED["GC2a"] * .95 <= gct <= PUBLISHED["GC2a"] * 1.05)
    by = B.strata(mine_post)
    e = sum(B.expected(by))
    res["c4"] = dict(total=B.total(by), expected=e, pairs=len(mine_post), passed=B.total(by) == 49 and abs(e - 31.36) < .05)
    res["passed"] = all(res[k]["passed"] for k in ("c1", "c2", "c3", "c4"))
    (out / "controls.json").write_text(json.dumps(res, indent=1))
    for k in ("c1", "c2", "c3", "c4"):
        print(k, res[k], flush=True)
    return res


def split_rows(recs, table):
    post, _, margin = T.rows_of(line_list(recs, table))
    return post, margin


def run_pre(dl, out):
    fixture_checks()
    ctl = json.loads((out / "controls.json").read_text())
    if not ctl["passed"]:
        raise SystemExit("controls failed; nothing further is run")
    res = dict(map_check={}, initial={}, gates={}, partb={})
    for name in ("FG2a", "CD2a", "GC2a"):
        res["map_check"][name] = aligned(dl, name)
        res["initial"][name] = initial_summary(dl, name)
        print(name, {k: v for k, v in res["map_check"][name].items() if k not in ("confusion", "first_units")}, flush=True)
    res["map_check"]["IT2a"] = aligned(dl, "IT2a")
    print("IT2a vs ZL", res["map_check"]["IT2a"]["share8"], flush=True)
    res["partb"] = gap_share(dl)
    print("partb", res["partb"], flush=True)
    for name in READINGS:
        if name in TESTED + ("GC2a",) and res["map_check"][name]["share8"] < STOP_SHARE:
            res["gates"][name] = dict(reading=name, skipped="map check under .85")
            continue
        post, margin = rows_for(dl, name)
        res["gates"][name] = run_gate(margin, name)
        print("gate", name, {k: v for k, v in res["gates"][name].items() if k != "trials"}, flush=True)
    if res["partb"]["share_line"] < COPY_SHARE and res["map_check"]["CD2a"]["share8"] >= STOP_SHARE:
        post = rows_for(dl, "CD2a")[0]
        g = run_gate(post, "CD2a post-gap")
        res["gates"]["CD2a post-gap"] = g
        print("gate CD2a post-gap", {k: v for k, v in g.items() if k != "trials"}, flush=True)
    (out / "pre.json").write_text(json.dumps(res, indent=1))


def run_freeze(out):
    lines_ = [f"frozen {time.strftime('%Y-%m-%d %H:%M:%S')} before any FG2a or CD2a seven-pair total"]
    for p in frozen_files():
        lines_.append(f"{sha(p)}  {p.name}")
    (out / "freeze.txt").write_text("\n".join(lines_) + "\n")
    print("\n".join(lines_))


def check_freeze(out):
    got = (out / "freeze.txt").read_text().splitlines()[1:]
    want = [f"{sha(p)}  {p.name}" for p in frozen_files()]
    if got != want:
        raise SystemExit("freeze.txt does not match the files; scoring refused")


def verdict_of(name, pre, st):
    if name in TESTED and pre["map_check"][name]["share8"] < STOP_SHARE:
        return "map-failed"
    if not pre["gates"][name]["testable"]:
        return "untestable"
    return "holds" if st["p"] < LEVEL and st["oe"] > 1 else "does not hold"


def run_score(dl, out):
    check_freeze(out)
    ctl = json.loads((out / "controls.json").read_text())
    if not ctl["passed"]:
        raise SystemExit("controls failed; scoring refused")
    pre = json.loads((out / "pre.json").read_text())
    res = dict(readings={}, partb=None)
    for name in READINGS:
        if "skipped" in pre["gates"].get(name, {}):
            res["readings"][name] = dict(verdict="map-failed")
            continue
        post, margin = rows_for(dl, name)
        st = run_stat(margin)
        st["verdict"] = verdict_of(name, pre, st) if name in pre["gates"] else "reference"
        st["gate"] = {k: v for k, v in pre["gates"].get(name, {}).items() if k != "trials"}
        res["readings"][name] = st
        print(name, st["verdict"], st["total"], round(st["expected"], 1), round(st["oe"], 3), st["p"], flush=True)
    pb = pre["partb"]
    if pb["share_line"] >= COPY_SHARE:
        res["partb"] = dict(status="copied", share=pb["share_line"])
    elif "CD2a post-gap" in pre["gates"]:
        post = rows_for(dl, "CD2a")[0]
        st = run_stat(post)
        g = pre["gates"]["CD2a post-gap"]
        st["verdict"] = "untestable" if not g["testable"] else ("holds" if st["p"] < LEVEL and st["oe"] > 1 else "does not hold")
        st["gate"] = {k: v for k, v in g.items() if k != "trials"}
        st["status"] = "scored"
        res["partb"] = st
        print("partb", st["verdict"], st["total"], round(st["expected"], 1), round(st["oe"], 3), st["p"], flush=True)
    else:
        res["partb"] = dict(status="map-failed")
    ok = {n: res["readings"][n]["verdict"] for n in TESTED}
    if all(v == "holds" for v in ok.values()):
        overall = "favored"
    elif any(v == "does not hold" for v in ok.values()):
        overall = "refuted as stated"
    elif all(v in ("untestable", "map-failed") for v in ok.values()):
        overall = "untestable"
    else:
        overall = "undecided"
    res["overall"] = overall
    print("overall", overall, ok)
    (out / "score.json").write_text(json.dumps(res, indent=1))


def md_table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def run_report(dl, out):
    pre = json.loads((out / "pre.json").read_text())
    ctl = json.loads((out / "controls.json").read_text())
    sc = json.loads((out / "score.json").read_text())
    tabs = table_json(dl)
    md = ["# T742: do the opening pairs hold in the FSG and Currier transcriptions?\n",
          f"Overall: **{sc['overall']}**. " + "; ".join(f"{n} {sc['readings'][n]['verdict']}" for n in TESTED) + ".\n",
          "Paragraph marks (`<%>`, `<$>`, `@`) in FG2a and CD2a were added by the editor of the IVTFF files (F520), so the continuing-line frame is the editor's.\n",
          "## Controls (run first)\n"]
    md += md_table(["Control", "Result", "Published", "Pass"],
                   [("1 ZL3b own reader, same rows as T343, total", f"{ctl['c1']['total']} ({ctl['c1']['rows']} rows, rows equal: {ctl['c1']['same_rows']})", ctl["c1"]["published"], ctl["c1"]["passed"]),
                    ("2 IT2a total", ctl["c2"]["total"], ctl["c2"]["published"], ctl["c2"]["passed"]),
                    ("3 GC2a native path total (within 5%)", f"{ctl['c3']['total']} ({ctl['c3']['rows']} rows)", ctl["c3"]["published"], ctl["c3"]["passed"]),
                    ("4 ZL3b post-stem total, E", f"{ctl['c4']['total']}, E {ctl['c4']['expected']:.2f} ({ctl['c4']['pairs']} pairs)", "49, E 31.36", ctl["c4"]["passed"])]) + [""]
    md.append("## Map check (native opener class against ZL3b on aligned lines)\n")
    mc = pre["map_check"]
    md += md_table(["Reading", "Aligned lines", "Unmapped first unit", "Agree, 8 classes", "Share (unmapped counted as miss)", "Share of mapped", "Share, 12 classes", "Gate .85"],
                   [(n, mc[n]["aligned"], mc[n]["unmapped"], mc[n]["agree8"], f"{mc[n]['share8']:.3f}", f"{mc[n]['share8_mapped']:.3f}", f"{mc[n]['share12']:.3f}",
                     "pass" if mc[n]["share8"] >= STOP_SHARE else "stop") for n in ("FG2a", "CD2a", "GC2a", "IT2a")]) + ["(IT2a is an EVA reading compared with ZL3b, shown for scale; GC2a is the native-path control.)\n"]
    for n in ("FG2a", "CD2a"):
        classes = ["y", "o", "d", "s", "q", "ch", "sh", "other"]
        cf = mc[n]["confusion"]
        md.append(f"### {n} confusion: rows ZL3b class, columns {n} class\n")
        md += md_table(["ZL \\ " + n, *classes, "unmapped"], [(z, *[cf.get(f"{z}|{c}", 0) for c in classes], cf.get(f"{z}|unmapped", 0)) for z in classes]) + [""]
    md.append("## Map used (line-initial units only; counts are paragraph lines whose opener token starts with that unit)\n")
    for n in ("FG2a", "CD2a"):
        ini = pre["initial"][n]
        md.append(f"### {n}: {ini['lines']} paragraph lines on A/B pages; {ini['first_token_skipped']} start on an unmapped first unit and use the next token; {ini['no_opener']} have no opener\n")
        md += md_table(["Unit", "EVA string (T442b pooled)", "Class", "Lines"], [(f"`{u['unit']}`", u["eva"], u["cls"], u["count"]) for u in ini["units"]]) + [""]
    md.append("## Gate (binomial plant at 1.37, 20 trials, exchanged data only; testable at 16 or more)\n")
    gt = pre["gates"]
    md += md_table(["Reading", "Rows", "Pages", "Exact E", "Null sd", "Cut (p < .05)", "Mean plant", "Completed", "Detected of 20", "False of 20", "Gate"],
                   [(n, g["rows"], g["pages"], f"{g['expected']:.1f}", f"{g['null_sd']:.2f}", g["cut"], f"{g['mean_goal']:.1f}", g["completed"], g["detected"], g["false"],
                     "testable" if g["testable"] else "untestable") for n, g in gt.items() if "skipped" not in g]) + [""]
    md.append("## Seven-pair total over continuing paragraph lines (exchange within page, 10,000 draws, Random(742); 2,000 page bootstraps)\n")
    rs = sc["readings"]
    md += md_table(["Reading", "Rows", "Pages", "Observed", "Expected", "O/E", "Interval", "p", "Verdict"],
                   [(n, rs[n]["rows"], rs[n]["pages"], rs[n]["total"], f"{rs[n]['expected']:.1f}", f"{rs[n]['oe']:.3f}", f"{rs[n]['lo']:.2f} to {rs[n]['hi']:.2f}",
                     f"{rs[n]['p']:.4f}", rs[n]["verdict"]) for n in READINGS if "total" in rs[n]]) + [""]
    names7 = [f"{a}>{b}" for a, b in SEVEN_NAMES]
    md.append("### O/E per pair (descriptive)\n")
    md += md_table(["Reading", *names7], [(n, *[f"{o}/{e:.1f} = {o / e:.2f}" for o, e in zip(rs[n]["counts"], rs[n]["exp_by_pair"])]) for n in READINGS if "total" in rs[n]]) + [""]
    md.append("ZL3b, IT2a and GC2a are references through the same page-exchange code; they are not tests of this hypothesis. T711's numbers are odds ratios for uncertain joins, not pair O/E.\n")
    pb = pre["partb"]
    md.append("## Part b: CD2a's own drawing gaps\n")
    md += md_table(["Measure", "Value"], [("CD2a `<->` gaps in paragraph lines", f"{pb['cd_gaps']} on {pb['cd_gap_lines']} lines"),
                                         ("ZL3b `<->` gaps", f"{pb['zl_gaps']} on {pb['zl_gap_lines']} lines"),
                                         ("CD2a gaps on a line that holds a ZL gap (primary)", f"{pb['at_line']} ({pb['share_line']:.3f})"),
                                         ("CD2a gaps at a ZL gap's token index", f"{pb['at_index']} ({pb['share_index']:.3f})"),
                                         ("... on lines with equal token counts", f"{pb['equal_count_at_index']} of {pb['equal_count']} ({pb['share_equal_count']:.3f})"),
                                         ("Copy threshold", ".90 of the primary share")]) + [""]
    p = sc["partb"]
    if p["status"] == "copied":
        md.append(f"CD2a's gaps are copies of ZL's by the rule ({p['share']:.3f} at ZL gap loci). Part b stops.\n")
    elif p["status"] == "scored":
        g = p["gate"]
        md += md_table(["Reading", "Pairs", "Pages", "Observed", "Expected", "O/E", "Interval", "p", "Gate (detected of 20, cut)", "Verdict"],
                       [("CD2a post-gap words", p["rows"], p["pages"], p["total"], f"{p['expected']:.1f}", f"{p['oe']:.3f}", f"{p['lo']:.2f} to {p['hi']:.2f}", f"{p['p']:.4f}",
                         f"{g['detected']} of 20, cut {g['cut']}, E {g['expected']:.1f}", p["verdict"])]) + [""]
        md.append(f"Reference: ZL3b post-stem words, 49 against {ctl['c4']['expected']:.1f} expected (T721, O/E 1.56).\n")
    (out / "t742.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    phase = ARGS[6]
    OUT.mkdir(parents=True, exist_ok=True)
    if phase == "fixture":
        fixture_checks()
        print("fixture ok", flush=True)
        controls(DL, OUT)
    elif phase == "pre":
        run_pre(DL, OUT)
    elif phase == "freeze":
        run_freeze(OUT)
    elif phase == "score":
        run_score(DL, OUT)
    else:
        run_report(DL, OUT)
