"""T1579 checks: compare recount output with the reports' tables and rows.md. Writes checks.csv.
Usage: python3 -I -B scripts/t1579_check.py ROOT OUT      (ROOT = worktree root; OUT = results/t1579)
Standard library only."""
import csv
import math
import re
import sys

ROOT, OUT = sys.argv[1], sys.argv[2]
rows = []


def num(s):
    return [float(x) for x in re.findall(r"[+-]?\d+\.\d+", s)]


def table(path):
    out = []
    for i, ln in enumerate(open(path, encoding="utf-8"), 1):
        if ln.startswith("|") and not ln.startswith("|--") and not ln.startswith("|---"):
            out.append((i, [c.strip() for c in ln.strip().strip("|").split("|")]))
    return out


def norm(s):
    return re.sub(r" \((exploratory|descriptive|not tested)\)", "", s.replace("Voynich ", "")).strip()


from decimal import Decimal, ROUND_HALF_UP


def hu(x, d, sign=False):
    """x printed to 4 decimals, then rounded half up to d decimals, no leading zero"""
    q = Decimal(x).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    t = ("%+." + str(d) + "f" if sign else "%." + str(d) + "f") % q
    return t.replace("0.", ".", 1) if not sign else t.replace("0.", ".", 1)


def decs(s):
    m = re.search(r"\.(\d+)", s)
    return len(m.group(1)) if m else 0


def se_p(p, n):
    return math.sqrt(max(p * (1 - p), 0) / n)


def draw_match(tp, nt, op, no, d):
    """draw rule for a p: 4 SE of the difference plus half the last printed digit; pooled SE at 0, 1 or the floor"""
    ht, ho = tp * (nt + 1) - 1, op * (no + 1) - 1
    edge = tp <= 1 / (nt + 1) + 1e-9 or op <= 1 / (no + 1) + 1e-9 or tp >= 1 - 1e-9 or op >= 1 - 1e-9
    if edge:
        pb = (ht + ho + 1) / (nt + no + 2)
        pb = min(max(pb, 0.0), 1.0)
        s_t = s_o = math.sqrt(pb * (1 - pb) / 1) / 1
        s_t, s_o = math.sqrt(pb * (1 - pb) / nt), math.sqrt(pb * (1 - pb) / no)
    else:
        s_t, s_o = se_p(tp, nt), se_p(op, no)
    return abs(tp - op) <= 4 * math.sqrt(s_t ** 2 + s_o ** 2) + 0.5 * 10 ** -d


def ci_match(t, o, sd_boot, B):
    se = sd_boot * 2.673 / math.sqrt(B)
    return abs(t - o) <= 4 * math.sqrt(2) * se + 0.5e-4


def count_match(kt, nt, ko, no):
    """control count: 4 SE of the difference of the two rates plus half a count of the target's scale; pooled SE at 0 or all"""
    pt, po = kt / nt, ko / no
    if kt in (0, nt) or ko in (0, no):
        pb = (kt + ko + 1) / (nt + no + 2)
        s_t, s_o = math.sqrt(pb * (1 - pb) / nt), math.sqrt(pb * (1 - pb) / no)
    else:
        s_t, s_o = math.sqrt(pt * (1 - pt) / nt), math.sqrt(po * (1 - po) / no)
    return abs(pt - po) <= 4 * math.sqrt(s_t ** 2 + s_o ** 2) + 0.5 / nt


def add(idn, rep, reading, row, qty, target, own, rule, ok, case=""):
    rows.append(dict(id=idn, report=rep, reading=reading, row=row, quantity=qty, target=target, own=own, rule=rule,
                     result="match" if ok else "FAIL", case=case if not ok else ""))


