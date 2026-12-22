"""T915: independent recount of T902 (core link at the line break). Standard library only.

usage: t915_recount.py DATA_DIR OUT_DIR [--unstated=KEY=VAL]
Reads results/t902/{arms,conditions,verdict}.csv and README.md only to compare.
"""
import csv
import hashlib
import itertools
import math
import os
import re
import sys
from collections import Counter, defaultdict

HASHES = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
OPT = {"units": "bench", "apos": "unit", "first": "all", "it2a": "own", "suffix": "all", "near": "le1",
       "editon": "units", "ends": "two", "exch": "all", "epages": "ge2", "drawing": "all", "alt": "first"}
LOCUS = re.compile(r"^<(?P<page>[^.>,]+)\.(?P<num>[0-9]+)(?P<sfx>[^,>]*),(?P<mark>.)(?P<type>.)(?P<tr>.)>\s*(?P<text>.*)$")
PAGEH = re.compile(r"^<(?P<page>f[^>.,\s]+)>\s+<!(?P<meta>.*)>")
ALT = re.compile(r"\[([^\[\]:]*):([^\[\]]*)\]")
READINGS = (("ZL3b", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))


def read_lines(path):
    with open(path, "r", encoding="latin-1", newline="") as fh:
        data = fh.read()
    return data.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def load(path):
    pages, cur = {}, None
    for ln, line in enumerate(read_lines(path), 1):
        if not line or line.startswith("#"):
            continue
        m = PAGEH.match(line)
        if m:
            lm = re.search(r"\$L=(\S)", m.group("meta"))
            cur = m.group("page")
            pages[cur] = dict(L=lm.group(1) if lm else None, lines=[])
            continue
        m = LOCUS.match(line)
        if not m or cur is None or m.group("page") != cur or m.group("type") != "P":
            continue
        if m.group("sfx") and OPT["suffix"] == "drop":
            continue
        pages[cur]["lines"].append((ln, m.group("text")))
    return pages


def clean(text):
    t = re.sub(r"<![^>]*>", "", text)
    return re.sub(r"<@[^>]*>", "", t)


def words_gaps(text):
    """Words, and per boundary whether a drawing mark lies between the two words."""
    t = clean(text).replace("<%>", "").replace("<$>", "")
    k = 1 if OPT["alt"] == "first" else 2
    while True:
        new = ALT.sub(lambda m: m.group(k), t)
        if new == t:
            break
        t = new
    t = t.replace("{", "").replace("}", "")
    if OPT["apos"] == "drop":
        t = t.replace("'", "")
    parts = re.split(r"(<->|<~>|[.,])", t)
    words, gaps, pending = [], [], False
    for p in parts:
        if p in ("<->", "<~>"):
            pending = True
        elif p in (".", ","):
            continue
        else:
            p = re.sub(r"\s+", "", p)
            if not p:
                continue
            if words:
                gaps.append(pending)
            words.append(p)
            pending = False
    return words, gaps


UNIT_RE = {
    "bench": re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.", re.S),
    "nobench": re.compile(r"@\d+;|ch|sh|.", re.S),
    "chars": re.compile(r"@\d+;|.", re.S),
}


def units(word):
    return UNIT_RE[OPT["units"]].findall(word)


def core(word):
    u = units(word)
    return ".".join(u[1:-1]) if len(u) > 2 else ""


def edit_le1(a, b):
    """Edit distance of two sequences: 0, 1, or 2 (meaning more)."""
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return 2
    i = 0
    while i < la and i < lb and a[i] == b[i]:
        i += 1
    if la == lb:
        return 1 if a[i + 1:] == b[i + 1:] else 2
    if la < lb:
        a, b, la, lb = b, a, lb, la
    return 1 if a[:i] + a[i + 1:] == b else 2


def near(w1, w2):
    if OPT["editon"] == "units":
        d = edit_le1(units(w1), units(w2))
    else:
        d = edit_le1(w1, w2)
    return d == 1 if OPT["near"] == "eq1" else d <= 1


def structure(pages, lang_of):
    """pages -> {page: dict(lang, paras=[[line,...]])}, line = dict(ln, words, gaps, first)."""
    out = {}
    for pg in sorted(pages):
        lang = lang_of(pg)
        if lang not in ("A", "B"):
            continue
        paras, cur, is_open = [], None, False
        for ln, text in pages[pg]["lines"]:
            marked = clean(text).lstrip().startswith("<%>")
            if marked or not is_open:
                cur = []
                paras.append(cur)
                is_open = True
                first = marked or OPT["first"] == "all"
                if not marked and OPT["first"] == "marked":
                    first = False
            else:
                first = False
            words, gaps = words_gaps(text)
            cur.append(dict(ln=ln, words=words, gaps=gaps, first=first))
            if "<$>" in text:
                is_open = False
        out[pg] = dict(lang=lang, paras=paras)
    return out


