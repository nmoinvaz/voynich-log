import importlib.util, math, os, random, re, statistics, sys

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("blind", os.path.join(here, "t1416_recount.py"))
blind = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind)


def load(delete_braces):
    lines, lang = {"A": [], "B": []}, {}
    for row in open(blind.DATA, encoding="utf-8"):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", row)
        if head:
            lang[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", row)
        if not locus or locus[1] not in lang:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[2]).replace("<->", ".")
        if delete_braces:
            text = re.sub(r"<[^>]*>|\{[^}]*\}", "", text)
        else:
            text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
        words = [w for w in text.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            lines[lang[locus[1]]].append(words)
    return lines


def units(word):
    return len(re.findall(r"cth|ckh|cph|cfh|ch|sh|[a-z]", word))


def near(a, b):
    key = ("eva", a, b)
    if key not in blind.CACHE:
        blind.CACHE[key] = blind.distance(a, b) <= 2
    return blind.CACHE[key]


def corr(lines, skip):
    xs, ys = [], []
    for line in lines:
        for a, b in zip(line, line[1:]):
            if skip and near(a, b):
                continue
            xs.append(units(a))
            ys.append(units(b))
    return statistics.correlation(xs, ys)


def measure(lines, draws, code_seeds=False):
    rng = random.Random(1416)
    out = {"lines": len(lines), "words": sum(map(len, lines)), "raw": corr(lines, False)}
    for name, skip in (("excess", False), ("near", True)):
        if name == "excess" or not code_seeds:
            rng = random.Random(1416)
        null = []
        for i in range(draws):
            if code_seeds:
                shuffled = [random.Random(i * 31 + j).sample(l, len(l)) for j, l in enumerate(lines)]
            else:
                shuffled = [rng.sample(l, len(l)) for l in lines]
            null.append(corr(shuffled, skip))
        out[name] = corr(lines, skip) - statistics.fmean(null)
        out["se_" + name] = statistics.stdev(null) / math.sqrt(draws)
    return out


def main(folder):
    old, new = load(True), load(False)
    judged = {x: measure(old[x], 20) for x in "AB"}
    committed = {x: measure(new[x], 20) for x in "AB"}
    seeds = {x: measure(old[x], 20, True) for x in "AB"}
    seeds_new = {x: measure(new[x], 20, True) for x in "AB"}
    wide = {x: measure(old[x], 1000) for x in "AB"}

    rows = ["name,target,recount,tolerance,deciding,pass,committed_loader"]

    def add(name, target, own, tol, deciding, ok, other=""):
        rows.append(f"{name},{target},{own},{tol},{deciding},{ok},{other}")

    targets = {"raw": {"A": 0.112, "B": 0.139}, "excess": {"A": 0.054, "B": 0.082},
               "near": {"A": 0.048, "B": 0.073}}
    source = {"raw": "T079 report; T080 report; F076", "excess": "T080 report; F077",
              "near": "T080 report; F077"}
    for key, per in targets.items():
        for x, target in per.items():
            own = judged[x][key]
            if key == "raw":
                ok = f"{own:+.3f}" == f"{target:+.3f}"
                tol = "exact"
            else:
                bound = 4 * math.sqrt(2) * judged[x]["se_" + key] + 0.0005
                ok = abs(own - target) <= bound
                tol = f"{bound:.6f}"
            add(f"{key} {x} ({source[key]})", f"{target:+.3f}", f"{own:+.6f}", tol, "yes",
                "pass" if ok else "fail", f"{committed[x][key]:+.6f}")

    lo, hi, timm = -0.199, 0.074, -0.008
    for x in "AB":
        for label, values in (("language-like", lambda v: lo <= v <= hi),
                              ("generator-like", lambda v: abs(v - timm) <= 0.05 and not lo <= v <= hi)):
            own = values(judged[x]["raw"])
            add(f"T079 call {x} {label}", False, own, "same call", "yes",
                "pass" if own is False else "fail", values(committed[x]["raw"]))
    for x, target in (("A", False), ("B", True)):
        own = judged[x]["near"] >= 0.05
        add(f"T080 call {x} near excess >= 0.05", target, own, "same call", "yes",
            "pass" if own == target else "fail", committed[x]["near"] >= 0.05)

    for x, target in (("A", "about half"), ("B", "about half")):
        v = judged[x]
        share = 1 - v["excess"] / v["raw"]
        c = committed[x]
        add(f"F077 share of raw removed by shuffle {x}", target, f"{share:.3f}", "text", "no",
            "reported", f"{1 - c['excess'] / c['raw']:.3f}")
    for name, value in (("Latin raw", "-0.103"), ("Italian raw", "-0.199"), ("German raw", "-0.086"),
                        ("Finnish raw", "-0.016"), ("Vietnamese raw", "+0.074"), ("Timm raw", "-0.008"),
                        ("Timm excess", "-0.015"), ("Timm near", "-0.018"), ("Latin excess", "-0.084"),
                        ("Latin near", "-0.057"), ("Vietnamese excess", "+0.030"),
                        ("Vietnamese near", "+0.012")):
        add(name, value, "as printed", "out of scope", "no", "not checked")
    for key in ("raw", "excess", "near"):
        for x in "AB":
            own, other = seeds[x][key], seeds_new[x][key]
            add(f"diagnostic code seeds {key} {x}", f"{targets[key][x]:+.3f}", f"{own:+.6f}",
                "last digit", "no", "pass" if f"{own:+.3f}" == f"{targets[key][x]:+.3f}" else "fail",
                f"{other:+.6f}")
    with open(os.path.join(folder, "checks.csv"), "w") as f:
        f.write("\n".join(rows) + "\n")

    extra = ["loader,language,name,value"]
    for loader, block in (("delete_braces_20", judged), ("keep_braces_20", committed),
                          ("exploratory_delete_braces_1000", wide)):
        for x in "AB":
            for key, value in block[x].items():
                extra.append(f"{loader},{x},{key},{value if isinstance(value, int) else f'{value:.6f}'}")
    with open(os.path.join(folder, "values.csv"), "w") as f:
        f.write("\n".join(extra) + "\n")
    print("\n".join(rows))
    print("\n".join(extra))


if __name__ == "__main__":
    main(sys.argv[1])