def cell_check(rep, reading, key, qty, tcell, ocell, kind, ref, nt=None, no=None, B=None):
    tn, on = num(tcell), num(ocell)
    if kind == "exact":
        ok = tcell == ocell
        rule = "last printed digit"
    elif kind == "D_null":
        ok = tn and on and tcell.split("(")[0].strip() == ocell.split("(")[0].strip() and abs(tn[1] - on[1]) <= 0.0015
        rule = "D exact; null mean within .0015 (draw)"
    elif kind == "ppair":
        d = decs(tcell)
        ok = len(tn) == len(on) == 2 and all(draw_match(t, nt, o, no, d) for t, o in zip(tn, on))
        rule = "4 SE of difference + half digit, draws %d/%d" % (nt, no)
    elif kind == "ci":
        sd = (tn[1] - tn[0]) / 3.92 if len(tn) == 2 else 0
        ok = len(tn) == len(on) == 2 and all(ci_match(t, o, sd, B) for t, o in zip(tn, on))
        rule = "endpoint SE from the bootstrap sd, B=%d" % B
    elif kind == "p":
        ok = len(tn) == 1 and len(on) == 1 and draw_match(tn[0], nt, on[0], no, decs(tcell))
        rule = "4 SE of difference + half digit, draws %d/%d" % (nt, no)
    add("%s.%s.%s" % (rep, reading, qty), rep, reading, "/".join(key), qty, tcell, ocell, rule, ok, ref)
    return ok


def compare_report(rep, reading, tpath, opath, spec, relpath):
    T = {}
    for i, c in table(tpath):
        if len(c) >= 6 and (c[0].startswith("Voynich") or c[0].startswith("Latin")) and "half" not in c[2]:
            k = tuple(norm(x) for x in c[:spec["keylen"]])
            T.setdefault(k, (i, c))
    O = {}
    for i, c in table(opath):
        if len(c) >= 6 and c[0] != "half":
            k = tuple(norm(x) for x in c[:spec["keylen"]])
            O.setdefault(k, (i, c))
    n_missing = 0
    for k, (i, c) in T.items():
        if k not in O:
            n_missing += 1
            add("%s.%s.%s" % (rep, reading, "/".join(k)), rep, reading, "/".join(k), "row", "present", "absent", "row exists", False, "%s:%d" % (relpath, i))
            continue
        oc = O[k][1]
        for col, qty, kind, kw in spec["cols"]:
            if col < len(c) and col < len(oc):
                cell_check(rep, reading, k, qty, c[col], oc[col], kind, "%s:%d" % (relpath, i), **kw)


T413 = dict(keylen=2, cols=[(2, "pages", "exact", {}), (3, "m1 head/later/body", "exact", {}), (4, "D m1 (null)", "D_null", {}),
                            (5, "p m1 up/lo", "ppair", dict(nt=5000, no=5000)), (6, "m2 head/later/body", "exact", {}),
                            (7, "D m2 (null)", "D_null", {}), (8, "p m2 up/lo", "ppair", dict(nt=5000, no=5000))])
T418A = dict(keylen=2, cols=[(2, "leaves", "exact", {}), (3, "recto", "exact", {}), (4, "verso", "exact", {}), (5, "dbar", "exact", {}),
                             (6, "95% CI", "ci", dict(B=5000)), (7, "p", "p", dict(nt=10000, no=10000))])
T418B = dict(keylen=3, cols=[(3, "pages", "exact", {}), (4, "head/later", "exact", {}), (5, "D", "exact", {}),
                             (6, "95% CI", "ci", dict(B=2000)), (7, "p", "p", dict(nt=5000, no=5000))])


def run_c1(reading, d):
    pre = "results"
    compare_report("t413d", reading, "%s/results/t413d/t413d.md" % ROOT, "%s/cv_t413d_%s.md" % (d, reading), T413, "results/t413d/t413d.md")
    compare_report("t418a", reading, "%s/results/t418a/t418a.md" % ROOT, "%s/cv_t418a_%s.md" % (d, reading), T418A, "results/t418a/t418a.md")
    compare_report("t418f", reading, "%s/results/t418f/t418f.md" % ROOT, "%s/cv_t418f_%s.md" % (d, reading), T418A, "results/t418f/t418f.md")
    compare_report("t418b", reading, "%s/results/t418b/t418b.md" % ROOT, "%s/cv_t418b_%s.md" % (d, reading), T418B, "results/t418b/t418b.md")
    # Q rows
    tq = {}
    for i, c in table("%s/results/t418b/t418b.md" % ROOT):
        if len(c) == 4 and c[0].startswith("Voynich") and re.fullmatch(r"\d\.\d{5}", c[2]):
            tq[(norm(c[0]), c[1])] = (i, c)
    oq = {}
    for ln in open("%s/cv_t418b_%s.md" % (d, reading)):
        m = re.match(r"\| (\w+) \| ([AB]) \| Q ([\d.]+) \| p ([\d.]+) \|", ln)
        if m:
            oq[(m[1], m[2])] = (m[3], m[4])
    for k, (i, c) in tq.items():
        o = oq[k]
        ref = "results/t418b/t418b.md:%d" % i
        add("t418b.%s.Q.%s%s" % (reading, k[0], k[1]), "t418b", reading, "/".join(k), "Q", c[2], o[0], "last printed digit", c[2] == o[0], ref)
        cell_check("t418b", reading, k, "Q p", c[3], o[1], "p", ref, nt=10000, no=10000)
    # controls
    ctl(reading, d)


