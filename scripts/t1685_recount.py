"""T1685: independent recount of T1630's page-end squeeze test.

Usage: t1685_recount.py DL OUT STAGE   (STAGE: count | control | blind | checks)
Standard library only. Built from results/t1630/README.md and plan.md.
"""
import csv
import math
import os
import random
import re
import sys

N_SHUF = 10000
N_CTRL = 20
GLYPH = set("abcdefghijklmnopqrstuvwxyz?")

LOCUS = re.compile(r"<(f\w+)\.(\d+),([^\w<>])(\w+)>\s*(.*)$")
HEAD = re.compile(r"<(f\w+)>\s+<!(.*)>\s*$")


def fields(h):
    return dict(re.findall(r"\$(\w)=(\S+)", h))


def clean(raw, zl):
    t = raw
    if zl:
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    t = re.sub(r"<[^>]*>", "", t)
    if zl:
        t = t.replace("{", "").replace("}", "")
        t = t.replace(",", ".")
    return t


def words_of(t):
    return [w for w in t.split(".") if any(c in GLYPH for c in w)]


def glyphs(t):
    return sum(1 for c in t if c in GLYPH)


def units(t):
    n = 0
    for w in t.split("."):
        i = 0
        while i < len(w):
            if w[i : i + 3] in ("cth", "ckh", "cph", "cfh"):
                i += 3
                n += 1
            elif w[i : i + 2] in ("ch", "sh"):
                i += 2
                n += 1
            elif w[i] in GLYPH:
                i += 1
                n += 1
            else:
                i += 1
    return n


def load(path, zl):
    """pages: list of dict(id, L, I, par=[(lineno, raw, last, gap)])."""
    pages = []
    cur = None
    with open(path, encoding="utf-8") as f:
        for ln, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if line.startswith("#"):
                continue
            m = HEAD.match(line)
            if m:
                fl = fields(m.group(2))
                cur = {"id": m.group(1), "L": fl.get("L"), "I": fl.get("I"), "par": []}
                pages.append(cur)
                continue
            m = LOCUS.match(line)
            if not m or cur is None:
                continue
            if m.group(4)[0] != "P":
                continue
            raw = m.group(5)
            cur["par"].append(
                {
                    "ln": ln,
                    "loc": "%s.%s" % (m.group(1), m.group(2)),
                    "raw": raw,
                    "last": "<$>" in raw,
                    "gap": "<->" in raw or "<~>" in raw,
                }
            )
    for p in pages:
        full = []
        for q in p["par"]:
            if q["last"] or q["gap"]:
                continue
            t = clean(q["raw"], zl)
            full.append(
                {
                    "ln": q["ln"],
                    "loc": q["loc"],
                    "text": t,
                    "g": glyphs(t),
                    "u": units(t),
                    "w": len(words_of(t)),
                }
            )
        p["full"] = full
    return pages


def sets(pages):
    dec, oth = [], []
    for p in pages:
        nf = len(p["full"])
        if nf < 6:
            continue
        if p["L"] == "B" and p["I"] == "S":
            dec.append(p)
        elif len(p["par"]) >= 10:
            oth.append(p)
    return dec, oth


def dstat(vals, k=3):
    n = len(vals)
    tot = sum(vals)
    last = sum(vals[-k:])
    first = sum(vals[:k])
    return (
        last / k - (tot - last) / (n - k),
        first / k - (tot - first) / (n - k),
    )


def obs_means(pages, key):
    P = len(pages)
    dl = df = 0.0
    neg = 0
    for p in pages:
        a, b = dstat([x[key] for x in p["full"]])
        dl += a
        df += b
        neg += a < 0
    return dl / P, df / P, neg


