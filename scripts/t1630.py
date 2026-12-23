"""T1630: does the scribe squeeze text into a page's last lines?

usage: python3 -I -B scripts/t1630.py STAGE DL OUT
STAGE: eligible | control | score | calib | profile      (see results/t1630/plan.md)
DL is the data folder (holds ivtff/ and t641_CREMMA-Medieval-LAT/); OUT is results/t1630.
Python standard library only.
"""
import csv, hashlib, math, os, random, re, sys, unicodedata
import xml.etree.ElementTree as ET

NSHUF = 10000
SEED = 1630
MIN_FULL = 6
MIN_PARA_OTHER = 10
MIN_PAGES = 15
SRC = {"it2a": "ivtff/IT2a-n.txt", "zl3b": "ivtff/ZL3b-n.txt"}
LOCUS = re.compile(r"^<(f\w+)\.(\d+),([@+*=~&!])(P\w*)>\s*(.*)$")
HEAD = re.compile(r"^<(f\w+)>\s+<!(.*)>\s*$")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


# ---------------------------------------------------------------- loading
def load(path):
    """{page: {"L":..,"I":.., "lines":[{"locus","raw","last","gap"}]}} in file order."""
    pages = {}
    for raw in open(path, encoding="utf-8"):
        raw = raw.rstrip("\n")
        if raw.startswith("#"):
            continue
        m = HEAD.match(raw)
        if m:
            v = dict(re.findall(r"\$(\w)=(\S+)", m[2]))
            pages[m[1]] = {"L": v.get("L", "-"), "I": v.get("I", "-"), "lines": []}
            continue
        m = LOCUS.match(raw)
        if m and m[1] in pages:
            t = m[5]
            pages[m[1]]["lines"].append({
                "locus": "%s.%s" % (m[1], m[2]), "raw": t,
                "last": "<$>" in t, "gap": "<->" in t or "<~>" in t})
    return pages


def full_lines(page):
    return [ln for ln in page["lines"] if not ln["last"] and not ln["gap"]]


def classify(page):
    n_para, n_full = len(page["lines"]), len(full_lines(page))
    if page["L"] == "B" and page["I"] == "S" and n_full >= MIN_FULL:
        return "decision"
    if n_para >= MIN_PARA_OTHER and n_full >= MIN_FULL:
        return "other"
    return "-"


# ---------------------------------------------------------------- reading text
def words_of(raw, zl):
    t = re.sub(r"<[^>]*>", "", raw)
    if zl:
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        t = t.replace("{", "").replace("}", "")
    out = []
    for tok in re.split(r"[.,]", t):
        g = re.sub(r"[^a-z?]", "", tok)
        if g:
            out.append(g)
    return out


UNIT = re.compile(r"c(?:th|kh|ph|fh)|ch|sh|.")


def metrics(words):
    g = sum(len(w) for w in words)
    u = sum(len(UNIT.findall(w)) for w in words)
    return (g, u, len(words))


# ---------------------------------------------------------------- statistic and null
def page_d(vals, sel):
    n = len(vals)
    s = sum(vals[i] for i in sel)
    return s / 3 - (sum(vals) - s) / (n - 3)


def observed(pages, m, end):
    """pages: list of lists of metric tuples. end: 'last' or 'first'."""
    ds = []
    for p in pages:
        vals = [x[m] for x in p]
        n = len(vals)
        sel = range(n - 3, n) if end == "last" else range(3)
        ds.append(page_d(vals, sel))
    return sum(ds) / len(ds)


def perm_test(pages, seed, nshuf=NSHUF):
    """Same shuffles for all metrics and both ends. Returns {(m,end): (obs, null_mean, null_sd, p_hi, p_lo)}."""
    rng = random.Random(seed)
    np_ = len(pages)
    cols = [[[x[m] for x in p] for p in pages] for m in range(3)]
    tot = [[sum(v) for v in cols[m]] for m in range(3)]
    sizes = [len(p) for p in pages]
    keys = [(m, e) for m in range(3) for e in ("last", "first")]
    obs = {k: observed(pages, k[0], k[1]) for k in keys}
    nulls = {k: [] for k in keys}
    idx = [list(range(n)) for n in sizes]
    for _ in range(nshuf):
        acc = {k: 0.0 for k in keys}
        for pi in range(np_):
            ix = idx[pi]
            rng.shuffle(ix)
            n = sizes[pi]
            lastsel, firstsel = ix[n - 3:], ix[:3]
            for m in range(3):
                v = cols[m][pi]
                t = tot[m][pi]
                s = v[lastsel[0]] + v[lastsel[1]] + v[lastsel[2]]
                acc[(m, "last")] += s / 3 - (t - s) / (n - 3)
                s = v[firstsel[0]] + v[firstsel[1]] + v[firstsel[2]]
                acc[(m, "first")] += s / 3 - (t - s) / (n - 3)
        for k in keys:
            nulls[k].append(acc[k] / np_)
    res = {}
    for k in keys:
        nl = nulls[k]
        mean = sum(nl) / len(nl)
        sd = math.sqrt(sum((x - mean) ** 2 for x in nl) / (len(nl) - 1))
        hi = sum(1 for x in nl if x >= obs[k] - 1e-9)
        lo = sum(1 for x in nl if x <= obs[k] + 1e-9)
        res[k] = (obs[k], mean, sd, (1 + hi) / (nshuf + 1), (1 + lo) / (nshuf + 1))
    return res