def ctl(reading, d):
    for rep, f in (("t418a", "a"), ("t418f", "f")):
        txt = open("%s/results/%s/%s.md" % (ROOT, rep, rep), encoding="utf-8").read().split("\n")
        li = next(i for i, x in enumerate(txt, 1) if x.startswith("| Negative"))
        tn = re.search(r"false alarms (\d+)/20.*dbar ([+-][\d.]+)", txt[li - 1])
        tp = re.search(r"q ([\d.]+), mean added ([+-][\d.]+)\).*detected (\d+)/20", txt[li])
        o = open("%s/cv_%s_%s.md" % (d, rep, reading)).read()
        on = re.search(r"false alarms (\d+)/20 mean dbar ([+-][\d.]+)", o)
        op = re.search(r"q ([\d.]+) mean added ([+-][\d.]+) detected (\d+)/20", o)
        for qty, t, w, dg in (("false alarms /20", tn[1], on[1], 1), ("detected /20", tp[3], op[3], 1)):
            kt, ko = int(t), int(w)
            pt, po = kt / 20, ko / 20
            ok = kt == ko or count_match(kt, 20, ko, 20)
            add("%s.%s.ctl.%s" % (rep, reading, qty), rep, reading, "control", qty, t, w, "equal, else 4 SE of the difference (20 pours)", ok, "results/%s/%s.md:%d" % (rep, rep, li))
        add("%s.%s.ctl.dbar" % (rep, reading), rep, reading, "control", "mean dbar neg", tn[2], on[2], "last printed digit", tn[2] == on[2], "results/%s/%s.md:%d" % (rep, rep, li))
        add("%s.%s.ctl.q" % (rep, reading), rep, reading, "control", "q and mean added", tp[1] + " " + tp[2], op[1] + " " + op[2], "last printed digit", tp[1] == op[1] and tp[2] == op[2], "results/%s/%s.md:%d" % (rep, rep, li + 1))
    # t418b controls
    txt = open("%s/results/t418b/t418b.md" % ROOT, encoding="utf-8").read().split("\n")
    T = {}
    for i, x in enumerate(txt, 1):
        for key, pat in (("neg_het", r"No plant: heterogeneity A / B \| (\d+) / (\d+)"), ("neg_rec", r"No plant: recipe excess \| (\d+)"),
                         ("uni_rec", r"Uniform plant: recipe excess found \| (\d+)"), ("uni_het", r"Uniform plant: heterogeneity A / B \| (\d+) / (\d+)"),
                         ("herb", r"Herbal-only plant: heterogeneity B \| (\d+)")):
            m = re.search(pat, x)
            if m:
                T[key] = (m.groups(), i)
    o = open("%s/cv_t418b_%s.md" % (d, reading)).read()
    c = eval(re.search(r"(\{.*\})", o)[1])
    O = dict(neg_het=(str(c["neg_qA"]), str(c["neg_qB"])), neg_rec=(str(c["neg_rec"]),), uni_rec=(str(c["uni_rec"]),),
             uni_het=(str(c["uni_qA"]), str(c["uni_qB"])), herb=(str(c["herb_qB"]),))
    for k, (g, i) in T.items():
        for a, b in zip(g, O[k]):
            kt, ko = int(a), int(b)
            ok = kt == ko or count_match(kt, 20, ko, 20)
            add("t418b.%s.ctl.%s" % (reading, k), "t418b", reading, "control", k, a, b, "equal, else 4 SE of the difference (20 pours)", ok, "results/t418b/t418b.md:%d" % i)