def null_counts(pages, keys, obs, seed, n=N_SHUF):
    """one shuffle of line indices per page, all keys; counts of last/first >= and <= obs."""
    rng = random.Random(seed)
    P = len(pages)
    idx = [list(range(len(p["full"]))) for p in pages]
    vals = [{k: [x[k] for x in p["full"]] for k in keys} for p in pages]
    cnt = {k: [0, 0, 0, 0] for k in keys}  # last_hi last_lo first_hi first_lo
    for _ in range(n):
        acc = {k: [0.0, 0.0] for k in keys}
        for pi in range(P):
            ix = idx[pi]
            rng.shuffle(ix)
            for k in keys:
                v = vals[pi][k]
                sv = [v[i] for i in ix]
                a, b = dstat(sv)
                acc[k][0] += a
                acc[k][1] += b
        for k in keys:
            dl, df = acc[k][0] / P, acc[k][1] / P
            ol, of = obs[k]
            c = cnt[k]
            if dl >= ol - 1e-9:
                c[0] += 1
            if dl <= ol + 1e-9:
                c[1] += 1
            if df >= of - 1e-9:
                c[2] += 1
            if df <= of + 1e-9:
                c[3] += 1
    return cnt


def exact_sd(pages, key):
    var = 0.0
    for p in pages:
        v = [x[key] for x in p["full"]]
        n = len(v)
        m = sum(v) / n
        s2 = sum((x - m) ** 2 for x in v) / n
        var += n * n * s2 / (3 * (n - 3) * (n - 1))
    return math.sqrt(var) / len(pages)