def verdict(n_pages, d, p, control_ok=True):
    if n_pages < MIN_PAGES:
        return "undecided"
    if not control_ok:
        return "control-failed"
    if d > 0 and p < 0.01:
        return "supported"
    if p > 0.05 or d <= 0:
        return "refuted"
    return "mixed"


MNAME = ["glyphs", "glyph_units", "words"]


# ---------------------------------------------------------------- stage 1
def read_eligible(out, src):
    rows = list(csv.DictReader(open(os.path.join(out, "eligible_%s.csv" % src), encoding="utf-8")))
    return rows


def stage_eligible(dl, out):
    summ = ["# eligibility (line counts only; no glyph counts)", ""]
    for src, rel in SRC.items():
        pages = load(os.path.join(dl, rel))
        rows, cnt = [], {"decision": 0, "other": 0, "-": 0}
        for pid, pg in pages.items():
            c = classify(pg)
            cnt[c] += 1
            if len(pg["lines"]):
                rows.append((pid, pg["L"], pg["I"], len(pg["lines"]), len(full_lines(pg)), c))
        with open(os.path.join(out, "eligible_%s.csv" % src), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["page", "L", "I", "paragraph_lines", "full_lines", "set"])
            w.writerows(rows)
        summ.append("%s (DL/%s, sha256 %s)" % (src.upper(), rel, sha(os.path.join(dl, rel))))
        summ.append("  pages with paragraph lines: %d" % len(rows))
        summ.append("  decision set (B, S, >=%d full lines): %d pages, %d full lines" % (
            MIN_FULL, cnt["decision"], sum(r[4] for r in rows if r[5] == "decision")))
        summ.append("  other set (>=%d paragraph lines, >=%d full lines, not decision): %d pages, %d full lines" % (
            MIN_PARA_OTHER, MIN_FULL, cnt["other"], sum(r[4] for r in rows if r[5] == "other")))
        for L in ("A", "B", "-"):
            summ.append("    other set, $L=%s: %d pages" % (L, sum(1 for r in rows if r[5] == "other" and r[1] == L)))
        noend = sum(1 for pg in pages.values() if pg["lines"] and not any(l["last"] for l in pg["lines"]))
        summ.append("  pages with paragraph lines but no <$> line: %d" % noend)
        summ.append("")
    summ.append("plan.md sha256 %s" % sha(os.path.join(out, "plan.md")))
    open(os.path.join(out, "eligible_summary.txt"), "w", encoding="utf-8").write("\n".join(summ) + "\n")
    print("\n".join(summ))


# ---------------------------------------------------------------- page selection for later stages
def get_sets(dl, out, src):
    pages = load(os.path.join(dl, SRC[src]))
    rows = read_eligible(out, src)
    zl = src == "zl3b"
    sets = {"decision": [], "other": []}
    for r in rows:
        if r["set"] in sets:
            fl = full_lines(pages[r["page"]])
            assert len(fl) == int(r["full_lines"]), r["page"]
            sets[r["set"]].append((r["page"], [(ln["locus"], words_of(ln["raw"], zl)) for ln in fl]))
    return sets


# ---------------------------------------------------------------- stage 2
def plant(words, rng):
    """Add round(0.08 g) glyphs (at least 1), each a repeat of a random glyph inside a random word position."""
    g = sum(len(w) for w in words)
    k = max(1, round(0.08 * g))
    ws = [list(w) for w in words]
    for _ in range(k):
        tot = sum(len(w) for w in ws)
        r = rng.randrange(tot)
        for w in ws:
            if r < len(w):
                w.insert(r, w[r])
                break
            r -= len(w)
    return ["".join(w) for w in ws]