def written_vs_rows(d):
    """rows.md 'As written' cells against the written reader's outputs (own 4-decimal print, rounded half up to the cell's digits)"""
    R = "results/t762/rows.md"
    ln = {x: i for i, x in enumerate(open("%s/%s" % (ROOT, R), encoding="utf-8"), 1)}

    def L(sub):
        return next((i for x, i in ln.items() if sub in x), 0)

    def rd(t):
        return open("%s/cv_%s_written.md" % (d, t)).read().split("\n")

    def row(lines, *key):
        for x in lines:
            c = [y.strip() for y in x.strip().strip("|").split("|")]
            if tuple(norm(y) for y in c[:len(key)]) == key:
                return c
        raise KeyError(key)

    def f(c, i, k=0):
        return re.findall(r"[+-]?\d+\.\d+", c[i])[k]

    def chk(rid, desc, exp, got, sub):
        add("rows.md." + rid, "t762 rows", "written", desc, "as written", exp, got, "as printed (half-up from own 4-decimal print)", exp == got, "%s:%d" % (R, L(sub)))

    a13, a18a, a18b, a18f = rd("t413d"), rd("t418a"), rd("t418b"), rd("t418f")
    zl_a, zl_b = row(a13, "ZL", "A"), row(a13, "ZL", "B")
    it_a, it_b = row(a13, "IT2a", "A"), row(a13, "IT2a", "B")
    chk("F440.A", "F440 A page head vs later (ZL-IT2a)", ".063-.064 vs .043", "%s-%s vs %s" % (hu(f(zl_a, 3, 0), 3), hu(f(it_a, 3, 0), 3), hu(f(zl_a, 3, 1), 3)) if f(zl_a, 3, 1) == f(it_a, 3, 1) else "later differ", "| F440 | finding, key numbers | A .064 vs .044")
    chk("F440.B", "F440 B page head vs later (ZL-IT2a)", ".058-.060 vs .041", "%s-%s vs %s" % (hu(f(zl_b, 3, 0), 3), hu(f(it_b, 3, 0), 3), hu(f(zl_b, 3, 1), 3)) if f(zl_b, 3, 1) == f(it_b, 3, 1) else "later differ", "| F440 | finding, key numbers | B .058-.061")
    chk("F440.Bp", "F440 B p m1 (ZL, IT2a)", ".0042 / .0014", "%s / %s" % (hu(f(zl_b, 5), 4), hu(f(it_b, 5), 4)), "| F440 | finding, key numbers | B p .0036")
    got = sorted(float(f(x, 8)) for x in (zl_a, zl_b, it_a, it_b))
    chk("F440.m2p", "F440 word length p range", ".02-.41", "%s-%s" % (hu("%.4f" % got[0], 2), hu("%.4f" % got[-1], 2)), "| F440 | finding | word length p")
    za, zb, ia, ib = (row(a18a, "ZL", "A"), row(a18a, "ZL", "B"), row(a18a, "IT2a", "A"), row(a18a, "IT2a", "B"))
    chk("F448.A", "F448 A recto/verso (ZL, IT2a)", "recto .061/.063 verso .062/.063", "recto %s/%s verso %s/%s" % (hu(za[3], 3), hu(ia[3], 3), hu(za[4], 3), hu(ia[4], 3)), "| F448 | key numbers | A recto")
    chk("F448.diff", "F448 A difference", "-.0011 / -.0002", "%s / %s" % (za[5].replace("0.", "."), ia[5].replace("0.", ".")), "| F448 | finding | .062 vs .063")
    chk("F448.CI", "F448 A CI upper", ".0148 / .0151", "%s / %s" % (f(za, 6, 1).replace("+0.", "."), f(ia, 6, 1).replace("+0.", ".")), "| F448 | key numbers | CI upper")
    chk("F448.CIs", "F448 A CI printed (ZL)", "-.018 to +.015", "%s to %s" % (hu(f(za, 6, 0)[1:], 3).join(["-", ""]), "+" + hu(f(za, 6, 1)[1:], 3)), "| F448 | finding | CI -.018")
    chk("F448.p", "F448 A p", ".55 / .51", "%s / %s" % (hu(f(za, 7), 2), hu(f(ia, 7), 2)), "| F448 | finding | CI -.018")
    chk("F448.B", "F448 B dbar", "+.013 / +.014", "+%s / +%s" % (hu(f(zb, 5)[1:], 3), hu(f(ib, 5)[1:], 3)), "| F448 | finding | B +.012")
    chk("F448.Bp", "F448 B p", ".052 / .036", "%s / %s" % (hu(f(zb, 7), 3), hu(f(ib, 7), 3)), "| F448 | finding | B +.012")
    o = "\n".join(a18a)
    chk("F448.ctl", "F448 controls false alarms / plant", "0/20, 14/20", "%s/20, %s/20" % (re.search(r"false alarms (\d+)/20", o)[1], re.search(r"detected (\d+)/20", o)[1]), "| F448 | controls |")

    def sec(lg, s):
        return row(a18b, "ZL", lg, s), row(a18b, "IT2a", lg, s)

    zh, ih = sec("A", "H")
    chk("F449.Ah", "F449 A herbal D", "+.024 / +.025", "+%s / +%s" % (hu(f(zh, 5)[1:], 3), hu(f(ih, 5)[1:], 3)), "| F449 | finding | A herbal")
    chk("F449.Ahp", "F449 A herbal p", ".0004 / .0002", "%s / %s" % (hu(f(zh, 7), 4), hu(f(ih, 7), 4)), "| F449 | finding | A herbal")
    zp, ip = sec("A", "P")
    chk("F449.Ap", "F449 A pharma D", "+.005 / +.007", "+%s / +%s" % (hu(f(zp, 5)[1:], 3), hu(f(ip, 5)[1:], 3)), "| F449 | finding | A pharma")
    zh, ih = sec("B", "H")
    chk("F449.Bh", "F449 B herbal D", "+.014 / +.017", "+%s / +%s" % (hu(f(zh, 5)[1:], 3), hu(f(ih, 5)[1:], 3)), "| F449 | finding | B herbal")
    zs, is_ = sec("B", "S")
    chk("F449.Bs", "F449 B recipes D", "+.002 / +.005", "+%s / +%s" % (hu(f(zs, 5)[1:], 3), hu(f(is_, 5)[1:], 3)), "| F449 | finding, key numbers | B recipes")
    chk("F449.Bsp", "F449 B recipes p", ".38 / .22", "%s / %s" % (hu(f(zs, 7), 2), hu(f(is_, 7), 2)), "| F449 | finding, key numbers | B recipes")
    q = {}
    for x in a18b:
        m = re.match(r"\| (\w+) \| ([AB]) \| Q ([\d.]+) \| p ([\d.]+) \|", x)
        if m:
            q[(m[1], m[2])] = m[4]
    chk("F449.hetA", "F449 heterogeneity p A", ".16 / .18", "%s / %s" % (hu(q[("ZL", "A")], 2), hu(q[("IT2a", "A")], 2)), "| F449 | finding, key numbers | heterogeneity")
    chk("F449.hetB", "F449 heterogeneity p B", ".40 / .50", "%s / %s" % (hu(q[("ZL", "B")], 2), hu(q[("IT2a", "B")], 2)), "| F449 | finding, key numbers | heterogeneity")
    za, zb = row(a18f, "ZL", "B"), row(a18f, "IT2a", "B")
    chk("F450.d", "F450 B later-head difference", "-.0023 / -.0010", "%s / %s" % (za[5].replace("0.", "."), zb[5].replace("0.", ".")), "| F450 | finding | difference")
    chk("F450.p", "F450 p", ".64 / .57", "%s / %s" % (hu(f(za, 7), 2), hu(f(zb, 7), 2)), "| F450 | finding | difference")
    chk("F450.ctl", "F450 plant detected", "20/20", "%s/20" % re.search(r"detected (\d+)/20", "\n".join(a18f))[1], "| F450 | controls | plant 19/20")
    V = c0vals()
    chk("F852.heads", "F852 heads dropped (C0 count of first words with code, ? or apostrophe)", "28 of 709", "%d of %d" % (V["heads.ZL.AB.any3"], V["heads.ZL.AB.heads"]), "| F852 | caveats")
    chk("F852.AB", "F852 rare-glyph heads A and B", "16 A and 7 B", "%d A and %d B" % (V["heads.ZL.A.code"], V["heads.ZL.B.code"]), "| F852 | caveats")


