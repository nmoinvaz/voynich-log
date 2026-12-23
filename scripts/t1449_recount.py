"""Recount of T118 and T121 under the reviewed code's conventions, written without its imports.
Usage: t1449_recount.py OUTDIR"""
import csv, html, json, math, random, re, statistics, sys
from collections import Counter
from pathlib import Path

HOME = Path.home()
VERS = HOME / "Source/voynich-research/research/2026-11-18-opcheor-paralleles/latin/vers.tsv"
HYMNS = HOME / "Source/voynich-log/dl/verse/hymni.html"
ZL = HOME / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
SEED, SUBS, SHUF, DRAWS, SEEDS = 1449, 20, 100, 100, 40


def entropy(c):
    n = sum(c.values())
    return -sum(v / n * math.log2(v / n) for v in c.values())


def mi(pairs):
    a, b = zip(*pairs)
    return entropy(Counter(a)) + entropy(Counter(b)) - entropy(Counter(pairs))


def macer():
    notices = {}
    for r in VERS.read_text(encoding="utf-8").splitlines()[1:]:
        c = r.split("\t")
        w = re.findall(r"[a-z]+", c[-1].lower().replace("j", "i").replace("v", "u"))
        notices.setdefault(c[0], [])
        if w:
            notices[c[0]].append(w)
    return list(notices.values())


def cut(words):
    lines = [words[i:i + 8] for i in range(0, len(words), 8)]
    return [lines[i:i + 30] for i in range(0, len(lines), 30)]


def edge_info(paras):
    joint = [Counter(), Counter()]
    for p in paras:
        for l in p:
            if len(l) < 3:
                continue
            for i, w in enumerate(l):
                place = 0 if i == 0 else 2 if i == len(l) - 1 else 1
                joint[0][place, w[0]] += 1
                joint[1][place, w[-1]] += 1
    out = []
    for j in joint:
        place, sym = Counter(), Counter()
        for (p, s), v in j.items():
            place[p] += v
            sym[s] += v
        out.append((entropy(place) + entropy(sym) - entropy(j)) / entropy(sym))
    return out


def pair_sets(paras):
    within, across = [], []
    for p in paras:
        for l in p:
            within += [(a[-1], b[0]) for a, b in zip(l, l[1:])]
        across += [(a[-1][-1], b[0][0]) for a, b in zip(p, p[1:])]
    return within, across


def excess(pairs, rng, shuffles):
    xs = [a for a, _ in pairs]
    ys = [b for _, b in pairs]
    tot = 0.0
    for _ in range(shuffles):
        rng.shuffle(ys)
        tot += mi(list(zip(xs, ys)))
    return mi(pairs) - tot / shuffles


def kept(within, across, seed, subs, shuffles):
    rng = random.Random(seed)
    a = excess(across, rng, shuffles)
    w = sum(excess(rng.sample(within, len(across)), rng, shuffles) for _ in range(subs)) / subs
    return a / w


def kept_seeded(within, across):
    """The reviewed code's own seeds: one subsample (seed 1), shuffle seeds 0 to 4."""
    def ex(pairs):
        xs = [a for a, _ in pairs]
        base = 0.0
        for s in range(5):
            ys = [b for _, b in pairs]
            random.Random(s).shuffle(ys)
            base += mi(list(zip(xs, ys)))
        return mi(pairs) - base / 5
    return ex(across) / ex(random.Random(1).sample(within, len(across)))


def words_of(line):
    return re.findall(r"[^\W\d_]+", line.lower().replace("’", " ").replace("'", " "))


def hymns():
    t = HYMNS.read_text(encoding="latin-1")
    t = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?i)<br\s*/?>", "\n", t)))
    return [w for w in map(words_of, t.splitlines()) if 2 <= len(w) <= 10]


def voynich(delete_braces):
    lang, pages = {}, {}
    for raw in ZL.read_text(encoding="utf-8").splitlines():
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", "" if delete_braces else r"\1", t).replace(",", ".")
        w = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w:
            pages.setdefault(m[1], []).append(w)
    out = {k: [p for f, p in pages.items() if lang.get(f) == k] for k in "AB"}
    return out


