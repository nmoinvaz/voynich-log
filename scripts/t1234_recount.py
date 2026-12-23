"""Recount T624: A and B rankings of herbal cores one glyph apart. Usage: DL OUT"""
import ctypes
import json
import math
import os
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction

READINGS = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
DRAWS = 4999
COMPOSITE = re.compile(r"cth|ckh|cph|cfh|ch|sh|[^\s]")
# conventions of the blind pass, and those of the reviewed loader where T624's plan is silent
BLIND = {"glyph": "composite", "comma": "split", "nonaz": "drop",
         "tilde": "split", "space": "split", "bracket": "colon", "pages": "any"}
JUDGED = {**BLIND, "tilde": "join", "space": "keep", "bracket": "all", "pages": "rv"}
FLIPS = {"glyph": "letter", "comma": "join", "nonaz": "keep",
         "tilde": "split", "space": "split", "bracket": "colon", "pages": "any"}


def lower_priority():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def words_of(text, opt):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".")
    text = text.replace("<~>", "." if opt["tilde"] == "split" else "")
    text = re.sub(r"<.*?>", "", text)
    rest = r":[^\]]*" if opt["bracket"] == "colon" else r"(?::[^\]]*)?"
    text = re.sub(r"\[([^:\]]*)" + rest + r"\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = text.replace(",", "." if opt["comma"] == "split" else "")
    for w in re.split(r"[.\s]+" if opt["space"] == "split" else r"\.", text):
        if w and (opt["nonaz"] == "keep" or re.fullmatch(r"[a-z]+", w)):
            yield w


def herbal_words(path, opt):
    """Yield (language, word) for paragraph words on herbal A and B pages."""
    lang = None
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.rstrip("\r\n")
            if line.startswith("#") or not line.strip():
                continue
            head = re.match(r"<(f[^.>]+)>\s*(.*)", line)
            if head:
                if opt["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", head.group(1)):
                    lang = None
                    continue
                var = dict(re.findall(r"\$(\w)=(\w+)", head.group(2)))
                lang = var.get("L") if var.get("I") == "H" and var.get("L") in ("A", "B") else None
                continue
            locus = re.match(r"<f[^.>]+\.[^,>]+,.(.)[^>]*>\s*(.*)", line)
            if locus and lang and locus.group(1) == "P":
                for w in words_of(locus.group(2), opt):
                    yield lang, w


def glyphs(word, opt):
    return tuple(COMPOSITE.findall(word)) if opt["glyph"] == "composite" else tuple(word)


def cores_of(words, opt):
    """{core: (a, b)} for cores of at least 2 glyphs seen at least 3 times."""
    counts = defaultdict(lambda: [0, 0])
    for lang, w in words:
        core = glyphs(w, opt)[1:-1]
        if len(core) >= 2:
            counts[core][lang == "B"] += 1
    return {c: tuple(n) for c, n in sorted(counts.items()) if sum(n) >= 3}


def one_edit(x, y):
    if len(x) == len(y):
        return sum(a != b for a, b in zip(x, y)) == 1
    if abs(len(x) - len(y)) != 1:
        return False
    short, long = sorted((x, y), key=len)
    return any(long[:i] + long[i + 1:] == short for i in range(len(long)))


def pairs_of(cores):
    """Index pairs at edit distance 1, found by brute force."""
    keys = list(cores)
    return [(i, j) for i in range(len(keys)) for j in range(i + 1, len(keys))
            if one_edit(keys[i], keys[j])]


def reverses(p, q):
    return (p[0] - q[0]) * (p[1] - q[1]) < 0


def tied(p, q):
    return p[0] == q[0] or p[1] == q[1]


def groups_of(cores):
    groups = defaultdict(list)
    for i, (core, (a, b)) in enumerate(cores.items()):
        groups[len(core), (a + b).bit_length() - 1].append(i)
    return [groups[k] for k in sorted(groups)]


def draws(values, edges, groups, seed, n=DRAWS):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        lab = list(values)
        for g in groups:
            moved = [values[i] for i in g]
            rng.shuffle(moved)
            for i, v in zip(g, moved):
                lab[i] = v
        out.append(sum(reverses(lab[i], lab[j]) for i, j in edges))
    return out


def exact_null(values, edges, groups):
    """Expected reversal share under the within-group shuffle."""
    where = {i: k for k, g in enumerate(groups) for i in g}
    bags = [Counter(values[i] for i in g) for g in groups]
    cache = {}
    total = Fraction(0)
    for i, j in edges:
        key = tuple(sorted((where[i], where[j])))
        if key not in cache:
            g, h = key
            hits = sum(m * (k - (g == h and p == q)) * reverses(p, q)
                       for p, m in bags[g].items() for q, k in bags[h].items())
            size, other = len(groups[g]), len(groups[h]) - (g == h)
            cache[key] = Fraction(hits, size * other)
        total += cache[key]
    return total / len(edges)


def summarize(obs, null, edges):
    n = len(null)
    share = [x / edges for x in null]
    mean = sum(share) / n
    sd = math.sqrt(sum((s - mean) ** 2 for s in share) / (n - 1))
    out = {"null_mean": mean, "null_sd": sd, "tol_null_mean": 3 * sd / math.sqrt(n)}
    for name, k in (("upper_p", sum(x >= obs for x in null)), ("lower_p", sum(x <= obs for x in null))):
        p = (k + 1) / (n + 1)
        out[name], out["tol_" + name] = p, 3 * math.sqrt(p * (1 - p) / n)
    out["draws_min"], out["draws_max"] = min(null), max(null)
    return out


def measure(path, opt, seeds=(624,)):
    cores = cores_of(herbal_words(path, opt), opt)
    values = list(cores.values())
    edges = pairs_of(cores)
    groups = groups_of(cores)
    obs = sum(reverses(values[i], values[j]) for i, j in edges)
    res = {"cores": len(cores), "pairs": len(edges),
           "ties": sum(tied(values[i], values[j]) for i, j in edges),
           "reversals": obs, "share": obs / len(edges)}
    if seeds:
        res.update(summarize(obs, draws(values, edges, groups, seeds[0]), len(edges)))
        exact = exact_null(values, edges, groups)
        res["exact_null_mean"] = float(exact)
        res["exact_null_fraction"] = f"{exact.numerator}/{exact.denominator}"
        res["other_seeds"] = [
            {"seed": s, **summarize(obs, draws(values, edges, groups, s), len(edges))}
            for s in seeds[1:]]
    return res, cores


def fixture():
    """Known answer: substitution, insertion, a tie, a two-edit pair, a short and a rare core."""
    spec = {"da": (3, 1), "do": (1, 3), "dal": (2, 1), "kee": (0, 3), "d": (4, 4), "dar": (1, 1)}
    words = [(lang, "y" + c + "y") for c, n in spec.items() for lang, k in zip("AB", n) for _ in range(k)]
    cores = cores_of(words, JUDGED)
    values, keys = list(cores.values()), ["".join(c) for c in cores]
    got = {(keys[i], keys[j]): (reverses(values[i], values[j]), tied(values[i], values[j]))
           for i, j in pairs_of(cores)}
    assert keys == ["da", "dal", "do", "kee"], keys
    assert got == {("da", "dal"): (False, True), ("da", "do"): (True, False)}, got


def write_cores(path, cores):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("core,a,b\n")
        fh.writelines(f"{' '.join(c)},{a},{b}\n" for c, (a, b) in cores.items())


def main():
    dl, out = sys.argv[1:]
    lower_priority()
    fixture()
    os.makedirs(out, exist_ok=True)
    paths = {name: os.path.join(dl, "ivtff", f) for name, f in READINGS.items()}
    result = {"judged_options": JUDGED, "blind_options": BLIND, "judged": {}, "blind": {}, "flips": {}}
    for name, path in paths.items():
        res, cores = measure(path, JUDGED, seeds=(624,) + tuple(range(1, 11)))
        result["judged"][name] = res
        write_cores(os.path.join(out, f"{name.lower()}_cores.csv"), cores)
        res, blind = measure(path, BLIND)
        res.pop("other_seeds")
        res["blind_cores_changed"] = {" ".join(c): n for c, n in blind.items() if cores.get(c) != n}
        res["judged_cores_changed"] = {" ".join(c): n for c, n in cores.items() if blind.get(c) != n}
        result["blind"][name] = res
    for key, val in FLIPS.items():
        flip = result["flips"][f"{key}={val}"] = {}
        for name, path in paths.items():
            res = measure(path, {**JUDGED, key: val})[0]
            res.pop("other_seeds")
            flip[name] = res
    with open(os.path.join(out, "counts.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1)
        fh.write("\n")


if __name__ == "__main__":
    main()