def c0vals():
    V = {}
    for ln in open("%s/results/t1579/values_c0.csv" % ROOT).read().split("\n")[1:]:
        if ln:
            k, v = ln.split(",", 1)
            try:
                V[k] = float(v)
            except ValueError:
                V[k] = v
    return V


def c0():
    """first-pass counts (C0, own conventions) against the logged tables; every miss is an unstated step"""
    V = c0vals()
    rd = "C0-logged"

    def f3(x):
        return "%.3f" % x

    def sg(x, d):
        return ("%+." + str(d) + "f") % x

    ref = "results/t413d/t413d.md"
    for i, c in table("%s/%s.md" % (ROOT, ref.replace(".md", "").replace("results/t413d/t413d", "results/t413d/t413d"))):
        if len(c) == 9 and c[0].startswith("Voynich"):
            tag, lg = c[0][8:], c[1]
            pre = "t413d.logged.%s.%s" % (tag, lg)
            key = (tag, lg)
            at = "%s:%d" % (ref, i)
            g = lambda m, k: V["%s.%s.%s" % (pre, m, k)]
            cell_check("t413d", rd, key, "pages", c[2], "%d" % g("m1", "n"), "exact", at)
            cell_check("t413d", rd, key, "m1 head/later/body", c[3], " / ".join(f3(g("m1", k)) for k in ("head", "later", "body")), "exact", at)
            cell_check("t413d", rd, key, "D m1", c[4], "%s (%s)" % (sg(g("m1", "D"), 3), sg(g("m1", "nm"), 3)), "D_null", at)
            cell_check("t413d", rd, key, "p m1", c[5], "%.7f / %.7f" % (g("m1", "pup"), g("m1", "plo")), "ppair", at, nt=5000, no=40000)
            cell_check("t413d", rd, key, "m2 head/later/body", c[6], " / ".join(f3(g("m2", k)) for k in ("head", "later", "body")), "exact", at)
            cell_check("t413d", rd, key, "D m2", c[7], "%s (%s)" % (sg(g("m2", "D"), 3), sg(g("m2", "nm"), 3)), "D_null", at)
            cell_check("t413d", rd, key, "p m2", c[8], "%.7f / %.7f" % (g("m2", "pup"), g("m2", "plo")), "ppair", at, nt=5000, no=40000)
    for rep, name, ns in (("t418a", "t418a", 200000), ("t418f", "t418f", 200000)):
        ref = "results/%s/%s.md" % (rep, rep)
        seen = set()
        for i, c in table("%s/%s" % (ROOT, ref)):
            if len(c) == 8 and c[0].startswith("Voynich") and "half" not in c[2]:
                tag, lg = c[0][8:], norm(c[1])
                if (tag, lg) in seen:
                    continue
                seen.add((tag, lg))
                pre = "%s.logged.%s.%s" % (name, tag, lg)
                at = "%s:%d" % (ref, i)
                key = (tag, lg)
                cell_check(rep, rd, key, "leaves", c[2], "%d" % V[pre + ".n"], "exact", at)
                cell_check(rep, rd, key, "recto", c[3], f3(V[pre + ".rec"]), "exact", at)
                cell_check(rep, rd, key, "verso", c[4], f3(V[pre + ".ver"]), "exact", at)
                cell_check(rep, rd, key, "dbar", c[5], sg(V[pre + ".dbar"], 4), "exact", at)
                cell_check(rep, rd, key, "95% CI", c[6], "%s to %s" % (sg(V[pre + ".cilo"], 4), sg(V[pre + ".cihi"], 4)), "ci", at, B=5000)
                cell_check(rep, rd, key, "p", c[7], "%.7f" % V[pre + ".p"], "p", at, nt=10000, no=ns)
    ref = "results/t418b/t418b.md"
    for i, c in table("%s/%s" % (ROOT, ref)):
        if len(c) == 8 and c[0].startswith("Voynich"):
            tag, lg, s = c[0][8:], c[1], norm(c[2])
            pre = "t418b.logged.%s.%s.%s" % (tag, lg, s)
            at = "%s:%d" % (ref, i)
            key = (tag, lg, s)
            cell_check("t418b", rd, key, "pages", c[3], "%d" % V[pre + ".n"], "exact", at)
            cell_check("t418b", rd, key, "head/later", c[4], "%s / %s" % (f3(V[pre + ".head"]), f3(V[pre + ".later"])), "exact", at)
            cell_check("t418b", rd, key, "D", c[5], sg(V[pre + ".D"], 4), "exact", at)
            cell_check("t418b", rd, key, "p", c[7], "%.7f" % V[pre + ".p"], "p", at, nt=5000, no=40000)
        elif len(c) == 4 and c[0].startswith("Voynich") and re.fullmatch(r"\d\.\d{5}", c[2]):
            tag, lg = c[0][8:], c[1]
            pre = "t418b.logged.%s.%s" % (tag, lg)
            at = "%s:%d" % (ref, i)
            cell_check("t418b", rd, (tag, lg), "Q", c[2], "%.5f" % V[pre + ".Q"], "exact", at)
            cell_check("t418b", rd, (tag, lg), "Q p", c[3], "%.7f" % V[pre + ".Qp"], "p", at, nt=10000, no=20000)