def near(pages):
    n = 0
    for p in pages:
        s = [set(l) for l in p if len(l) >= 3]
        n += sum(len(a & b) / len(a | b) >= 0.5 for i, a in enumerate(s) for b in s[i + 1:])
    return n


def refrain(pages, seed):
    rng = random.Random(seed)
    real = near(pages)
    out = []
    for _ in range(DRAWS):
        sh = []
        for p in pages:
            ws = [w for l in p for w in l]
            rng.shuffle(ws)
            it = iter(ws)
            sh.append([[next(it) for _ in l] for l in p])
        out.append(near(sh))
    mean = sum(out) / DRAWS
    hits = sum(x >= real for x in out)
    return dict(real=real, mean=mean, sd=statistics.stdev(out),
                ratio=real / mean if mean else math.inf, hits=hits, p=(1 + hits) / (DRAWS + 1),
                pages=len(pages), lines=sum(map(len, pages)),
                counted_lines=sum(len(l) >= 3 for p in pages for l in p))


def compute():
    res = {}
    m = macer()
    for name, paras in (("verse", m), ("cuts", cut([w for p in m for l in p for w in l]))):
        within, across = pair_sets(paras)
        first, last = edge_info(paras)
        runs = [kept(within, across, SEED + 1 + i, SUBS, SHUF) for i in range(SEEDS)]
        small = [kept(within, across, SEED + 1001 + i, 1, 5) for i in range(SEEDS)]
        res[name] = dict(lines=sum(map(len, paras)), words=sum(len(l) for p in paras for l in p),
                         notices=len(paras), first=100 * first, last=100 * last, pairs=len(across),
                         kept=100 * kept(within, across, SEED, SUBS, SHUF),
                         kept_sd=100 * statistics.stdev(runs),
                         kept_sd_target_config=100 * statistics.stdev(small),
                         kept_code_seeds=100 * kept_seeded(within, across))
    h = hymns()
    res["hymn_lines"] = len(h)
    texts = {"hymns": [h[i:i + 30] for i in range(0, len(h), 30)]}
    for label, dele in (("", True), (" committed", False)):
        v = voynich(dele)
        texts["A" + label], texts["B" + label] = v["A"], v["B"]
    for name, pages in texts.items():
        res[name] = refrain(pages, SEED)
        s = refrain(pages, 0)
        res[name]["code_seed"] = {k: s[k] for k in ("real", "mean", "ratio", "p")}
    return res