def make_pairs(st, keep_near):
    """Per page: dict arm -> list of (a_core, b_core, file_line)."""
    res = {}
    need = 2 if OPT["ends"] == "two" else 1
    for pg, d in st.items():
        arms = defaultdict(list)

        def add(arm, w1, w2, ln):
            if keep_near or not near(w1, w2):
                arms[arm].append((core(w1), core(w2), ln))

        for para in d["paras"]:
            ok = [(not L["first"]) and len(L["words"]) >= need for L in para]
            for j, L in enumerate(para):
                if L["first"]:
                    continue
                w = L["words"]
                n = len(w)
                for i in range(1, n - 2):
                    add("mid", w[i], w[i + 1], L["ln"])
                if n >= 2:
                    for i in range(n - 1):
                        if L["gaps"][i]:
                            if OPT["drawing"] == "all" or 1 <= i <= n - 3:
                                add("drawing", w[i], w[i + 1], L["ln"])
                    add("first-second", w[0], w[1], L["ln"])
                    add("penultimate-last", w[-2], w[-1], L["ln"])
                if ok[j] and j + 1 < len(para) and ok[j + 1]:
                    add("cross", w[-1], para[j + 1]["words"][0], L["ln"])
                if ok[j] and j + 2 < len(para) and ok[j + 2]:
                    add("skip", w[-1], para[j + 2]["words"][0], L["ln"])
        res[pg] = arms
    return res


class Model:
    def __init__(self, pairs, st):
        self.tot = {}
        self.own = {}
        self.V = {}
        for lang in "AB":
            c_ab, c_a, c_b = Counter(), Counter(), Counter()
            for pg, d in st.items():
                if d["lang"] != lang:
                    continue
                for a, b, _ in pairs[pg]["mid"]:
                    c_ab[(a, b)] += 1
                    c_a[a] += 1
                    c_b[b] += 1
            self.tot[lang] = (c_ab, c_a, c_b, sum(c_a.values()))
            self.V[lang] = len(c_b)
        for pg, d in st.items():
            o_ab, o_a, o_b = Counter(), Counter(), Counter()
            for a, b, _ in pairs[pg]["mid"]:
                o_ab[(a, b)] += 1
                o_a[a] += 1
                o_b[b] += 1
            self.own[pg] = (o_ab, o_a, o_b, len(pairs[pg]["mid"]))

    def matrix_stats(self, pg, lang, plist):
        """Return (k, observed, mean, variance) for the page's arm pairs."""
        c_ab, c_a, c_b, N = self.tot[lang]
        o_ab, o_a, o_b, oN = self.own[pg]
        Np = N - oN
        V = self.V[lang]
        k = len(plist)
        src = [p[0] for p in plist]
        tgt = [p[1] for p in plist]
        ln30 = math.log(30.0)
        lna, lnpb, p30 = {}, {}, {}
        for a in set(src):
            lna[a] = math.log(c_a.get(a, 0) - o_a.get(a, 0) + 30)
        for b in set(tgt):
            pb = (c_b.get(b, 0) - o_b.get(b, 0) + .5) / (Np + .5 * V)
            lnpb[b] = math.log(pb)
            p30[b] = 30 * pb
        tot = tot2 = 0.0
        rows = [0.0] * k
        cols = [0.0] * k
        diag = 0.0
        for i in range(k):
            a = src[i]
            la = lna[a]
            row = 0.0
            for j in range(k):
                b = tgt[j]
                nab = c_ab.get((a, b), 0) - o_ab.get((a, b), 0)
                if nab:
                    s = math.log(nab + p30[b]) - la - lnpb[b]
                else:
                    s = ln30 - la
                row += s
                cols[j] += s
                tot2 += s * s
                if i == j:
                    diag += s
            rows[i] = row
            tot += row
        m = tot / (k * k)
        sc = tot2 - sum(r * r for r in rows) / k - sum(c * c for c in cols) / k + tot * tot / (k * k)
        var = sc / (k - 1)
        mean = tot / k if OPT["exch"] == "all" else (tot - diag) / (k - 1)
        return k, diag, mean, var