def c0_controls():
    txt = open("%s/results/t1579/controls_c0.md" % ROOT).read()
    N = 100
    rd = "C0-logged"
    f = lambda pat: [int(x) for x in re.search(pat, txt).groups()]
    # T413d: target single draws passed; gate follows when the own pass rate is at least 90%
    for lang, m, key in (("A", "m1", 0), ("A", "m2", 1), ("B", "m1", 2), ("B", "m2", 3)):
        k = int(re.search(r"Latin %s %s: pours with p<=.05: (\d+)/" % (lang, m), txt)[1])
        add("ctl.t413d.neg.%s.%s" % (lang, m), "t413d", rd, "Latin %s %s" % (lang, m), "negative control p>.05", "pass (one draw)", "p>.05 in %d/%d pours" % (N - k, N), "pass if own pass rate >= 90%", N - k >= 90, "results/t413d/t413d.md:%d" % (4 + key if False else 4))
    for lang in "AB":
        k = int(re.search(r"\(q 0\.27\) %s m2: p<=.005 in (\d+)/" % lang, txt)[1])
        add("ctl.t413d.pos.%s" % lang, "t413d", rd, "planted long words %s" % lang, "m2 p<=.005", "pass (p .0002)", "%d/%d pours" % (k, N), "pass if own detection rate >= 90%", k >= 90, "results/t413d/t413d.md:6")
    a = f(r"negative: false alarms (\d+)/\d+; mean dbar [+-][\d.]+\nplant")
    # T418a
    blocks = txt.split("## ")
    b = {x.split(" ")[0]: x for x in blocks}
    def cnt(block, pat):
        return int(re.search(pat, block)[1])
    for rep, blk, tneg, tpos, line in (("t418a", "T418a", 2, 12, 11), ("t418f", "T418f", 1, 19, 11)):
        bl = b[blk]
        kn = cnt(bl, r"false alarms (\d+)/")
        kp = cnt(bl, r"detected (\d+)/\d+\n" if rep == "t418a" else r"detected (\d+)/\d+")
        add("ctl.%s.neg" % rep, rep, rd, "control", "false alarms", "%d/20" % tneg, "%d/%d" % (kn, N), "draw rule (counts)", count_match(tneg, 20, kn, N), "results/%s/%s.md:%d" % (rep, rep, line))
        add("ctl.%s.pos" % rep, rep, rd, "control", "plant detected", "%d/20" % tpos, "%d/%d" % (kp, N), "draw rule (counts)", count_match(tpos, 20, kp, N), "results/%s/%s.md:%d" % (rep, rep, line + 1))
    bl = b["T418b"]
    vals = dict(neg_hetA=(0, cnt(bl, r"heterogeneity A p<=.05 (\d+)")), neg_hetB=(2, cnt(bl, r"B (\d+); recipes")), neg_rec=(2, cnt(bl, r"recipes excess \(B S\) (\d+) of")),
                uni_rec=(20, cnt(bl, r"recipes excess found (\d+)/")), uni_hetA=(0, cnt(bl, r"heterogeneity A (\d+), B")), uni_hetB=(2, cnt(bl, r"heterogeneity A \d+, B (\d+)")),
                herb=(10, cnt(bl, r"detected (\d+)/")))
    for k, (t, o) in vals.items():
        add("ctl.t418b.%s" % k, "t418b", rd, "control", k, "%d/20" % t, "%d/%d" % (o, N), "draw rule (counts)", count_match(t, 20, o, N), "results/t418b/t418b.md:%d" % (8 + list(vals).index(k) // 2 if False else 8))


def calls(d):
    """the calls under each reading, recomputed by the scripts' stated rules"""
    for reading in ("logged", "written"):
        a13 = open("%s/cv_t413d_%s.md" % (d, reading)).read().split("\n")
        cells = {}
        for x in a13:
            c = [y.strip() for y in x.strip().strip("|").split("|")]
            if len(c) >= 9 and c[0].startswith("Voynich"):
                cells[(c[0][8:], c[1])] = (num(c[5])[0], num(c[8])[0])
        for lg in "AB":
            z, i = cells[("ZL", lg)], cells[("IT2a", lg)]
            sup = any(z[k] <= .005 and i[k] <= .005 for k in (0, 1))
            add("call.t413d.%s.%s" % (reading, lg), "t413d", reading, lg, "call", "supported", "supported" if sup else "not supported", "script's rule", sup, "results/t413d/t413d.md:%d" % (17 if lg == "A" else 18))
        o = open("%s/cv_t418a_%s.md" % (d, reading)).read()
        r = {}
        for x in o.split("\n"):
            c = [y.strip() for y in x.strip().strip("|").split("|")]
            if len(c) == 8 and c[1] == "A":
                r[c[0]] = (num(c[7])[0], num(c[6])[1])
        v = "supported" if r["ZL"][0] <= .01 and r["IT2a"][0] <= .01 else "refuted" if r["ZL"][1] < .011 and r["IT2a"][1] < .011 else "undecided"
        add("call.t418a.%s.A" % reading, "t418a", reading, "A", "call", "undecided", v, "script's rule", v == "undecided", "results/t418a/t418a.md:19")
        o = open("%s/cv_t418f_%s.md" % (d, reading)).read()
        r = {}
        for x in o.split("\n"):
            c = [y.strip() for y in x.strip().strip("|").split("|")]
            if len(c) == 8 and c[1] == "B":
                r[c[0]] = (num(c[7])[0], num(c[6])[1])
        v = "supported" if r["ZL"][0] <= .01 and r["IT2a"][0] <= .01 else "refuted" if r["ZL"][1] < .011 and r["IT2a"][1] < .011 else "undecided"
        add("call.t418f.%s.B" % reading, "t418f", reading, "B", "call", "refuted", v, "script's rule", v == "refuted", "results/t418f/t418f.md:19")
        o = open("%s/cv_t418b_%s.md" % (d, reading)).read()
        qp = {}
        for x in o.split("\n"):
            m = re.match(r"\| (\w+) \| ([AB]) \| Q ([\d.]+) \| p ([\d.]+) \|", x)
            if m:
                qp[(m[1], m[2])] = float(m[4])
        for lg in "AB":
            a, b = qp[("ZL", lg)], qp[("IT2a", lg)]
            v = "differ" if a <= .01 and b <= .01 else "same" if a > .05 and b > .05 else "undecided"
            add("call.t418b.%s.het%s" % (reading, lg), "t418b", reading, lg, "heterogeneity call", "same", v, "script's rule", v == "same", "results/t418b/t418b.md:%d" % (43 if lg == "A" else 44))
        recipes = {}
        for x in o.split("\n"):
            c = [y.strip() for y in x.strip().strip("|").split("|")]
            if len(c) == 8 and c[1] == "B" and c[2] == "S":
                recipes[c[0]] = num(c[7])[0]
        v = "present" if recipes["ZL"] <= .01 and recipes["IT2a"] <= .01 else "not shown"
        add("call.t418b.%s.recipes" % reading, "t418b", reading, "B S", "recipes call", "not shown", v, "script's rule", v == "not shown", "results/t418b/t418b.md:45")


def main():
    d = "%s/results/t1579/c1" % ROOT
    run_c1("logged", d)

    written_vs_rows(d)
    calls(d)
    c0()
    c0_controls()
    with open("%s/checks.csv" % OUT, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["id", "report", "reading", "row", "quantity", "target", "own", "rule", "result", "case"])
        w.writeheader()
        for r in rows:
            w.writerow(r)
    tot = {}
    for r in rows:
        tot[(r["reading"], r["result"])] = tot.get((r["reading"], r["result"]), 0) + 1
    print(tot)


main()