def checks(res):
    rows = []

    def add(name, target, own, tol, ok, deciding="yes"):
        rows.append([name, target, own, tol, deciding, "n/a" if ok is None else "pass" if ok else "FAIL"])

    def exact(name, target, own, digits):
        add(name, f"{target:.{digits}f}", f"{own:.{digits}f}", "exact",
            f"{target:.{digits}f}" == f"{own:.{digits}f}")

    def within(name, target, own, tol, digits):
        add(name, f"{target:.{digits}f}", f"{own:.4f}", f"{tol:.4f}", abs(target - own) <= tol + 1e-12)

    for src, names in (("t117_122.md T118", ("verse", "cuts")), ("F115", ("verse", "cuts"))):
        for name in names:
            r = res[name]
            tfirst, tlast, tkept = {"verse": (1.2, 1.1, -1), "cuts": (0.1, 0.1, 126)}[name]
            if src != "F115":
                exact(f"{src} {name} lines", {"verse": 2269, "cuts": 1746}[name], r["lines"], 0)
                exact(f"{src} {name} across pairs", {"verse": 2192, "cuts": 1687}[name], r["pairs"], 0)
            exact(f"{src} {name} first info %", tfirst, r["first"], 1)
            exact(f"{src} {name} last info %", tlast, r["last"], 1)
            se = r["kept_sd"]
            tol = 4 * math.sqrt(se ** 2 * SUBS + se ** 2) + 0.5
            within(f"{src} {name} kept %", tkept, r["kept"], tol, 0)

    def shuffled(src, label, key, treal, tmean, tratio=None, tp=None, pdigits=3):
        r = res[key]
        exact(f"{src} {label} pairs", treal, r["real"], 0)
        se = r["sd"] / math.sqrt(DRAWS)
        within(f"{src} {label} shuffled", tmean, r["mean"], 4 * math.sqrt(2) * se + 0.05, 1)
        if tratio is not None:
            ser = r["ratio"] * se / r["mean"] if r["mean"] and r["real"] else 0.0
            set_ = tratio * se / r["mean"] if r["mean"] else 0.0
            tol = 4 * math.sqrt(ser ** 2 + set_ ** 2) + (0.5 if tratio == 13 else 0.005)
            within(f"{src} {label} ratio", tratio, r["ratio"], tol, 0 if tratio == 13 else 2)
        if tp is not None:
            ht = round(tp * (DRAWS + 1)) - 1
            if ht in (0, DRAWS) or r["hits"] in (0, DRAWS):
                pbar = (ht + r["hits"] + 1) / (2 * DRAWS + 2)
                se_t = se_o = math.sqrt(pbar * (1 - pbar) / DRAWS)
            else:
                se_t = math.sqrt(tp * (1 - tp) / DRAWS)
                se_o = math.sqrt(r["p"] * (1 - r["p"]) / DRAWS)
            tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.5 * 10 ** -pdigits
            within(f"{src} {label} p", tp, r["p"], tol, pdigits)

    s = "t117_122.md T121"
    shuffled(s, "hymns", "hymns", 22, 1.7, 13.17, 0.010)
    shuffled(s, "Voynich A", "A", 1, 0.5, 2.17, 0.327)
    shuffled(s, "Voynich B", "B", 0, 0.1, 0.00, 1.000)
    shuffled("F118", "hymns", "hymns", 22, 1.7, 13, 0.010)
    shuffled("F118", "Voynich A", "A", 1, 0.5, 2.17, 0.33, 2)
    shuffled("F118", "Voynich B", "B", 0, 0.1)

    v = res["verse"]
    add("T118 call", "verse-like",
        "verse-like" if v["last"] >= 1.0 and v["kept"] <= 50 else "not verse-like",
        "last >= 1.0% and kept <= 50%", v["last"] >= 1.0 and v["kept"] <= 50)
    h, a, b = res["hymns"], res["A"], res["B"]
    control = h["ratio"] >= 1.5 and h["p"] < 0.01
    add("T121 hymn control", "pass", "pass" if control else "fail", "ratio >= 1.5 and p < 0.01", control)
    like = any(x["ratio"] >= 1.5 and x["p"] < 0.01 for x in (a, b))
    refuted = a["ratio"] < 1.1 and b["ratio"] < 1.1
    call = "refrain-like" if like else "refuted" if refuted else "undecided"
    add("T121 call", "undecided", call, "fixed rule", call == "undecided")

    # committed reader, reported beside the logged-time reader
    for key, label, treal, tmean in (("A committed", "Voynich A", 1, 0.5), ("B committed", "Voynich B", 0, 0.1)):
        r = res[key]
        add(f"committed reader {label} pairs", treal, r["real"], "exact", r["real"] == treal, "no")
        add(f"committed reader {label} shuffled", tmean, f"{r['mean']:.4f}", "beside", None, "no")
        add(f"committed reader {label} p", "", f"{r['p']:.3f}", "beside", None, "no")
    return rows


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    res = compute()
    (out / "recount.json").write_text(json.dumps(res, indent=1) + "\n")
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "target", "recount", "tolerance", "deciding", "pass"])
        rows = checks(res)
        w.writerows(rows)
    bad = [r for r in rows if r[5] == "FAIL"]
    print(f"{len(rows)} rows, {sum(r[4] == 'yes' for r in rows)} deciding, {len(bad)} failing")
    for r in bad:
        print(",".join(map(str, r)))


if __name__ == "__main__":
    main()