# ---------------------------------------------------------------- count
def stage_count(DL, out):
    res = []
    lines_rows = []
    pages_rows = []
    elig = []
    for name, zl, fn in (("IT2a", False, "IT2a-n.txt"), ("ZL3b", True, "ZL3b-n.txt")):
        pages = load(os.path.join(DL, "ivtff", fn), zl)
        dec, oth = sets(pages)
        for label, ps in (("recipe", dec), ("other", oth)):
            for p in ps:
                elig.append((name, label, p["id"], p["L"], p["I"], len(p["par"]), len(p["full"])))
        for label, ps in (("recipe", dec), ("other", oth)):
            if not ps:
                continue
            obs = {}
            row = {"src": name, "set": label, "pages": len(ps), "lines": sum(len(p["full"]) for p in ps)}
            for k in "guw":
                dl, df, neg = obs_means(ps, k)
                obs[k] = (dl, df)
                row["last_" + k], row["first_" + k], row["neg_" + k] = dl, df, neg
                row["sd_" + k] = exact_sd(ps, k)
            cnt = null_counts(ps, "guw", obs, 1630)
            for k in "guw":
                c = cnt[k]
                row["hits_%s_last_hi" % k] = c[0]
                row["hits_%s_last_lo" % k] = c[1]
                row["hits_%s_first_hi" % k] = c[2]
                row["hits_%s_first_lo" % k] = c[3]
            res.append(row)
            if name == "IT2a" and label == "recipe":
                for p in ps:
                    a, b = dstat([x["g"] for x in p["full"]])
                    pages_rows.append((p["id"], len(p["par"]), len(p["full"]), "%.4f" % a, "%.4f" % b))
                    for i, x in enumerate(p["full"], 1):
                        lines_rows.append((p["id"], i, x["ln"], x["g"], x["u"], x["w"]))
    with open(os.path.join(out, "eligible.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["src", "set", "page", "L", "I", "par_lines", "full_lines"])
        w.writerows(elig)
    with open(os.path.join(out, "lines_it2a_recipe.tsv"), "w") as f:
        f.write("page\tfull_idx\tfile_line\tglyphs\tunits\twords\n")
        for r in lines_rows:
            f.write("\t".join(map(str, r)) + "\n")
    with open(os.path.join(out, "pages_it2a_recipe.tsv"), "w") as f:
        f.write("page\tpar_lines\tfull_lines\tD_last_glyphs\tD_first_glyphs\n")
        for r in pages_rows:
            f.write("\t".join(map(str, r)) + "\n")
    keys = list(res[0].keys())
    with open(os.path.join(out, "scores.tsv"), "w") as f:
        f.write("\t".join(keys) + "\n")
        for r in res:
            f.write("\t".join(("%.6f" % r[k]) if isinstance(r[k], float) else str(r[k]) for k in keys) + "\n")


# -------------------------------------------------------------- control
def plant(text, rng):
    ws = words_of(text)
    g = glyphs(text)
    k = max(1, round(0.08 * g))
    for _ in range(k):
        wi = rng.randrange(len(ws))
        w = ws[wi]
        pos = [i for i, c in enumerate(w) if c in GLYPH]
        j = rng.choice(pos)
        ws[wi] = w[: j + 1] + w[j:]
    return ".".join(ws)


def stage_control(DL, out):
    pages = load(os.path.join(DL, "ivtff", "IT2a-n.txt"), False)
    dec, _ = sets(pages)
    P = len(dec)
    lines = []
    for d in range(N_CTRL):
        orng = random.Random("t1630-order-%d" % d)
        prng = random.Random("t1630-plant-%d" % d)
        pages_u, pages_p = [], []
        for p in dec:
            texts = [x["text"] for x in p["full"]]
            orng.shuffle(texts)
            pages_u.append([glyphs(t) for t in texts])
            pl = texts[:-3] + [plant(t, prng) for t in texts[-3:]]
            pages_p.append([glyphs(t) for t in pl])
        r = {}
        for tag, pv in (("planted", pages_p), ("unplanted", pages_u)):
            rng = random.Random(1630 + 1000 * (d + 1))
            obs = sum(dstat(v)[0] for v in pv) / P
            hits = 0
            work = [list(v) for v in pv]
            for _ in range(N_SHUF):
                s = 0.0
                for v in work:
                    rng.shuffle(v)
                    n = len(v)
                    l3 = v[-1] + v[-2] + v[-3]
                    s += l3 / 3 - (sum(v) - l3) / (n - 3)
                if s / P >= obs - 1e-9:
                    hits += 1
            r[tag] = (obs, hits, (1 + hits) / (N_SHUF + 1))
        lines.append((d, r))
    with open(os.path.join(out, "control.tsv"), "w") as f:
        f.write("draw\tD_planted\thits_planted\tp_planted\tD_unplanted\thits_unplanted\tp_unplanted\n")
        for d, r in lines:
            f.write(
                "%d\t%.4f\t%d\t%.6f\t%.4f\t%d\t%.6f\n"
                % (d, r["planted"][0], r["planted"][1], r["planted"][2], r["unplanted"][0], r["unplanted"][1], r["unplanted"][2])
            )
    kp = sum(1 for _, r in lines if r["planted"][2] < 0.01)
    ku = sum(1 for _, r in lines if r["unplanted"][2] < 0.01)
    gate = kp >= 18 and ku <= 1
    with open(os.path.join(out, "control.txt"), "w") as f:
        f.write("planted p<.01: %d of %d\nunplanted p<.01: %d of %d\ngate (>=18, <=1): %s\n" % (kp, N_CTRL, ku, N_CTRL, "pass" if gate else "FAIL"))


# ---------------------------------------------------------------- judge
def read_scores(out):
    rows = {}
    with open(os.path.join(out, "scores.tsv")) as f:
        hdr = f.readline().rstrip("\n").split("\t")
        for line in f:
            v = line.rstrip("\n").split("\t")
            r = dict(zip(hdr, v))
            rows[(r["src"], r["set"])] = r
    return rows


def read_control(out):
    kp = ku = 0
    with open(os.path.join(out, "control.tsv")) as f:
        f.readline()
        for line in f:
            v = line.split("\t")
            kp += float(v[3]) < 0.01
            ku += float(v[6]) < 0.01
    return kp, ku


def judge_exact(target, own, dec=2):
    return ("%.*f" % (dec, own)) == target.lstrip("+").replace("−", "-") or ("%.*f" % (dec, own)) == target


def judge_p(p_t, h_o, n_t, n_o, digits, hits_t=None):
    """p_t printed target; h_o own hits with p=(1+h)/(n+1). returns (own p, tol, ok)."""
    p_o = (1 + h_o) / (n_o + 1)
    h_t = hits_t if hits_t is not None else round(p_t * (n_t + 1) - 1)
    edge = h_t in (0, n_t) or h_o in (0, n_o)
    if edge:
        pb = (h_t + h_o + 1) / (n_t + n_o + 2)
        se = math.sqrt(2 * pb * (1 - pb) / n_t) if n_t == n_o else math.sqrt(pb * (1 - pb) * (1 / n_t + 1 / n_o))
    else:
        se = math.sqrt(p_t * (1 - p_t) / n_t + p_o * (1 - p_o) / n_o)
    tol = 4 * se + 0.5 * 10 ** (-digits)
    return p_o, tol, abs(p_o - p_t) <= tol


def judge_k(k_t, k_o, n=N_CTRL):
    edge = k_t in (0, n) or k_o in (0, n)
    if edge:
        pb = (k_t + k_o + 1) / (2 * n + 2)
        se = math.sqrt(2 * pb * (1 - pb) / n)
    else:
        a, b = k_t / n, k_o / n
        se = math.sqrt(a * (1 - a) / n + b * (1 - b) / n)
    tol = 4 * se + 0.5 / n
    return tol, abs(k_t - k_o) / n <= tol


def build_rows(out, n_t=N_SHUF):
    S = read_scores(out)
    kp, ku = read_control(out)
    R = []  # id, deciding, target, own, tol, ok, case
    cite = "results/t1630/README.md"

    def ex(i, dec, tgt, own, case, d=2):
        ok = ("%.*f" % (d, own)) == tgt.replace("+", "")
        R.append((i, dec, tgt, "%.*f" % (d, own), "exact", ok, "" if ok else case))

    def exi(i, dec, tgt, own, case):
        ok = int(own) == int(tgt)
        R.append((i, dec, str(tgt), str(own), "exact", ok, "" if ok else case))

    def pv(i, dec, tgt, h_o, digits, case, hits_t=None):
        p_o, tol, ok = judge_p(float(tgt), int(h_o), n_t, N_SHUF, digits, hits_t)
        R.append((i, dec, tgt, "%.*f" % (digits, p_o), "%.4f" % tol, ok, "" if ok else case))

    r = S[("IT2a", "recipe")]
    L = lambda n: "%s:%d" % (cite, n)
    exi("it2a_recipe_pages", "yes", 23, r["pages"], L(11))
    exi("it2a_recipe_full_lines", "yes", 794, r["lines"], L(11))
    ex("it2a_recipe_D_last_glyphs", "yes", "-3.7175", float(r["last_g"]), L(14), 4)
    pv("it2a_recipe_p_hi_last_glyphs", "yes", "1.0000", r["hits_g_last_hi"], 4, L(15))
    pv("it2a_recipe_p_lo_last_glyphs", "no", "0.0001", r["hits_g_last_lo"], 4, L(15))
    exi("it2a_recipe_pages_D_neg", "yes", 19, r["neg_g"], L(17))
    ex("it2a_recipe_D_first_glyphs", "yes", "+2.35", float(r["first_g"]), L(23))
    pv("it2a_recipe_p_hi_first_glyphs", "yes", ".0001", r["hits_g_first_hi"], 4, L(23))
    R.append(("control_planted_k_of_20", "yes", "20", str(kp), "%.3f" % judge_k(20, kp)[0], judge_k(20, kp)[1], "" if judge_k(20, kp)[1] else L(12)))
    R.append(("control_unplanted_k_of_20", "yes", "0", str(ku), "%.3f" % judge_k(0, ku)[0], judge_k(0, ku)[1], "" if judge_k(0, ku)[1] else L(12)))
    R.append(("control_gate_own", "yes", "pass", "pass" if (kp >= 18 and ku <= 1) else "FAIL", "gate", kp >= 18 and ku <= 1, ""))
    R.append(("call_refuted_D_le_0", "yes", "refuted", "refuted" if float(r["last_g"]) <= 0 else "not refuted", "rule", float(r["last_g"]) <= 0, ""))
    # beside
    ex("it2a_recipe_last_units", "no", "-2.75", float(r["last_u"]), L(23))
    ex("it2a_recipe_last_words", "no", "-0.42", float(r["last_w"]), L(23))
    ex("it2a_recipe_first_words", "no", "+0.34", float(r["first_w"]), L(23))
    pv("it2a_recipe_p_hi_first_words", "no", ".013", r["hits_w_first_hi"], 3, L(23))
    ex("it2a_recipe_null_sd_glyphs", "no", "0.54", float(r["sd_g"]), L(22), 2)
    ex("it2a_recipe_null_sd_words", "no", "0.15", float(r["sd_w"]), L(22), 2)
    o = S[("IT2a", "other")]
    exi("it2a_other_pages", "no", 102, o["pages"], L(26))
    for key, tg in (("last_g", "-4.37"), ("first_g", "+4.59"), ("last_u", "-3.67"), ("last_w", "-0.62"), ("first_w", "+0.75")):
        ex("it2a_other_" + key, "no", tg, float(o[key]), L(26))
    z = S.get(("ZL3b", "recipe"))
    zo = S.get(("ZL3b", "other"))
    if z:
        exi("zl3b_recipe_pages", "no", 23, z["pages"], L(27))
        for key, tg in (("last_g", "-3.66"), ("first_g", "+2.34"), ("last_u", "-2.70"), ("last_w", "-0.34"), ("first_w", "+0.20")):
            ex("zl3b_recipe_" + key, "no", tg, float(z[key]), L(27))
    if zo:
        exi("zl3b_other_pages", "no", 106, zo["pages"], L(28))
        for key, tg in (("last_g", "-3.93"), ("first_g", "+4.39"), ("last_u", "-3.27"), ("last_w", "-0.61"), ("first_w", "+0.69")):
            ex("zl3b_other_" + key, "no", tg, float(zo[key]), L(28))
    cp = os.path.join(out, "cremma.tsv")
    if os.path.exists(cp):
        C = {}
        for line in open(cp):
            v = line.rstrip("\n").split("\t")
            C[v[0]] = v[1:]
        cite2 = "results/t1630/README.md:36"
        exi("cremma_pages", "no", 115, C["pages"][0], cite2)
        exi("cremma_manuscripts_with_eligible_pages", "no", 21, C["manuscripts"][0], cite2)
        g = C["glyphs"]
        w = C["words"]
        for nm, txt, tg in (("last_g", g[0], "+1.25"), ("first_g", g[1], "-0.25"), ("last_w", w[0], "+0.40")):
            ex("cremma_" + nm, "no", tg, float(txt.split()[1]), cite2)
        rng = [x for x in C if x.startswith("per-manuscript")][0]
        R.append(("cremma_per_ms_range_last_g", "no", "-2.6 to +6.2", rng.split(": ")[1].split(" (")[0] + " .. " + rng.split("max ")[1].split(" (")[0], "2 digits", True, ""))
    return R


def write_rows(path, R, only_deciding):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["check", "deciding", "target", "own", "tolerance", "result", "failing_case"])
        for x in R:
            if only_deciding and x[1] != "yes":
                continue
            w.writerow([x[0], x[1], x[2], x[3], x[4], "pass" if x[5] else "FAIL", x[6]])


def main():
    DL, out, stage = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    if stage == "count":
        stage_count(DL, out)
    elif stage == "control":
        stage_control(DL, out)
    elif stage == "blind":
        write_rows(os.path.join(out, "blind.csv"), build_rows(out), True)
    elif stage == "checks":
        write_rows(os.path.join(out, "checks.csv"), build_rows(out), False)
    else:
        sys.exit("stage?")


if __name__ == "__main__":
    main()
