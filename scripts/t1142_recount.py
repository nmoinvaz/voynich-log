"""T1142: independent recount of T430's junction test, standard library only.

usage: t1142_recount.py DATA_DIR OUT_DIR [--runs N] [--reviewed] [--set key=value ...]

Without flags it runs the blind defaults of plan.md; --reviewed takes T430's conventions.
"""
import ctypes
import math
import operator
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

PERMS, PARTITIONS = 50, 1000
PEN = (["y l m", "n o s d", "r e a k t"],
       ["o ch sh d a y s cth ckh cph e", "k t p f", "q l r"])
STOLFI = (["o a y", "d l r s", "n m", "e", "k t"],
          ["o a y", "d l r s", "ch sh e", "k t p f", "cth ckh cph", "q"])
PARTITION_SETS = {name: tuple([c.split() for c in side] for side in spec)
                  for name, spec in (("pen", PEN), ("stolfi", STOLFI))}
EXIT = [g for c in PARTITION_SETS["pen"][0] for g in c]
ENTRY = [g for c in PARTITION_SETS["pen"][1] for g in c]
TRANSCRIPTIONS = (("ZL", "ZL3b-n.txt"), ("IT2a", "IT2a-n.txt"))
DEFAULTS = {
    "langs": "AB",          # AB | all
    "pages": "rv",          # rv | any
    "loci": "P",            # P | all
    "comma": "split",       # split | join
    "gap": "cut",           # cut | cross
    "unsure": "keep",       # keep | drop (words that hold '?')
    "stratum": "last",      # last | page
    "words": "any",         # any | az (drop other words, their neighbors pair) | cut (no pair)
    "tilde": "gap",         # gap | join (<~> removed like any tag)
    "pform": "plain",       # plain k/n | plus (k+1)/(n+1)
    "q995": "interp",       # interp | index (sorted[int(.995 n)])
}
REVIEWED = {"words": "az", "tilde": "join", "pform": "plus", "q995": "index"}


