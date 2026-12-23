import argparse
import collections
import ctypes
import json
import math
import random
import re
import sys

UNITS = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CUTS = {
    "whole": (0, 0),
    "first": (1, 0),
    "last": (0, 1),
    "both": (1, 1),
    "first2": (2, 0),
}


def below_normal():
    if sys.platform == "win32":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def lines(path, opt):
    """(section, page, locus, words) for each kept line."""
    section = {}
    out = []
    for raw in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f[^.>]+)>\s*<!(.*)>", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(2))
            section[head.group(1)] = m.group(1) if m else None
            continue
        m = re.match(r"<(f[^.>]+)\.(\w+),(.)(.)([^>]*)>\s*(.*)", raw.rstrip("\n"))
        if not m:
            continue
        page, num, _, kind, _, text = m.groups()
        if kind != "P" or section.get(page) not in ("A", "B"):
            continue
        if opt.get("pages") == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        text = re.sub(r"<!.*?>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        gap = " " if opt.get("gap", "split") == "split" else ""
        text = re.sub(r"<[-~]>", gap, text)
        text = re.sub(r"<[^>]*>", "", text)
        text = text.replace("{", "").replace("}", "")
        if opt.get("comma") == "join":
            text = text.replace(",", "")
        words = [w for w in re.split(r"[.,\s]+", text) if w]
        if opt.get("odd", "drop") == "drop":
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        elif opt.get("odd") == "break":
            words = [w if re.fullmatch(r"[a-z]+", w) else None for w in words]
        elif opt.get("odd") == "strip":
            words = [re.sub(r"[^a-z]", "", w) for w in words]
            words = [w for w in words if w]
        out.append((section[page], page, num, words))
    return out


def units(word, opt):
    return tuple(UNITS.findall(word)) if opt.get("unit", "eva") == "eva" else tuple(word)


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
    """Words of one section as ids, with the pair positions and the shuffle pools."""

    def __init__(self, rows, opt):
        types = {}
        self.words = []
        self.pairs = []
        pools = collections.OrderedDict()
        for _, page, _, words in rows:
            prev = None
            for w in words:
                if w is None:
                    prev = None
                    continue
                u = units(w, opt)
                i = len(self.words)
                self.words.append(types.setdefault(u, len(types)))
                key = {"page": page, "section": "", "line": (page, len(pools))}
                if opt.get("shuffle", "page") != "line":
                    pools.setdefault(key[opt.get("shuffle", "page")], []).append(i)
                if prev is not None:
                    self.pairs.append((prev, i))
                prev = i
            if opt.get("across") != "lines":
                prev = None
            if opt.get("shuffle") == "line":
                n = sum(w is not None for w in words)
                pools[len(pools)] = list(range(len(self.words) - n, len(self.words)))
        self.pools = list(pools.values())
        self.types = list(types)
        self.forms = {}
        for name, (a, b) in CUTS.items():
            ids = {}
            table = []
            for u in self.types:
                v = u[a:len(u) - b] if len(u) >= a + b else ()
                if not v and opt.get("empty", "keep") != "keep":
                    table.append(None)
                    continue
                table.append(ids.setdefault(v, len(ids)))
            self.forms[name] = table
        self.near = {}

    def is_near(self, i, j):
        key = (i, j)
        v = self.near.get(key)
        if v is None:
            v = self.near[key] = near(self.types[i], self.types[j])
        return v

    def shuffled(self, rng):
        out = self.words[:]
        for pool in self.pools:
            vals = [self.words[i] for i in pool]
            rng.shuffle(vals)
            for i, v in zip(pool, vals):
                out[i] = v
        return out


def mi(pairs):
    n = len(pairs)
    if not n:
        return 0.0
    joint = collections.Counter(pairs)
    left = collections.Counter(p[0] for p in pairs)
    right = collections.Counter(p[1] for p in pairs)
    log2 = math.log2
    return (math.fsum(c * log2(c) for c in joint.values())
            - math.fsum(c * log2(c) for c in left.values())
            - math.fsum(c * log2(c) for c in right.values())) / n + log2(n)


def measure(sec, words):
    """MI and pair count of every cut, with and without near-copy pairs."""
    pairs = [(words[i], words[j]) for i, j in sec.pairs]
    arms = {"all": pairs, "nocopy": [p for p in pairs if not sec.is_near(*p)]}
    out = {}
    for arm, kept in arms.items():
        for name, table in sec.forms.items():
            mapped = [(table[a], table[b]) for a, b in kept]
            mapped = [p for p in mapped if None not in p]
            out[arm, name] = (mi(mapped), len(mapped))
    return out


def run(sec, seed, blocks, size):
    real = measure(sec, sec.words)
    rng = random.Random(seed)
    draws = [[] for _ in range(blocks)]
    for block in draws:
        for _ in range(size):
            block.append({k: v[0] for k, v in measure(sec, sec.shuffled(rng)).items()})
    return real, draws


def stats(real, draws):
    """Pooled value and block SE of each excess and ratio."""
    flat = [d for block in draws for d in block]
    out = {}
    for arm, name in real:
        def excess(ds, cut):
            return real[arm, cut][0] - math.fsum(d[arm, cut] for d in ds) / len(ds)

        for stat in ("excess", "ratio"):
            def value(ds):
                e = excess(ds, name)
                return e if stat == "excess" else e / excess(ds, "whole")

            per = [value(b) for b in draws]
            mean = math.fsum(per) / len(per)
            se = math.sqrt(math.fsum((x - mean) ** 2 for x in per) / (len(per) - 1))
            out[f"{arm}.{name}.{stat}"] = {"value": value(flat), "se": se,
                                           "min": min(per), "max": max(per)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ivtff")
    ap.add_argument("out")
    ap.add_argument("--blocks", type=int, default=100)
    ap.add_argument("--size", type=int, default=20)
    ap.add_argument("--seed", type=int, default=1323)
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    args = ap.parse_args()
    below_normal()
    opt = dict(s.split("=", 1) for s in args.set)
    rows = lines(args.ivtff, opt)
    result = {"options": opt, "blocks": args.blocks, "size": args.size, "seed": args.seed,
              "sections": {}}
    for name in "AB":
        kept = [r for r in rows if r[0] == name]
        sec = Section(kept, opt)
        real, draws = run(sec, f"{args.seed}:{name}", args.blocks, args.size)
        result["sections"][name] = {
            "pages": len({r[1] for r in kept}),
            "lines": len(kept),
            "words": len(sec.words),
            "types": len(sec.types),
            "pairs": {f"{a}.{c}": v[1] for (a, c), v in real.items()},
            "mi_real": {f"{a}.{c}": v[0] for (a, c), v in real.items()},
            "stats": stats(real, draws),
        }
    with open(args.out, "w", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")
    for name, s in result["sections"].items():
        print(name, "words", s["words"], "pairs", s["pairs"]["all.whole"],
              "nocopy", s["pairs"]["nocopy.whole"])
        for arm in ("all", "nocopy"):
            st = s["stats"]
            print(f"  {arm:6} whole {st[arm + '.whole.excess']['value']:.4f}", end="")
            for cut in ("first", "last", "both", "first2"):
                v = st[f"{arm}.{cut}.ratio"]
                print(f"  {cut} {v['value']:.3f}+-{v['se']:.3f}", end="")
            print()


if __name__ == "__main__":
    main()