def stage_control(dl, out):
    sets = get_sets(dl, out, "it2a")["decision"]
    lines = ["# T1630 positive control (IT2a decision set, line order permuted per draw, manuscript order not scored)",
             "plan.md sha256 %s" % sha(os.path.join(out, "plan.md")),
             "eligible_it2a.csv sha256 %s" % sha(os.path.join(out, "eligible_it2a.csv")),
             "pages %d" % len(sets), "",
             "draw\tplanted_D\tplanted_p\tunplanted_D\tunplanted_p"]
    npl = nun = 0
    for d in range(20):
        orng = random.Random("t1630-order-%d" % d)
        prng = random.Random("t1630-plant-%d" % d)
        pl_pages, un_pages = [], []
        for _, ls in sets:
            order = list(range(len(ls)))
            orng.shuffle(order)
            words = [ls[i][1] for i in order]
            un_pages.append([metrics(w) for w in words])
            n = len(words)
            pw = [w if i < n - 3 else plant(w, prng) for i, w in enumerate(words)]
            pl_pages.append([metrics(w) for w in pw])
        seed = SEED + 1000 * (d + 1)
        ru = perm_test(un_pages, seed)[(0, "last")]
        rp = perm_test(pl_pages, seed)[(0, "last")]
        npl += rp[3] < 0.01
        nun += ru[3] < 0.01
        lines.append("%d\t%.4f\t%.4f\t%.4f\t%.4f" % (d, rp[0], rp[3], ru[0], ru[3]))
        print(lines[-1], flush=True)
    ok = npl >= 18 and nun <= 1
    lines += ["", "planted copy p<.01: %d of 20 (bar >=18)" % npl,
              "unplanted copy p<.01: %d of 20 (bar <=1)" % nun,
              "CONTROL %s" % ("PASS" if ok else "FAIL")]
    open(os.path.join(out, "control.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines[-3:]))


# ---------------------------------------------------------------- stage 3
def control_ok(out):
    p = os.path.join(out, "control.txt")
    return os.path.exists(p) and "CONTROL PASS" in open(p, encoding="utf-8").read()


def score_set(pages_lines):
    return [[metrics(w) for _, w in ls] for _, ls in pages_lines]


def stage_score(dl, out):
    if not control_ok(out):
        print("control missing or failed: the manuscript is not scored")
        sys.exit(3)
    ctl = sha(os.path.join(out, "control.txt"))
    rows = ["source\tset\tdeciding\tmetric\tend\tn_pages\tD_obs\tnull_mean\tnull_sd\tp_hi\tp_lo\tverdict_label"]
    pagerows = ["source\tset\tpage\tn_full\tglyph_mean_last3\tglyph_mean_rest\tD_glyphs\tword_mean_last3\tword_mean_rest\tD_words"]
    linerows = ["source\tset\tpage\tposition\tlocus\tglyphs\tglyph_units\twords"]
    main = None
    for src in ("it2a", "zl3b"):
        sets = get_sets(dl, out, src)
        for name in ("decision", "other"):
            pl = sets[name]
            pg = score_set(pl)
            for (pid, ls), p in zip(pl, pg):
                for i, ((loc, _), x) in enumerate(zip(ls, p)):
                    linerows.append("%s\t%s\t%s\t%d\t%s\t%d\t%d\t%d" % (src, name, pid, i + 1, loc, *x))
                n = len(p)
                g = [x[0] for x in p]
                w = [x[2] for x in p]
                pagerows.append("%s\t%s\t%s\t%d\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f" % (
                    src, name, pid, n, sum(g[-3:]) / 3, sum(g[:-3]) / (n - 3), page_d(g, range(n - 3, n)),
                    sum(w[-3:]) / 3, sum(w[:-3]) / (n - 3), page_d(w, range(n - 3, n))))
            if not pg:
                continue
            res = perm_test(pg, SEED)
            deciding = (src == "it2a" and name == "decision")
            for m in range(3):
                for e in ("last", "first"):
                    o, mu, sd, phi, plo = res[(m, e)]
                    label = ""
                    if e == "last" and m == 0:
                        label = verdict(len(pg), o, phi)
                        if not deciding:
                            label += " (exploratory)"
                    rows.append("%s\t%s\t%s\t%s\t%s\t%d\t%.4f\t%.4f\t%.4f\t%.5f\t%.5f\t%s" % (
                        src, name, "yes" if deciding and m == 0 and e == "last" else "no",
                        MNAME[m], e, len(pg), o, mu, sd, phi, plo, label))
                    if deciding and m == 0 and e == "last":
                        main = label
            print(src, name, len(pg), "pages done", flush=True)
    w = lambda n, r: open(os.path.join(out, n), "w", encoding="utf-8").write("\n".join(r) + "\n")
    w("scores.tsv", rows)
    w("pages.tsv", pagerows)
    w("lines.tsv", linerows)
    w("verdict.txt", ["T1630 verdict (IT2a recipe pages, glyphs, last 3 full lines): %s" % main,
                      "plan.md sha256 %s" % sha(os.path.join(out, "plan.md")),
                      "control.txt sha256 %s" % ctl])
    print("VERDICT", main)


# ---------------------------------------------------------------- stage 4
def alto_pages(dl):
    """Yield (relative path, MainZone DefaultLine count, full-line texts) per ALTO file."""
    base = os.path.join(dl, "t641_CREMMA-Medieval-LAT", "data")
    files = []
    for root, _, fs in os.walk(base):
        for f in fs:
            if f.endswith(".xml") and not f.endswith(".chocomufin.xml"):
                files.append(os.path.relpath(os.path.join(root, f), base))
    loc = lambda e: e.tag.rsplit("}", 1)[-1]
    for rel in sorted(files):
        r = ET.parse(os.path.join(base, rel)).getroot()
        tags = {e.get("ID"): e.get("LABEL") for e in r.iter() if loc(e) == "OtherTag"}
        total, full = 0, []
        for blk in r.iter():
            if loc(blk) != "TextBlock" or tags.get(blk.get("TAGREFS")) != "MainZone":
                continue
            bl = []
            for ln in blk:
                if loc(ln) == "TextLine" and tags.get(ln.get("TAGREFS")) == "DefaultLine":
                    txt = " ".join(s.get("CONTENT", "") for s in ln if loc(s) == "String")
                    bl.append(unicodedata.normalize("NFC", txt))
            total += len(bl)
            full.extend(bl[:-1])
        yield rel, total, full


def stage_calib(dl, out):
    allp, per = [], {}
    for rel, total, full in alto_pages(dl):
        if total >= MIN_PARA_OTHER and len(full) >= MIN_FULL:
            g = [sum(1 for c in t if not c.isspace()) for t in full]
            pg = [(x, x, len(t.split())) for x, t in zip(g, full)]
            allp.append(pg)
            per.setdefault(rel.split(os.sep)[0], []).append(pg)
    rows = ["scope\tn_pages\tmetric\tend\tD_obs\tnull_mean\tnull_sd\tp_hi\tp_lo\t(descriptive only, no verdict)"]
    for name, pg in [("all", allp)] + [(k, per[k]) for k in sorted(per)]:
        res = perm_test(pg, SEED)
        for m in (0, 2):
            for e in ("last", "first"):
                o, mu, sd, phi, plo = res[(m, e)]
                rows.append("%s\t%d\t%s\t%s\t%.4f\t%.4f\t%.4f\t%.5f\t%.5f" % (name, len(pg), MNAME[m], e, o, mu, sd, phi, plo))
        print(name, len(pg), flush=True)
    open(os.path.join(out, "calib_cremma.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")


def stage_profile(dl, out):
    """Exploratory, after the verdict: deviation of a full line's glyphs from its page mean, by position."""
    rows = ["source\tset\tkind\tk\tn_lines\tmean_dev_glyphs\t(exploratory)"]
    for src in ("it2a", "zl3b"):
        pages = load(os.path.join(dl, SRC[src]))
        sets = get_sets(dl, out, src)
        for name in ("decision", "other"):
            acc = {}
            for pid, ls in sets[name]:
                g = [sum(len(w) for w in ws) for _, ws in ls]
                mu = sum(g) / len(g)
                n = len(g)
                for i, x in enumerate(g):
                    acc.setdefault(("from_start", i + 1), []).append(x - mu)
                    acc.setdefault(("from_end", n - i), []).append(x - mu)
                loci = {l: x for (l, _), x in zip(ls, g)}
                para, cur = [], []
                for ln in pages[pid]["lines"]:
                    cur.append(ln)
                    if ln["last"]:
                        para.append(cur)
                        cur = []
                if cur:
                    para.append(cur)
                for pl in para:
                    for j, ln in enumerate(pl):
                        if ln["locus"] in loci:
                            acc.setdefault(("before_para_end", len(pl) - j - 1), []).append(loci[ln["locus"]] - mu)
                            acc.setdefault(("in_para_pos", j + 1), []).append(loci[ln["locus"]] - mu)
            for kind in ("from_start", "from_end", "in_para_pos", "before_para_end"):
                for k in range(1, 9):
                    v = acc.get((kind, k), [])
                    if v:
                        rows.append("%s\t%s\t%s\t%d\t%d\t%.3f" % (src, name, kind, k, len(v), sum(v) / len(v)))
    open(os.path.join(out, "profile_exploratory.tsv"), "w", encoding="utf-8").write("\n".join(rows) + "\n")


if __name__ == "__main__":
    stage, dl, out = sys.argv[1:4]
    {"eligible": stage_eligible, "control": stage_control, "score": stage_score, "calib": stage_calib, "profile": stage_profile}[stage](dl, out)
