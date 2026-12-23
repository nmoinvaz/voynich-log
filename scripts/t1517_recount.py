"""Recount of T176 under its code's conventions, with own draws.
Usage: t1517_recount.py ZL3b-n.txt OUTDIR"""
import collections, csv, math, random, re, sys
from pathlib import Path

BASE = dict(loci="P", braces="keep", comma="space", bad="drop", gap="space", units="bench",
            rosettes="out", draw="subset", ends="rank")
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CHAR = re.compile(r"[a-z]")

def load(path, o):
    meta, pages = {}, collections.defaultdict(list)
    name_re = r"f\w+" if o["rosettes"] == "in" else r"f\d+[rv]\d?"
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(%s)>\s*<!(.*)>" % name_re, raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = re.match(r"<(%s)\.\d+,[@+*=~&]?(\w)\w?>\s*(.*)" % name_re, raw)
        if not m or (o["loci"] == "P" and m[2] != "P"):
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3])
        t = re.sub(r"<[^>]*>", "", t.replace("<->", "." if o["gap"] == "space" else ""))
        t = re.sub(r"\{([^}]*)\}", r"\1" if o["braces"] == "keep" else "", t)
        t = t.replace(",", "." if o["comma"] == "space" else "")
        tok = TOK if o["units"] == "bench" else CHAR
        words = [tok.findall(x) if re.fullmatch(r"[a-z]+", x) else None for x in t.split(".") if x]
        if o["bad"] == "drop":
            words = [w for w in words if w]
        if any(words):
            pages[m[1]].append(words)
    groups = collections.defaultdict(list)
    for name, lines in pages.items():
        d = meta.get(name, {})
        if d.get("L") in ("A", "B"):
            groups[(d["L"], d.get("H", "?"))].append(lines)
    return groups

def pairs(lines):
    return [(a[-1], b[0]) if a and b else None for l in lines for a, b in zip(l, l[1:])]

def mi(ps):
    n = len(ps)
    a = collections.Counter(x for x, _ in ps)
    b = collections.Counter(y for _, y in ps)
    j = collections.Counter(ps)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in j.items())

def shuffled(lines, rnd):
    flat = [w for l in lines for w in l]
    rnd.shuffle(flat)
    it = iter(flat)
    return pairs([[next(it) for _ in l] for l in lines])

def both(real, sh):
    return [(a, b) for a, b in zip(real, sh) if a is not None and b is not None]

def excess(pages, n, rnd, how):
    if how == "pages":
        got = []
        while len(got) < n:
            p = rnd.choice(pages)
            got += both(pairs(p), shuffled(p, rnd))
        got = got[:n]
    else:
        sh = [x for p in pages for x in shuffled(p, rnd)]
        got = both([x for p in pages for x in pairs(p)], sh)
        if how == "subset":
            got = rnd.sample(got, min(n, len(got)))  # "break" leaves fewer than n
        else:
            got = rnd.choices(got, k=n)
    return mi([a for a, _ in got]) - mi([b for _, b in got])

def pct(v, q):
    s = sorted(v)
    k = (len(s) - 1) * q
    i = int(k)
    return s[i] + (s[min(i + 1, len(s) - 1)] - s[i]) * (k - i)

def summary(v, how):
    s = sorted(v)
    if how == "rank":
        return sum(s) / len(s), s[1], s[38]
    return sum(s) / len(s), pct(s, 0.025), pct(s, 0.975)

def run(path, o, base_seed=10000):
    groups = load(path, o)
    size = {g: sum(x is not None for p in ps for x in pairs(p)) for g, ps in groups.items()}
    keys = sorted(g for g in size if size[g] >= 1500)
    n = min(size[g] for g in keys)
    res = {}
    for g in keys:
        v = [excess(groups[g], n, random.Random(base_seed + d), o["draw"]) for d in range(40)]
        res[g] = dict(n=n, size=size[g], v=v, s=summary(v, o["ends"]))
    return res, size

def ses(v, how):
    mean = sum(v) / 40
    sm = (sum((a - mean) ** 2 for a in v) / 39 / 40) ** 0.5
    br = random.Random(2)
    boots = [summary([br.choice(v) for _ in v], how)[1:] for _ in range(10000)]
    out = [sm]
    for i in (0, 1):
        e = [b[i] for b in boots]
        me = sum(e) / len(e)
        out.append((sum((a - me) ** 2 for a in e) / len(e)) ** 0.5)
    return out

def overlap(a, b):
    return a[1] <= b[2] and b[1] <= a[2]