def score_reading(st, keep_near):
    pairs = make_pairs(st, keep_near)
    model = Model(pairs, st)
    arms = ("mid", "cross", "skip", "first-second", "penultimate-last", "drawing")
    per = {a: {} for a in arms}
    for a in arms:
        for pg, d in st.items():
            pl = pairs[pg][a]
            if len(pl) < 2:
                continue
            k, obs, mean, var = model.matrix_stats(pg, d["lang"], pl)
            per[a][pg] = (d["lang"], k, obs - mean, var)
    e = {}
    for lang in "AB":
        ps = [v for v in per["mid"].values() if v[0] == lang]
        n = sum(v[1] for v in ps)
        ex = sum(v[2] for v in ps)
        if OPT["epages"] == "all":
            n = sum(len(pairs[pg]["mid"]) for pg, d in st.items() if d["lang"] == lang)
        e[lang] = ex / n
    rows = []
    for lang in ("all", "A", "B"):
        for a in arms:
            ps = [v for v in per[a].values() if lang == "all" or v[0] == lang]
            npairs = sum(v[1] for v in ps)
            ex = sum(v[2] for v in ps)
            den = sum(v[1] * e[v[0]] for v in ps)
            var = sum(v[3] for v in ps)
            rows.append(dict(language=lang, arm=a, pairs=npairs, pages=len(ps), excess=ex, expected=den,
                             R=ex / den, se=math.sqrt(var) / den, z=ex / math.sqrt(var)))
    return rows, (pairs, model)


