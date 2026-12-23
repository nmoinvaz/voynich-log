import argparse
import collections
import ctypes
import json
import math
import random
import re
import sys

UNITS = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CUTS = {"whole": (0, 0), "first": (1, 0), "last": (0, 1), "both": (1, 1), "first2": (2, 0)}
ARMS = ("all", "nocopy")
SECTIONS = ("A", "B")

# Defaults are the adopted reading. The other values of each key are the alternatives tested.
READING = {
    "unit": "eva",       # char
    "pages": "rv",       # all
    "gap": "split",      # join
    "tilde": "join",     # split
    "comma": "split",    # join
    "odd": "drop",       # break, strip
    "across": "line",    # paragraph
    "empty": "keep",     # drop
    "near": "one",       # equal, none
    "sample": "4000",    # any size, or all
    "draws": "10",
    "shuffles": "5",
    "scope": "sample",   # page, line, section
    "ratio": "sums",     # mean
}


def below_normal():
    if sys.platform == "win32":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def lines(path, opt):
    """(section, page, paragraph, file line, words) for each kept line; None marks a break."""
    section = {}
    out = []
    para = 0
    page_seen = None
    for number, raw in enumerate(open(path, encoding="utf-8"), 1):
        head = re.match(r"<(f[^.>]+)>\s.*\$L=([AB])", raw)
        if head:
            section[head.group(1)] = head.group(2)
            continue
        m = re.match(r"<(f[^.>]+)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw.rstrip("\n"))
        if not m:
            continue
        page, marker, text = m.groups()
        if page not in section:
            continue
        if opt["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        text = text.replace("<->", "." if opt["gap"] == "split" else "")
        text = text.replace("<~>", "." if opt["tilde"] == "split" else "")
        start = "<%>" in text or marker == "@"
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
        text = text.replace(",", "." if opt["comma"] == "split" else "")
        words = []
        for w in text.split("."):
            if re.fullmatch(r"[a-z]+", w):
                words.append(w)
            elif w and opt["odd"] == "break":
                words.append(None)
            elif w and opt["odd"] == "strip" and re.sub(r"[^a-z]", "", w):
                words.append(re.sub(r"[^a-z]", "", w))
        if not any(words):
            continue
        if start or page != page_seen:
            para += 1
        page_seen = page
        out.append((section[page], page, para, number, words))
    return out


def units(word, opt):
    return tuple(UNITS.findall(word)) if opt["unit"] == "eva" else tuple(word)


def near(a, b):
    """Edit distance at most 1."""
    if a == b:
        return True
    la, lb = len(a), len(b)
    if abs(la - lb) > 1:
        return False
    if la > lb:
        a, b, la, lb = b, a, lb, la
    i = 0
    while i < la and a[i] == b[i]:
        i += 1
    return a[i + (la == lb):] == b[i + 1:]


class Section:
    def __init__(self, rows, opt):
        self.opt = opt
        types = {}
        self.words = []
        self.place = []
        pairs = []
        prev = None
        para_seen = None
        for line_no, (_, page, para, number, words) in enumerate(rows):
            if opt["across"] == "line" or para != para_seen:
                prev = None
            para_seen = para
            for w in words:
                if w is None:
                    prev = None
                    continue
                i = len(self.words)
                self.words.append(types.setdefault(units(w, opt), len(types)))
                self.place.append((page, line_no))
                if prev is not None:
                    pairs.append((prev, i, number))
                prev = i
        self.types = list(types)
        removed = {"one": lambda a, b: near(self.types[a], self.types[b]),
                   "equal": lambda a, b: a == b,
                   "none": lambda a, b: False}[opt["near"]]
        self.pairs = {"all": [(i, j) for i, j, _ in pairs],
                      "nocopy": [(i, j) for i, j, _ in pairs
                                 if not removed(self.words[i], self.words[j])]}
        self.pair_lines = {a: [] for a in ARMS}
        self.pair_lines["all"] = [n for _, _, n in pairs]
        self.pair_lines["nocopy"] = [n for i, j, n in pairs
                                     if not removed(self.words[i], self.words[j])]
        self.forms = {}
        for name, (a, b) in CUTS.items():
            ids = {}
            table = []
            for u in self.types:
                v = u[a:len(u) - b] if len(u) >= a + b else ()
                if not v and opt["empty"] == "drop":
                    table.append(None)
                else:
                    table.append(ids.setdefault(v, len(ids)))
            self.forms[name] = table
        self.size = len(types) + 1


def joint(keys):
    """Sum of c log2 c over the pair counts."""
    log2 = math.log2
    return math.fsum(c * log2(c) for c in collections.Counter(keys).values() if c > 1)


def excess(sec, sample, rng_for, scope_key=None):
    """MI minus mean MI over shuffles of the second words, for every cut.

    The marginals do not change under the shuffle, so only the joint counts differ."""
    shuffles = int(sec.opt["shuffles"])
    orders = []
    for s in range(shuffles):
        rng = rng_for(s)
        order = list(range(len(sample)))
        if scope_key is None:
            rng.shuffle(order)
        else:
            pools = collections.OrderedDict()
            for k, (_, j) in enumerate(sample):
                pools.setdefault(scope_key(sec.place[j]), []).append(k)
            for pool in pools.values():
                vals = pool[:]
                rng.shuffle(vals)
                for k, v in zip(pool, vals):
                    order[k] = v
        orders.append(order)
    out = {}
    words, size = sec.words, sec.size
    for name, table in sec.forms.items():
        left = [table[words[i]] for i, _ in sample]
        right = [table[words[j]] for _, j in sample]
        if sec.opt["empty"] == "drop":
            keep = [k for k in range(len(sample)) if left[k] is not None and right[k] is not None]
            lf = [left[k] for k in keep]
            rf = [right[k] for k in keep]
            n = len(keep)
            base = 0.0
            for s in range(shuffles):
                st = rf[:]
                rng_for(s).shuffle(st)
                base += joint(a * size + b for a, b in zip(lf, st))
            out[name] = (joint(a * size + b for a, b in zip(lf, rf)) - base / shuffles) / n
            continue
        hi = [a * size for a in left]
        base = math.fsum(joint([hi[k] + right[o] for k, o in enumerate(order)])
                         for order in orders)
        out[name] = (joint([a + b for a, b in zip(hi, right)]) - base / shuffles) / len(sample)
    return out


def procedure(sec, arm, sample_rng, rng_for):
    """One run of the measure: the excess of every cut on each subsample."""
    pairs = sec.pairs[arm]
    opt = sec.opt
    scope = {"sample": None, "page": lambda p: p[0], "line": lambda p: p[1],
             "section": lambda p: None}[opt["scope"]]
    if opt["sample"] == "all":
        return [excess(sec, pairs, rng_for, scope)]
    n = min(int(opt["sample"]), len(pairs))
    return [excess(sec, sample_rng.sample(pairs, n), rng_for, scope)
            for _ in range(int(opt["draws"]))]


def values(subsamples, ratio="sums"):
    out = {"whole.excess": math.fsum(s["whole"] for s in subsamples) / len(subsamples)}
    for name in CUTS:
        if name == "whole":
            continue
        if ratio == "sums":
            out[name + ".ratio"] = (math.fsum(s[name] for s in subsamples)
                                    / math.fsum(s["whole"] for s in subsamples))
        else:
            out[name + ".ratio"] = (math.fsum(s[name] / s["whole"] for s in subsamples)
                                    / len(subsamples))
    out["margin"] = out["both.ratio"] - out["first.ratio"]
    return out


def fixed_seeds(sec, arm):
    """The procedure with sample seed 2 and shuffle seeds 0..shuffles-1."""
    return values(procedure(sec, arm, random.Random(2), random.Random), sec.opt["ratio"])


def own_draws(sec, arm, label, reps):
    pooled = []
    per = []
    for r in range(reps):
        rng = random.Random(f"t1323:{label}:{r}")
        subs = procedure(sec, arm, rng, lambda s, rng=rng: random.Random(rng.getrandbits(64)))
        pooled += subs
        per.append(values(subs, sec.opt["ratio"]))
    total = values(pooled, sec.opt["ratio"])
    out = {}
    for key, value in total.items():
        xs = [p[key] for p in per]
        mean = math.fsum(xs) / len(xs)
        se = math.sqrt(math.fsum((x - mean) ** 2 for x in xs) / (len(xs) - 1))
        out[key] = {"value": value, "se": se, "min": min(xs), "max": max(xs)}
        if key == "margin":
            out[key]["under_0.3"] = sum(x < 0.3 for x in xs)
    return out


def load(path, opt):
    rows = lines(path, opt)
    return {s: Section([r for r in rows if r[0] == s], opt) for s in SECTIONS}


def counts(sec):
    return {"words": len(sec.words), "types": len(sec.types),
            "pages": len({p for p, _ in sec.place}), "lines": len({n for _, n in sec.place}),
            "pairs.all": len(sec.pairs["all"]), "pairs.nocopy": len(sec.pairs["nocopy"])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("out")
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    args = ap.parse_args()
    below_normal()
    opt = dict(READING, **dict(s.split("=", 1) for s in args.set))
    result = {"reading": opt, "reps": args.reps, "sections": {}}
    for name, sec in load(args.ivtff, opt).items():
        entry = result["sections"][name] = {"counts": counts(sec), "fixed": {}, "drawn": {}}
        print(name, entry["counts"], flush=True)
        for arm in ARMS:
            entry["fixed"][arm] = fixed_seeds(sec, arm)
            entry["drawn"][arm] = own_draws(sec, arm, f"{name}:{arm}", args.reps)
            for key, v in entry["drawn"][arm].items():
                print(f"  {arm:6} {key:13} fixed {entry['fixed'][arm][key]:.4f}"
                      f"  drawn {v['value']:.4f} se {v['se']:.4f}", flush=True)
    with open(args.out, "w", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")


if __name__ == "__main__":
    main()
