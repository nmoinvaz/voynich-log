"""T183 recount under the reviewed code's convention, with one-step variants."""
import argparse, collections, hashlib, math, os, random, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1406_recount import centred, js, ranks, write

TARGET = dict(pages=51, rho="+0.198", p="0.005", draws=200)
JUDGED = dict(loci="paragraph", braces="keep", distance="index", ties="ordinal", order="folio")


def pages(path, loci, braces, order):
    lang, section, text, seen = {}, {}, collections.defaultdict(list), []
    kind = r"P\w?" if loci == "paragraph" else r"\w+"
    with open(path, encoding="utf-8") as f:
        for raw in f:
            if h := re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw):
                variables = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
                seen.append(h[1])
                section[h[1]], lang[h[1]] = variables.get("I"), variables.get("L")
                continue
            m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?" + kind + r">\s*(.*)", raw.rstrip("\n"))
            if not m:
                continue
            t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
            if braces == "delete":
                t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
            else:
                t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
            text[m[1]] += [w for w in t.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
    kept = [p for p in seen if section[p] == "H" and lang[p] == "A" and len(text[p]) >= 80]
    if order == "folio":
        kept.sort(key=lambda p: (int(re.match(r"f(\d+)", p)[1]), p))
    return [(p, text[p]) for p in kept]


def unit(order_ranks):
    mean = sum(order_ranks) / len(order_ranks)
    r = [x - mean for x in order_ranks]
    norm = math.sqrt(sum(x * x for x in r))
    return [x / norm for x in r]


def ordinal(values, tiebreak=None):
    key = values.__getitem__ if tiebreak is None else lambda i: (values[i], tiebreak[i])
    out = [0] * len(values)
    for k, i in enumerate(sorted(range(len(values)), key=key)):
        out[i] = k
    return out


class Text:
    def __init__(self, path, o):
        self.kept = pages(path, o["loci"], o["braces"], o["order"])
        self.n = len(self.kept)
        counts = [collections.Counter(w) for _, w in self.kept]
        self.pairs = [(i, j) for i in range(self.n) for j in range(i + 1, self.n)]
        self.d = [js(counts[i], counts[j]) for i, j in self.pairs]
        self.rank = ordinal if o["ties"] == "ordinal" else ranks
        self.x = unit(self.rank(self.d))
        if o["distance"] == "folio":
            self.pos = [int(re.match(r"f(\d+)", p)[1]) for p, _ in self.kept]
        else:
            self.pos = list(range(self.n))

    def rho(self, place):
        y = unit(self.rank([abs(place[j] - place[i]) for i, j in self.pairs]))
        return math.fsum(a * b for a, b in zip(self.x, y))


def permutation(text, seed, draws=200):
    observed, rng, null = text.rho(text.pos), random.Random(seed), []
    for _ in range(draws):
        order = list(range(text.n))
        rng.shuffle(order)
        null.append(text.rho([text.pos[k] for k in order]))
    hits = sum(v >= observed - 1e-12 for v in null)
    return observed, hits, (hits + 1) / (draws + 1), max(null)


def measure(path, name, seed=1406, **change):
    text = Text(path, {**JUDGED, **change})
    observed, hits, p, top = permutation(text, seed)
    return dict(reading=name, seed=seed, pages=text.n, words=sum(len(w) for _, w in text.kept),
                rho=f"{observed:.6f}", hits=hits, p=f"{p:.6f}", null_max=f"{top:.6f}",
                drift=int(observed > 0.1 and p < 0.01)), text


def p_tolerance(p_t, p_own, hits_own, n_t=200, n_own=200):
    floor = 1 / (n_own + 1)
    hits_t = max(round(p_t * (n_t + 1) - 1), 0)
    if p_own <= floor or p_own >= 1 or p_t <= 1 / (n_t + 1) + 0.0005 or p_t >= 1:
        bar = (hits_t + hits_own + 1) / (n_t + n_own + 2)
        se_t, se_own = math.sqrt(bar * (1 - bar) / n_t), math.sqrt(bar * (1 - bar) / n_own)
    else:
        se_own = math.sqrt(p_own * (1 - p_own) / n_own)
        se_t = se_own * math.sqrt(n_own / n_t)
    return 4 * math.hypot(se_t, se_own) + 0.0005


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("out")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    with open(a.ivtff, "rb") as f:
        print("sha256", hashlib.sha256(f.read()).hexdigest())

    judged, text = measure(a.ivtff, "judged")
    readings = [judged]
    readings.append(measure(a.ivtff, "judged, code's seed", seed=6)[0])
    for name, change in [("all locus types", dict(loci="all")),
                         ("brace letters deleted", dict(braces="delete")),
                         ("folio-number distance", dict(distance="folio")),
                         ("average ranks for ties", dict(ties="average")),
                         ("file page order", dict(order="file"))]:
        readings.append(measure(a.ivtff, name, **change)[0])
    readings.append(measure(a.ivtff, "average ranks, folio-number distance",
                            ties="average", distance="folio")[0])
    write(os.path.join(a.out, "readings.csv"), readings)
    write(os.path.join(a.out, "pages.csv"), [dict(page=p, words=len(w)) for p, w in text.kept])

    # exploratory: how far the arbitrary order of tied distances can move rho
    rng, values = random.Random(1406), []
    distances = [j - i for i, j in text.pairs]
    for _ in range(200):
        tiebreak = list(range(len(distances)))
        rng.shuffle(tiebreak)
        y = unit(ordinal(distances, tiebreak))
        values.append(math.fsum(p * q for p, q in zip(text.x, y)))
    reverse = unit(ordinal(distances, [-i for i in range(len(distances))]))
    write(os.path.join(a.out, "exploratory_ties.csv"), [dict(
        orders=200, seed=1406, rho_min=f"{min(values):.6f}", rho_max=f"{max(values):.6f}",
        rho_mean=f"{sum(values) / len(values):.6f}",
        rho_reverse_pair_order=f"{math.fsum(p * q for p, q in zip(text.x, reverse)):.6f}")])

    rho, p = float(judged["rho"]), float(judged["p"])
    tol = p_tolerance(0.005, p, judged["hits"])
    rows = []

    def row(name, target, recount, tolerance, deciding, passed):
        rows.append(dict(name=name, T183=target, recount=recount, tolerance=tolerance,
                         deciding=deciding, **{"pass": passed}))

    for source, at in [("report", "results/t177_183.md:68"), ("F185", "findings.csv:186")]:
        row(f"{source} Voynich pages ({at})", 51, judged["pages"], "exact", "yes",
            "yes" if judged["pages"] == 51 else "no")
        row(f"{source} Voynich rho ({at})", "+0.198", f"{rho:+.3f}", "exact", "yes",
            "yes" if f"{rho:+.3f}" == "+0.198" else "no")
        row(f"{source} Voynich p ({at})", "0.005", f"{p:.3f}", f"{tol:.4f}", "yes",
            "yes" if abs(p - 0.005) <= tol else "no")
    row("call: rho > 0.1 and p < 0.01", "drift", "drift" if judged["drift"] else "no drift",
        "same call", "yes", "yes" if judged["drift"] else "no")
    row("task row: permutations of page order", 200, 200, "exact", "no", "yes")
    row("task row: word floor per page", 80, min(len(w) for _, w in text.kept), "floor holds", "no",
        "yes" if min(len(w) for _, w in text.kept) >= 80 else "no")
    for name, at, target in [("Latin pages", 66, "120"), ("Latin rho", 66, "+0.278"),
                             ("Latin p", 66, "0.005"), ("Naibbe pages", 67, "120"),
                             ("Naibbe rho", 67, "+0.006"), ("Naibbe p", 67, "0.413")]:
        row(f"{name} (results/t177_183.md:{at})", target, "", "out of scope", "no", "as printed")
    for name, target in [("Latin rho", "+0.278"), ("Latin p", "0.005"), ("Naibbe rho", "+0.006"),
                         ("Naibbe p", "0.41")]:
        row(f"F185 {name} (findings.csv:186)", target, "", "out of scope", "no", "as printed")
    by = {r["reading"]: r for r in readings}
    for name, key in [("rho with average ranks, not the code's ties", "average ranks for ties"),
                      ("rho with folio-number distance, not the code's", "folio-number distance"),
                      ("rho with brace letters deleted, not the loader T183 ran", "brace letters deleted")]:
        other = f"{float(by[key]['rho']):+.3f}"
        row(name, "+0.198", other, "exact", "no", "yes" if other == "+0.198" else "no")
    write(os.path.join(a.out, "checks.csv"), rows)
    for r in readings:
        print(r)
    print("p tolerance", f"{tol:.4f}")
