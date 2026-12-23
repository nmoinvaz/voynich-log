"""Recount of T053 under the reviewed code's conventions, standard library only.
Usage: t1502_recount.py DL TIMM OUTDIR"""
import collections, csv, html, math, re, statistics, sys, unicodedata

SIZE, CAP, TOP, CTX, WIN = 2500, 8, 100, 1000, 3
LANGS, BOOKS = ("Latin", "Italian", "Vietnamese"), ("GEN", "PSA", "ISA", "JER")

# pairs, median, min, max as printed in results/t053.md
T053 = """Bathing B,1,0.0041,0.0041,0.0041
Stars B,3,0.0053,0.0018,0.0065
Timm generator,3,0.0068,0.0063,0.0116
Latin GEN,7,0.0060,0.0048,0.0212
Latin PSA,7,0.0032,0.0023,0.0067
Latin ISA,7,0.0054,0.0030,0.0140
Latin JER,7,0.0049,0.0032,0.0099
Italian GEN,7,0.0064,0.0029,0.0262
Italian PSA,7,0.0060,0.0023,0.0065
Italian ISA,7,0.0049,0.0024,0.0107
Italian JER,7,0.0040,0.0023,0.0073
Vietnamese GEN,7,0.0127,0.0030,0.0248
Vietnamese PSA,7,0.0035,0.0026,0.0087
Vietnamese ISA,7,0.0075,0.0038,0.0093
Vietnamese JER,7,0.0048,0.0024,0.0075"""

def voynich(path, keep_braces=False, by_header=False, all_loci=False):
    sec = {"Bathing B": [], "Stars B": []}
    head = {}
    kind = r"[^>]*" if all_loci else r"[@+*=~&]?P\w?"
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s+<!(.*)>", raw)
        if h:
            head[h[1]] = dict(re.findall(r"\$(\w)=(\w)", h[2]))
        m = re.match(r"<(f\d+[rv]\d?)\.\d+," + kind + r">\s*(.*)", raw)
        if not m:
            continue
        page, t = m[1], m[2]
        n = int(re.match(r"f(\d+)", page)[1])
        if by_header:
            v = head.get(page, {})
            name = {"B": "Bathing B", "S": "Stars B"}.get(v.get("I")) if v.get("L") == "B" else None
        else:
            name = "Bathing B" if 75 <= n <= 84 else "Stars B" if n >= 103 else None
        if not name:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = t.replace("{", "").replace("}", "") if keep_braces else re.sub(r"\{[^}]*\}", "", t)
        sec[name] += [w for w in t.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
    return sec

def bible(path):
    raw = open(path, encoding="utf-8").read()
    parts = re.split(r"<div id=['\"]b\.(\w+)['\"] type=['\"]book['\"]>", raw)
    out = {}
    for name, body in zip(parts[1::2], parts[2::2]):
        if name not in BOOKS:
            continue
        words = []
        for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", body, flags=re.S):
            text = unicodedata.normalize("NFC", html.unescape(seg).lower())
            words += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text).split()
        out[name] = words
    return out

def eigenvalues(a):
    """Cyclic Jacobi rotations on a symmetric matrix."""
    n = len(a)
    for _ in range(60):
        if sum(a[i][j] ** 2 for i in range(n) for j in range(i + 1, n)) < 1e-18:
            return [a[i][i] for i in range(n)]
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(a[p][q]) < 1e-11:
                    continue
                th = (a[q][q] - a[p][p]) / (2 * a[p][q])
                t = math.copysign(1, th) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                rp, rq = a[p], a[q]
                app, aqq, apq = rp[p], rq[q], rp[q]
                np_ = [c * x - s * y for x, y in zip(rp, rq)]
                nq_ = [s * x + c * y for x, y in zip(rp, rq)]
                np_[p], nq_[q], np_[q], nq_[p] = app - t * apq, aqq + t * apq, 0.0, 0.0
                a[p], a[q] = np_, nq_
                for i in range(n):
                    if i != p and i != q:
                        a[i][p], a[i][q] = np_[i], nq_[i]
    raise RuntimeError("no convergence")

def spectrum(words):
    count = collections.Counter(words)
    ti = {w: i for i, (w, _) in enumerate(count.most_common(TOP))}
    ci = {w: i for i, (w, _) in enumerate(count.most_common(CTX))}
    m = [collections.defaultdict(int) for _ in range(TOP)]
    for i, w in enumerate(words):
        if w in ti:
            for j in range(max(0, i - WIN), min(len(words), i + WIN + 1)):
                if j != i and words[j] in ci:
                    m[ti[w]][ci[words[j]]] += 1
    rows = [sum(r.values()) for r in m]
    cols = collections.Counter()
    for r in m:
        cols.update(r)
    total = sum(rows)
    unit = []
    for i, r in enumerate(m):
        p = {j: max(math.log(v * total / (rows[i] * cols[j])), 0.0) for j, v in r.items()}
        norm = math.sqrt(sum(x * x for x in p.values())) + 1e-12
        unit.append({j: x / norm for j, x in p.items()})
    gram = [[sum(x * b.get(j, 0.0) for j, x in a.items()) for b in unit] for a in unit]
    ev = sorted(eigenvalues(gram), reverse=True)
    s = sum(ev)
    return [x / s for x in ev]

