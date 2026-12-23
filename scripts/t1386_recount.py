import argparse, csv, math, os, random, re, sys

DIST = range(1, 21)
DRAWS = 20
SEED = 1386
BENCH = re.compile(r"cth|ckh|cph|cfh|ch|sh|.")


def load(path, braces):
    pages, lang, page = {}, {}, None
    for line in open(path, encoding="latin-1"):
        if line.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s+<!(.*)>", line)
        if head:
            page = head.group(1)
            found = re.search(r"\$L=(\w)", head.group(2))
            lang[page] = found.group(1) if found else None
            pages[page] = []
            continue
        locus = re.match(r"<(f\w+)\.[^>]*>\s+(.*)", line)
        if not locus:
            continue
        text = re.sub(r"<[-~]>", ".", locus.group(2).rstrip())
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if braces == "delete":
            text = re.sub(r"\{[^}]*\}", "", text)
        text = re.sub(r"[{}']", "", text)
        pages[locus.group(1)] += [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]
    return {l: [pages[p] for p in pages if lang[p] == l] for l in "AB"}


def near(a, b):
    if a == b:
        return True
    if len(a) > len(b):
        a, b = b, a
    if len(b) - len(a) > 1:
        return False
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:]
    return a[i:] == b[i + 1:]


def shares(pages, cache):
    hits, total = [0] * 21, [0] * 21
    for words in pages:
        for d in DIST:
            for a, b in zip(words, words[d:]):
                key = (a, b)
                if key not in cache:
                    cache[key] = near(a, b)
                hits[d] += cache[key]
            total[d] += max(0, len(words) - d)
    return [hits[d] / total[d] if d else 0 for d in range(21)]


def statistics(observed, draws):
    out = {}
    for d in DIST:
        out[d] = observed[d] / (sum(x[d] for x in draws) / len(draws)) - 1
    out["m13"] = sum(out[d] for d in (1, 2, 3)) / 3
    out["m1020"] = sum(out[d] for d in range(10, 21)) / 11
    out["ratio"] = out["m13"] / out["m1020"] if out["m1020"] > 0 else math.inf
    return out


def measure(pages):
    pages = [[tuple(BENCH.findall(w)) for w in page] for page in pages]
    cache, rng = {}, random.Random(SEED)
    observed = shares(pages, cache)
    draws = []
    for _ in range(DRAWS):
        draws.append(shares([rng.sample(p, len(p)) for p in pages], cache))
    full = statistics(observed, draws)
    jack = [statistics(observed, draws[:i] + draws[i + 1:]) for i in range(DRAWS)]
    se = {}
    for k in full:
        values = [j[k] for j in jack]
        if all(map(math.isfinite, values)):
            mean = sum(values) / DRAWS
            se[k] = math.sqrt((DRAWS - 1) / DRAWS * sum((v - mean) ** 2 for v in values))
        else:
            se[k] = math.nan
    words = sum(map(len, pages))
    return full, se, observed, len(pages), words


# (name, language, statistic, printed value, half the last printed digit)
def targets():
    table = {"A": (33, 17, 11, 20, 4, -3), "B": (22, 31, 22, 13, 22, 9)}
    f175 = {"A": (33, 17, 11, 4, -3), "B": (22, 31, 22, 22, 9)}
    full = {
        "A": (0.20200524768672956, -0.0010878957839755314, [
            0.3258196721311475, 0.16632443531827512, 0.11387163561076608, 0.2472932005197055,
            0.1994949494949496, 0.188183807439825, 0.12182296231375989, 0.1075544174135723,
            0.06285464862505474, 0.04241071428571419, 0.009874326750448637, 0.04119511090991401,
            0.0009182736455464191, 0.048158640226628746, -0.04728464419475642, 0.029055690072639084,
            -0.020124580737901243, -0.01492537313432829, -0.06988436400201126, -0.03136064744562472]),
        "B": (0.24958928673510417, 0.11557600071347308, [
            0.21739130434782616, 0.3109323237103643, 0.22044423214712205, 0.2585274053163962,
            0.1331146004218422, 0.192418426103647, 0.14993954050785985, 0.153938520653218,
            0.1458834857968223, 0.21615087040618963, 0.17005267118133927, 0.12071063519104408,
            0.05529498889163165, 0.12512363996043518, 0.10388015717092336, 0.06112469437652801,
            0.08582089552238825, 0.12750128270908156, 0.11417125688532814, 0.09150491555331475])}
    for l in "AB":
        for d, v in zip((1, 2, 3, 5, 10, 20), table[l]):
            yield f"report table {l} d={d}", l, d, v / 100, 0.005
        for d, v in zip((1, 2, 3, 10, 20), f175[l]):
            yield f"F175 {l} d={d}", l, d, v / 100, 0.005
        m13, m1020, each = full[l]
        yield f"report dictionary {l} mean 1-3", l, "m13", m13, 0.0
        yield f"report dictionary {l} mean 10-20", l, "m1020", m1020, 0.0
        for d, v in zip(DIST, each):
            yield f"report dictionary {l} d={d}", l, d, v, 0.0
    yield "report table A ratio", "A", "ratio", math.inf, 0.05
    yield "report table B ratio", "B", "ratio", 2.2, 0.05
    yield "F175 B ratio", "B", "ratio", 2.2, 0.05


def call(s):
    return s["m13"] >= 2 * s["m1020"] and s["m13"] > 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("out")
    ap.add_argument("--braces", choices=("keep", "delete"), default="keep")
    args = ap.parse_args()
    texts = load(args.ivtff, args.braces)
    got = {l: measure(texts[l]) for l in "AB"}
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "values.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["language", "statistic", "value", "se", "observed_share"])
        for l in "AB":
            full, se, observed, npages, words = got[l]
            w.writerow([l, "pages", npages, "", ""])
            w.writerow([l, "words", words, "", ""])
            for k, v in full.items():
                w.writerow([l, k, repr(v), repr(se[k]), repr(observed[k]) if k in DIST else ""])
    failed = []
    with open(os.path.join(args.out, "checks.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T173", "recount", "tolerance", "deciding", "pass"])
        for name, l, k, target, half in targets():
            full, se = got[l][0], got[l][1]
            if math.isinf(target):
                value, tol = full["m1020"], 4 * math.sqrt(2) * se["m1020"]
                ok = value <= tol
                shown = f"{'inf' if math.isinf(full[k]) else repr(full[k])} (mean 10-20 {value!r})"
            else:
                value, tol = full[k], 4 * math.sqrt(2) * se[k] + half
                ok = abs(value - target) <= tol
                shown = repr(value)
            w.writerow([name, target, shown, repr(tol), "yes", "yes" if ok else "no"])
            if not ok:
                failed.append(name)
        for l in "AB":
            ok = call(got[l][0])
            w.writerow([f"call: copy-like decay in {l}", True, ok, "", "yes" if l == "A" else "no",
                        "yes" if ok else "no"])
            if not ok:
                failed.append(f"call {l}")
    print("failed:", len(failed), failed)


if __name__ == "__main__":
    main()