def parse(path, opt):
    """In-line junction pairs as (page, right word ends line, left glyph, right glyph)."""
    pairs, page, lang, lines = [], None, None, 0
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f\w+)>\s*(.*)$", raw)
        if head:
            page = head.group(1)
            found = re.search(r"\$L=(\w)", head.group(2))
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<(f\w+)\.[^,>]+,(.)(.)[^>]*>\s*(.*)$", raw)
        if not locus:
            continue
        if opt["loci"] == "P" and locus.group(3) != "P":
            continue
        if opt["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        if opt["langs"] == "AB" and lang not in ("A", "B"):
            continue
        lines += 1
        text = re.sub(r"<!.*?>", "", locus.group(4))
        gap = r"<->" if opt["tilde"] == "join" else r"<[-~]>"
        text = re.sub(gap, "|" if opt["gap"] == "cut" else ".", text)
        text = re.sub(r"<.*?>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}']" if opt["words"] == "any" else r"[{}]", "", text)
        if opt["comma"] == "join":
            text = text.replace(",", "")
        segments = []
        for part in text.split("|"):
            words = [w for w in re.split(r"[.,\s]+", part) if w]
            if opt["words"] == "az":
                words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
            if opt["words"] == "cut":
                words = [w if re.fullmatch(r"[a-z]+", w) else "" for w in words]
            if opt["unsure"] == "drop":
                words = [w for w in words if "?" not in w]
            segments.append([re.findall(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.", w) for w in words])
        total = sum(len(s) for s in segments)
        seen = 0
        for words in segments:
            for i in range(1, len(words)):
                if not (words[i - 1] and words[i]):
                    continue
                last = seen + i == total - 1 and opt["stratum"] == "last"
                pairs.append((page, last, words[i - 1][-1], words[i][0]))
            seen += len(words)
    assert lines and pairs, path
    return pairs


class Data:
    def __init__(self, pairs):
        kept = [p for p in pairs if p[2] in EXIT and p[3] in ENTRY]
        self.n = len(kept)
        self.left = [EXIT.index(p[2]) for p in kept]
        self.right = [ENTRY.index(p[3]) for p in kept]
        strata = {}
        for i, p in enumerate(kept):
            strata.setdefault(p[:2], []).append(i)
        self.strata = [s for s in strata.values() if len(s) > 1]
        self.strata_count = len(strata)

    def table(self, right):
        width = len(ENTRY)
        return Counter(a * width + b for a, b in zip(self.left, right))

    def permuted(self, rng):
        right = self.right[:]
        for members in self.strata:
            values = [right[i] for i in members]
            rng.shuffle(values)
            for i, v in zip(members, values):
                right[i] = v
        return self.table(right)


def mi(table, exit_class, entry_class, n):
    """Plug-in MI in nats of a sparse glyph table pooled into classes."""
    width = len(ENTRY)
    joint, rows, cols = {}, {}, {}
    for cell, count in table.items():
        a, b = divmod(cell, width)
        a, b = exit_class[a], entry_class[b]
        joint[a, b] = joint.get((a, b), 0) + count
        rows[a] = rows.get(a, 0) + count
        cols[b] = cols.get(b, 0) + count
    return sum(c / n * math.log(c * n / (rows[a] * cols[b])) for (a, b), c in joint.items())


def class_maps(partition):
    out = []
    for glyphs, classes in zip((EXIT, ENTRY), partition):
        label = {g: k for k, c in enumerate(classes) for g in c}
        out.append([label[g] for g in glyphs])
    return out


def random_partition(rng, sizes):
    labels = [k for k, size in enumerate(sizes) for _ in range(size)]
    rng.shuffle(labels)
    return labels


def quantile(ordered, q):
    pos = q * (len(ordered) - 1)
    low = int(pos)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (pos - low) * (ordered[high] - ordered[low])


class Excess:
    """Excess MI of any pooling of the glyph tables, all tables packed into one integer per cell.

    Permutation keeps both margins, so the margin terms cancel and only the joint cells differ.
    """

    def __init__(self, tables, n):
        self.n, self.fields = n, len(tables)
        packed = {}
        for t, table in enumerate(tables):
            for cell, count in table.items():
                packed[cell] = packed.get(cell, 0) + (count << (32 * t))
        self.cells = [divmod(cell, len(ENTRY)) + (v,) for cell, v in sorted(packed.items())]
        self.nlogn = [0.0] + [c * math.log(c) for c in range(1, n + 1)]

    def __call__(self, exit_class, entry_class):
        width = max(entry_class) + 1
        joint = [0] * ((max(exit_class) + 1) * width)
        for a, b, v in self.cells:
            joint[exit_class[a] * width + entry_class[b]] += v
        sums = [0.0] * self.fields
        for v in joint:
            fields = memoryview(v.to_bytes(4 * self.fields, sys.byteorder)).cast("I")
            sums = list(map(operator.add, sums, map(self.nlogn.__getitem__, fields)))
        if sys.byteorder == "big":
            sums.reverse()
        return (sums[0] - sum(sums[1:]) / (self.fields - 1)) / self.n


def one_run(data, name, run, opt):
    """One reseeded replicate at T430's draw counts."""
    rng = random.Random(f"t1142:{name}:{run}")
    observed = data.table(data.right)
    excess = Excess([observed] + [data.permuted(rng) for _ in range(PERMS)], data.n)
    identity = (list(range(len(EXIT))), list(range(len(ENTRY))))

    def measure(maps):
        value = mi(observed, *maps, data.n)
        gain = excess(*maps)
        return {"mi": value, "excess": gain, "null": value - gain}

    out = {"glyph": measure(identity)}
    glyph = out["glyph"]["excess"]
    for label, partition in PARTITION_SETS.items():
        part = measure(class_maps(partition))
        part["S"] = part["excess"] / glyph
        sizes = [[len(c) for c in side] for side in partition]
        draws = sorted(
            excess(random_partition(rng, sizes[0]), random_partition(rng, sizes[1])) / glyph
            for _ in range(PARTITIONS))
        extra = int(opt["pform"] == "plus")
        top = draws[int(.995 * PARTITIONS)] if opt["q995"] == "index" else quantile(draws, .995)
        part.update(p=(sum(s >= part["S"] for s in draws) + extra) / (PARTITIONS + extra),
                    median=quantile(draws, .5), q995=top)
        out[label] = part
    return out


def summarize(runs):
    """Central value and reseed SE of each quantity."""
    rows = []
    mean, sd = statistics.fmean, statistics.stdev
    glyph = [r["glyph"] for r in runs]
    observed = glyph[0]["mi"]
    null = mean(g["null"] for g in glyph)
    rows.append(("glyph", "mi", observed, 0.0))
    rows.append(("glyph", "null", null, sd(g["null"] for g in glyph)))
    rows.append(("glyph", "excess", observed - null, sd(g["excess"] for g in glyph)))
    for label in PARTITION_SETS:
        part = [r[label] for r in runs]
        pooled = (part[0]["mi"] - mean(x["null"] for x in part)) / (observed - null)
        rows.append((label, "S", pooled, sd(x["S"] for x in part)))
        for key in ("p", "median", "q995"):
            rows.append((label, key, mean(x[key] for x in part), sd(x[key] for x in part)))
    return rows


def lower_priority():
    if sys.platform == "win32":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        assert kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)


def main():
    lower_priority()
    args = sys.argv[1:]
    data_dir, out = Path(args[0]), Path(args[1])
    runs, opt = 40, dict(DEFAULTS)
    rest = args[2:]
    while rest:
        if rest[0] == "--reviewed":
            opt.update(REVIEWED)
            rest = rest[1:]
            continue
        flag, value, rest = rest[0], rest[1], rest[2:]
        if flag == "--runs":
            runs = int(value)
        else:
            assert flag == "--set", flag
            key, val = value.split("=")
            assert key in opt, key
            opt[key] = val
    out.mkdir(parents=True, exist_ok=True)
    counts = ["transcription,pairs_unfiltered,pairs,strata"]
    glyphs = ["transcription,side,glyph,count,in_classes"]
    values = ["transcription,partition,quantity,value,se"]
    for name, filename in TRANSCRIPTIONS:
        pairs = parse(data_dir / filename, opt)
        data = Data(pairs)
        counts.append(f"{name},{len(pairs)},{data.n},{data.strata_count}")
        for side, col, keep in (("exit", 2, EXIT), ("entry", 3, ENTRY)):
            for g, c in sorted(Counter(p[col] for p in pairs).items(), key=lambda x: (-x[1], x[0])):
                if c >= 20 or g in keep:
                    glyphs.append(f"{name},{side},{g},{c},{int(g in keep)}")
        if runs:
            results = [one_run(data, name, r, opt) for r in range(runs)]
            for label, key, value, se in summarize(results):
                values.append(f"{name},{label},{key},{value:.7f},{se:.7f}")
    for fname, rows in (("counts.csv", counts), ("glyphs.csv", glyphs), ("values.csv", values)):
        (out / fname).write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(counts))


if __name__ == "__main__":
    main()