def distances(words, start=0, cap=CAP):
    words = words[start:]
    k = len(words) // SIZE
    if cap:
        k = min(k, cap)
    sp = [spectrum(words[i * SIZE:(i + 1) * SIZE]) for i in range(k)]
    return [math.dist(a, b) for a, b in zip(sp, sp[1:])]

def stats(d):
    return len(d), statistics.median(d), min(d), max(d)

def main():
    dl, timm, out = sys.argv[1:4]
    path = dl + "/ivtff/ZL3b-n.txt"
    sec = voynich(path)
    sec["Timm generator"] = [w for w in (re.sub("[^a-z]", "", x) for line in open(timm, encoding="utf-8")
                                         if not line.startswith("#") for x in line.split())]
    words = {k: sec[k] for k in ("Bathing B", "Stars B", "Timm generator")}
    for lang in LANGS:
        for b, w in bible(f"{dl}/bible/{lang}.xml").items():
            words[f"{lang} {b}"] = w
    d = {k: distances(v, cap=CAP if " " in k and k.split()[0] in LANGS else 0) for k, v in words.items()}

    with open(out + "/distances.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["text", "words", "pair", "distance"])
        for k, v in d.items():
            w.writerows([k, len(words[k]), i + 1, f"{x:.6f}"] for i, x in enumerate(v))

    checks = []
    def check(name, logged, got, deciding=True):
        checks.append([name, logged, got, "exact" if "." not in logged else "printed digits",
                       "yes" if deciding else "no", "yes" if logged == got else "no"])
    for line in T053.splitlines():
        name, pairs, med, lo, hi = line.split(",")
        s = stats(d[name])
        check(f"t053.md {name} pairs", pairs, str(s[0]))
        for label, logged, got in zip(("median", "min", "max"), (med, lo, hi), s[1:]):
            check(f"t053.md {name} {label}", logged, f"{got:.4f}")
    books = [k for k in d if k.split()[0] in LANGS]
    lang_min = min(min(d[k]) for k in books)
    t = d["Timm generator"]
    med = {k: statistics.median(v) for k, v in d.items()}
    yn = lambda x: "True" if x else "False"
    for k, logged in (("Bathing B", "0.0041"), ("Stars B", "0.0053")):
        check(f"t053.md call line {k} median", logged, f"{med[k]:.4f}")
        check(f"t053.md call line {k} language chunk min", "0.0023", f"{lang_min:.4f}")
        check(f"t053.md call line {k} below every language chunk", "False", yn(med[k] < lang_min))
        check(f"t053.md call line {k} Timm low", "0.0063", f"{min(t):.4f}")
        check(f"t053.md call line {k} Timm high", "0.0116", f"{max(t):.4f}")
        check(f"t053.md call line {k} inside Timm range", "False", yn(min(t) <= med[k] <= max(t)))
    check("F047 Bathing B median", "0.004", f"{med['Bathing B']:.3f}")
    check("F047 Stars B median", "0.005", f"{med['Stars B']:.3f}")
    check("F047 book median low", "0.003", f"{min(med[k] for k in books):.3f}")
    check("F047 book median high", "0.013", f"{max(med[k] for k in books):.3f}")
    check("F047 Timm median", "0.007", f"{med['Timm generator']:.3f}")
    check("F047 language chunk min", "0.0023", f"{lang_min:.4f}")
    check("F047 Timm range low", "0.0063", f"{min(t):.4f}")
    check("F047 Timm range high", "0.0116", f"{max(t):.4f}")
    check("F047 languages", "3", str(len({k.split()[0] for k in books})))
    check("F047 books per language", "4", str(len(books) // len(LANGS)))
    check("F047 Bathing B pairs", "1", str(len(d["Bathing B"])))
    check("F047 Stars B pairs", "3", str(len(d["Stars B"])))
    check("F047 Timm drifts more than both Voynich sections", "True",
          yn(med["Timm generator"] > max(med["Bathing B"], med["Stars B"])))
    generator = all(med[k] < lang_min and min(t) <= med[k] <= max(t) for k in ("Bathing B", "Stars B"))
    check("T053 verdict", "refuted", "supported" if generator else "refuted")
    with open(out + "/checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T053", "recount", "tolerance", "deciding", "pass"])
        w.writerows(checks)
    dec = [c for c in checks if c[4] == "yes"]
    print(f"deciding checks passed: {sum(c[5] == 'yes' for c in dec)}/{len(dec)}")
    for c in checks:
        if c[5] == "no":
            print("fail:", *c[:3])

    # one convention changed at a time
    with open(out + "/variants.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "text", "words", "pairs", "median", "min", "max"])
        def emit(variant, name, ws, **kw):
            s = stats(distances(ws, **kw))
            w.writerow([variant, name, len(ws), s[0]] + [f"{x:.4f}" for x in s[1:]])
        for variant, kw in (("braces kept", {"keep_braces": True}), ("sections by page header", {"by_header": True}),
                            ("all locus types", {"all_loci": True})):
            for k, v in voynich(path, **kw).items():
                emit(variant, k, v, cap=0)
        for k in ("Bathing B", "Stars B", "Timm generator"):
            emit("remainder at the start", k, words[k], start=len(words[k]) % SIZE, cap=0)
        for k in books:
            emit("no 8-chunk cap", k, words[k], cap=0)

main()