def fmt(x, d=4):
    return f"{x:.{d}f}"


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for a in sys.argv[1:]:
        if a.startswith("--unstated="):
            k, v = a[len("--unstated="):].split("=", 1)
            assert k in OPT, k
            OPT[k] = v
    data, out = args[0], args[1]
    os.makedirs(out, exist_ok=True)
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    ref = os.path.join(root, "results", "t902")
    checks = []

    def chk(name, ok, detail=""):
        checks.append((name, "pass" if ok else "FAIL", detail))

    raw = {}
    for name, fn in READINGS:
        p = os.path.join(data, "ivtff", fn)
        with open(p, "rb") as fh:
            h = hashlib.sha256(fh.read()).hexdigest()
        chk(f"sha256 {fn}", h == HASHES[fn], h)
        raw[name] = load(p)
    zl_l = {pg: v["L"] for pg, v in raw["ZL3b"].items()}

    allrows = []
    paras_of = {}
    toy = {}
    for rd, _ in READINGS:
        if rd == "IT2a" and OPT["it2a"] == "zl":
            lang_of = lambda pg: zl_l.get(pg)
        else:
            lang_of = lambda pg, r=rd: raw[r][pg]["L"]
        st = structure(raw[rd], lang_of)
        paras_of[rd] = st
        for variant, keep in (("main", False), ("near_kept", True)):
            rows, pm = score_reading(st, keep)
            if variant == "main":
                toy[rd] = (st, pm)
            for r in rows:
                r.update(reading=rd, variant=variant)
                allrows.append(r)
    allrows.sort(key=lambda r: (r["reading"] != "ZL3b", r["variant"] != "main", ("all", "A", "B").index(r["language"]),
                                ("mid", "cross", "skip", "first-second", "penultimate-last", "drawing").index(r["arm"])))
    with open(os.path.join(out, "score.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow("reading,variant,language,arm,pairs,pages,excess,expected,R,se,z".split(","))
        for r in allrows:
            w.writerow([r["reading"], r["variant"], r["language"], r["arm"], r["pairs"], r["pages"],
                        fmt(r["excess"]), fmt(r["expected"]), fmt(r["R"]), fmt(r["se"]), fmt(r["z"], 3)])

    mine = {(r["reading"], r["variant"], r["language"], r["arm"]): r for r in allrows}
    with open(os.path.join(ref, "arms.csv"), newline="") as fh:
        refrows = list(csv.DictReader(fh))

    # decisive: the eight README table rows
    readme = open(os.path.join(ref, "README.md"), encoding="utf-8").read()
    table = {}
    for line in readme.splitlines():
        if line.startswith("| cross") or line.startswith("| skip") or line.startswith("| first-second") \
                or line.startswith("| penultimate-last"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            arm = cells[0].split(" ")[0]
            nums = []
            for c in cells[1:]:
                nums += re.findall(r"-?\d*\.\d+|-?\d+", c)
            table[arm] = [float(x) for x in nums]
    for arm, v in table.items():
        zp, zr, zs, zz, ip, ir, is_, iz = v
        for rd, p, R, se, z in (("ZL3b", zp, zr, zs, zz), ("IT2a", ip, ir, is_, iz)):
            r = mine[(rd, "main", "all", arm)]
            chk(f"README {rd} {arm} pairs", r["pairs"] == int(p), f"here {r['pairs']} t902 {int(p)}")
            chk(f"README {rd} {arm} R", f"{r['R']:.2f}" == f"{R:.2f}", f"here {r['R']:.4f} t902 {R}")
            chk(f"README {rd} {arm} se", f"{r['se']:.2f}" == f"{se:.2f}", f"here {r['se']:.4f} t902 {se}")
            chk(f"README {rd} {arm} z", f"{r['z']:.1f}" == f"{z:.1f}", f"here {r['z']:.3f} t902 {z}")

    # full table
    for q in refrows:
        key = (q["reading"], q["variant"], q["language"], q["arm"])
        r = mine[key]
        bad = []
        for col, tol in (("pairs", 0), ("pages", 0), ("excess", 2e-3), ("expected", 2e-3), ("R", 1.5e-4),
                         ("se", 1.5e-4), ("z", 1.5e-3)):
            a, b = float(r[col]), float(q[col])
            if abs(a - b) > tol:
                bad.append(f"{col} here {a:.4f} t902 {b}")
        chk("arms " + " ".join(key), not bad, "; ".join(bad))

    # exchange moments against brute force over every permutation, and the score against the formula
    for rd, _ in READINGS:
        st, (pairs, model) = toy[rd]
        n_ok = n_all = 0
        worst = 0.0
        for pg in sorted(st):
            for arm in ("cross", "first-second"):
                pl = pairs[pg][arm]
                if not 3 <= len(pl) <= 6:
                    continue
                lang = st[pg]["lang"]
                c_ab, c_a, c_b, N = model.tot[lang]
                o_ab, o_a, o_b, oN = model.own[pg]
                V = model.V[lang]

                def sfun(a, b):
                    nb = c_b.get(b, 0) - o_b.get(b, 0)
                    na = c_a.get(a, 0) - o_a.get(a, 0)
                    nab = c_ab.get((a, b), 0) - o_ab.get((a, b), 0)
                    pb = (nb + .5) / (N - oN + .5 * V)
                    return math.log(((nab + 30 * pb) / (na + 30)) / pb)

                k = len(pl)
                S = [[sfun(pl[i][0], pl[j][1]) for j in range(k)] for i in range(k)]
                vals = [sum(S[i][pm_[i]] for i in range(k)) for pm_ in itertools.permutations(range(k))]
                mu = sum(vals) / len(vals)
                var = sum((v - mu) ** 2 for v in vals) / len(vals)
                kk, obs, mean, v2 = model.matrix_stats(pg, lang, pl)
                n_all += 1
                err = max(abs(mean - mu), abs(v2 - var), abs(obs - sum(S[i][i] for i in range(k))))
                worst = max(worst, err)
                n_ok += err < 1e-9
        chk(f"{rd} exchange moments vs all permutations", n_ok == n_all and n_all > 0,
            f"{n_ok} of {n_all} pages, worst {worst:.2e}")

    # conditions and verdict
    def cond(rd, variant, lang):
        c = mine[(rd, variant, lang, "cross")]
        s = mine[(rd, variant, lang, "skip")]
        D = c["R"] - s["R"]
        seD = math.hypot(c["se"], s["se"])
        carries = c["R"] >= .3 and c["z"] >= 2.576
        sup = carries and D >= 1.96 * seD
        bound = c["R"] + 1.96 * c["se"] < .3
        edges = all(mine[(rd, variant, lang, a)]["R"] >= .3 and mine[(rd, variant, lang, a)]["z"] >= 2.576
                    for a in ("first-second", "penultimate-last"))
        return dict(D=D, se_D=seD, carries=carries, supported=sup, bound=bound, edges=edges, refuted=bound and edges)

    with open(os.path.join(ref, "conditions.csv"), newline="") as fh:
        for q in csv.DictReader(fh):
            c = cond(q["reading"], q["variant"], q["language"])
            bad = []
            for col in ("D", "se_D"):
                if abs(c[col] - float(q[col])) > 1.5e-4:
                    bad.append(f"{col} here {c[col]:.4f} t902 {q[col]}")
            for col in ("carries", "supported", "bound", "edges", "refuted"):
                if str(c[col]) != q[col]:
                    bad.append(f"{col} here {c[col]} t902 {q[col]}")
            chk(f"conditions {q['reading']} {q['variant']} {q['language']}", not bad, "; ".join(bad))
    verdict = "refuted" if all(cond(rd, "main", "all")["refuted"] for rd, _ in READINGS) else "other"
    with open(os.path.join(ref, "verdict.csv"), newline="") as fh:
        want = list(csv.DictReader(fh))[0]["verdict"]
    chk("verdict", verdict == want, f"here {verdict} t902 {want}")

    with open(os.path.join(out, "checks.csv"), "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["check", "result", "detail"])
        w.writerows(checks)
    print(f"{len(checks)} checks, {sum(1 for c in checks if c[1] == 'FAIL')} fail;", OPT)


main()