def main():
    path, out = sys.argv[1], Path(sys.argv[2])
    res, size = run(path, BASE)
    A, B2, B3 = ("A", "1"), ("B", "2"), ("B", "3")
    rows, info = [], []
    def exact(name, target, got, deciding):
        rows.append([name, target, got, "exact", deciding, "pass" if str(target) == str(got) else "FAIL"])
    full = {A: (0.13735044418797687, 0.13400339336533432, 0.14165536025572367),
            B2: (0.2612673573461386, 0.2560702855829978, 0.2681517338305543),
            B3: (0.24629408007540116, 0.24063505056201653, 0.25221917536466726)}
    table = {A: (0.137, 0.134, 0.142), B2: (0.261, 0.256, 0.268), B3: (0.246, 0.241, 0.252)}
    for g in (A, B2, B3):
        lab = "%s hand %s" % g
        r = res[g]
        exact(lab + " pairs (report)", 8970, r["n"], "yes")
        se = ses(r["v"], BASE["ends"])
        info.append("%s size %d n %d mean %.6f low %.6f high %.6f se_mean %.6f se_low %.6f se_high %.6f"
                    % (lab, r["size"], r["n"], *r["s"], *se))
        for src, vals, half, dec in (("report table and F178", table, 0.0005, "yes"), ("report tuple", full, 0.0, "no")):
            for i, what in enumerate(("excess", "range low", "range high")):
                if src == "report table and F178" and g == A and what != "excess":
                    src_name = "report table"
                else:
                    src_name = src
                tol = 4 * math.sqrt(2) * se[i] + half
                got = r["s"][i]
                rows.append(["%s %s (%s)" % (lab, what, src_name), vals[g][i], "%.6f" % got, "%.6f" % tol,
                             dec, "pass" if abs(vals[g][i] - got) <= tol else "FAIL"])
    exact("B hand 2 and B hand 3 ranges do not overlap", True, not overlap(res[B2]["s"], res[B3]["s"]), "yes")
    for g in (B2, B3):
        exact("B hand %s range entirely above A hand 1" % g[1], True, res[g]["s"][1] > res[A]["s"][2], "yes")
    exact("B hand 2 excess above B hand 3 (F178)", True, res[B2]["s"][0] > res[B3]["s"][0], "no")
    exact("draws (row, F178)", 40, len(res[A]["v"]), "no")
    exact("A hands with 1500 pairs or more (F178)", 1, sum(1 for g in res if g[0] == "A"), "no")
    exact("groups listed (report)", "A1 B2 B3", " ".join(g[0] + g[1] for g in res), "no")
    old, _ = run(path, dict(BASE, braces="delete"))
    info.append("braces deleted: " + "; ".join("%s%s n %d mean %.6f %.6f %.6f" % (*g, r["n"], *r["s"]) for g, r in old.items()))
    info.append("group sizes " + " ".join("%s%s=%d" % (*g, size[g]) for g in sorted(size)))
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("name T176 recount tolerance deciding pass".split())
        w.writerows(rows)
    base = {g: res[g] for g in (A, B2, B3)}
    steps = [
        ("locus types used", "loci", "all"), ("letters inside braces", "braces", "delete"),
        ("comma (uncertain space)", "comma", "join"), ("word not all a-z: dropped and neighbors paired", "bad", "break"),
        ("drawing gap <->", "gap", "join"), ("ch sh and benched gallows as one glyph", "units", "letters"),
        ("fRos left out", "rosettes", "in"), ("draw: n pairs without replacement", "draw", "choices"),
        ("draw: n pairs without replacement", "draw", "pages"), ("range ends: 2nd and 39th of 40", "ends", "linear")]
    with open(out / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "code", "alternative", "n", "A1 excess low high", "B2 excess low high",
                    "B3 excess low high", "B ranges overlap"])
        def line(step, code, alt, r):
            w.writerow([step, code, alt, r[A]["n"]] + ["%.4f %.4f %.4f" % r[g]["s"] for g in (A, B2, B3)]
                       + [overlap(r[B2]["s"], r[B3]["s"])])
        line("none (code's convention)", "", "", base)
        for step, k, alt in steps:
            line(step, BASE[k], alt, run(path, dict(BASE, **{k: alt}))[0])
        w.writerow(["groups need 1500 pairs", "1500", "any of 1000 to 8900", "same", "same groups", "", "", ""])
    (out / "summary.txt").write_text("\n".join(info) + "\n")
    print("deciding", sum(r[4] == "yes" for r in rows), "failed", [r[0] for r in rows if r[5] != "pass"])
    print("\n".join(info))

if __name__ == "__main__":
    main()
