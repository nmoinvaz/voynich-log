"""T1208: recount of T621's line-end forms. Stdlib only.
Usage: python3 -I -B t1208_recount.py DATA_DIR OUT_DIR [--reps N]"""
import collections, json, math, os, random, re, sys

GLYPH = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|[a-z]")
WORD = re.compile(r"(?:[a-z]|@\d+;)+")
RARE = ("@175;", "@243;")
POS = ("inner", "line", "gap")


def low_priority():
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def read_lines(path):
    """Paragraph lines of A and B pages: (file line number, page, ends paragraph, segments)."""
    out, lang, page = [], {}, None
    for no, raw in enumerate(open(path, encoding="utf-8"), 1):
        head = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(2))
            lang[head.group(1)] = m.group(1) if m else None
            continue
        m = re.match(r"<(f\w+)\.\w+,[^>;]{1}(\w)\w*(?:;\w)?>\s*(.*)", raw.rstrip("\n"))
        if not m or m.group(2) != "P":
            continue
        page, text = m.group(1), m.group(3)
        if not re.fullmatch(r"f\d+[rv]\d?", page) or lang.get(page) not in ("A", "B"):
            continue
        ends = "<$>" in text
        text = re.sub(r"<![^>]*>", "", text)
        text = re.sub(r"<%>|<\$>|<@H=\w+>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = text.replace("{", "").replace("}", "").replace("<~>", ".")
        segs = [[w for w in re.split(r"[.,\s]+", s) if w] for s in text.split("<->")]
        out.append((no, page, ends, segs))
    return out


def tokens(lines):
    """Every word with its position, before the word filter."""
    for no, page, ends, segs in lines:
        words = []
        for i, seg in enumerate(segs):
            for j, w in enumerate(seg):
                gap = j == len(seg) - 1 and any(segs[i + 1:])
                words.append((w, "gap" if gap else "inner"))
        for n, (w, pos) in enumerate(words):
            if n == len(words) - 1:
                pos = "parend" if ends else "line"
            yield no, page, w, pos


def samples(lines):
    finals, plumes = [], []
    for no, page, w, pos in tokens(lines):
        if pos == "parend" or not WORD.fullmatch(w):
            continue
        g = GLYPH.findall(w)
        if len(g) < 2:
            continue
        finals.append(("".join(g[:-1]), g[-1], pos, no))
        plain = "".join("ch" if x == "sh" else x for x in g)
        slot = 0
        for x in g:
            if x in ("ch", "sh"):
                plumes.append(((plain, slot), x, pos, no))
                slot += 1
    return finals, plumes


def audit(lines):
    rows = []
    for no, page, w, pos in tokens(lines):
        if any(r in w for r in RARE):
            rows.append((page, w, "in" if pos == "inner" else pos,
                         "yes" if WORD.fullmatch(w) and len(GLYPH.findall(w)) > 1 else "no", no))
    return rows


class Test:
    """One glyph of one sample: observed counts, exact permutation moments, draws."""

    def __init__(self, items, glyph):
        heads = collections.defaultdict(lambda: [[], 0])
        self.n = collections.Counter()
        self.obs = collections.Counter()
        for head, g, pos, _ in items:
            heads[head][0].append(pos)
            self.n[pos] += 1
            if g == glyph:
                heads[head][1] += 1
                self.obs[pos] += 1
        self.mean = collections.Counter()
        self.var = collections.Counter()
        self.fixed = collections.Counter()
        self.mixed = []
        for labels, k in heads.values():
            n = len(labels)
            if not k:
                continue
            for p in ("line", "gap"):
                share = labels.count(p) / n
                self.mean[p] += k * share
                if n > 1:
                    self.var[p] += k * share * (1 - share) * (n - k) / (n - 1)
            if k == n or labels.count(labels[0]) == n:
                for p in ("line", "gap"):
                    self.fixed[p] += labels.count(p) * k / n
            else:
                self.mixed.append((labels, k))

    def total(self):
        return sum(self.obs.values())

    def draws(self, rng, count=500):
        out = {"line": [], "gap": []}
        for _ in range(count):
            line, gap = self.fixed["line"], self.fixed["gap"]
            for labels, k in self.mixed:
                if 2 * k <= len(labels):
                    got = rng.sample(labels, k)
                    line += got.count("line")
                    gap += got.count("gap")
                else:
                    got = rng.sample(labels, len(labels) - k)
                    line += labels.count("line") - got.count("line")
                    gap += labels.count("gap") - got.count("gap")
            out["line"].append(line)
            out["gap"].append(gap)
        return out

    def share(self, p):
        return (self.obs[p] - self.mean[p]) / self.n[p]

    def exact_z(self, p):
        return (self.obs[p] - self.mean[p]) / math.sqrt(self.var[p]) if self.var[p] > 0 else None


def mean_sd(xs):
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def z_of(obs, draws):
    m, s = mean_sd(draws)
    return (obs - m) / s if s > 0 else None


def shuffle_within(items, rng):
    by = collections.defaultdict(list)
    for i, it in enumerate(items):
        by[it[0]].append(i)
    out = list(items)
    for idx in by.values():
        pos = [items[i][2] for i in idx]
        rng.shuffle(pos)
        for i, p in zip(idx, pos):
            out[i] = (items[i][0], items[i][1], p, items[i][3])
    return out


def plant_finals(items, rng):
    line = [i for i, it in enumerate(items) if it[2] == "line"]
    k = round(0.1 * len(line))
    chosen = rng.sample(line, 2 * k)
    out = list(items)
    for n, i in enumerate(chosen):
        out[i] = (out[i][0], RARE[n >= k], out[i][2], out[i][3])
    return out


def plant_plumes(items):
    return [(h, "ch" if p == "line" and g == "sh" else g, p, n) for h, g, p, n in items]


TABLES = (("Finals shuffled", "finals", "shuffled", RARE),
          ("Finals planted", "finals", "planted", RARE),
          ("Plumes shuffled", "plumes", "shuffled", ("ch",)),
          ("Plumes planted", "plumes", "planted", ("ch",)),
          ("Manuscript finals", "finals", None, RARE + ("m",)),
          ("Manuscript plumes", "plumes", None, ("ch", "sh")))


def run(lines, reps):
    finals, plumes = samples(lines)
    base = {"finals": finals, "plumes": plumes}
    rows = []
    for title, kind, control, glyphs in TABLES:
        made = []
        for r in range(reps):
            items = base[kind]
            if control:
                rng = random.Random(f"t1208:{title}:data:{r}")
                items = shuffle_within(items, rng)
                if control == "planted":
                    items = plant_finals(items, rng) if kind == "finals" else plant_plumes(items)
            made.append(items)
        for glyph in glyphs:
            reps_rows = []
            test = None
            for r, items in enumerate(made):
                if control or test is None:
                    test = Test(items, glyph)
                d = test.draws(random.Random(f"t1208:{title}:{glyph}:{r}"))
                rec = {}
                for p in POS:
                    rec[p] = test.obs[p]
                for p in ("line", "gap"):
                    if test.total():
                        rec[p + "_share"] = test.share(p)
                        rec[p + "_share_drawn"] = (test.obs[p] - mean_sd(d[p])[0]) / test.n[p]
                        rec[p + "_z"] = z_of(test.obs[p], d[p])
                        rec[p + "_z_exact"] = test.exact_z(p)
                reps_rows.append(rec)
            row = {"table": title, "glyph": glyph, "n": dict(test.n)}
            for key in reps_rows[0]:
                xs = [x[key] for x in reps_rows]
                if None in xs:
                    row[key] = None
                    continue
                m, s = mean_sd(xs)
                row[key] = {"mean": m, "sd": s, "min": min(xs), "max": max(xs)}
            rows.append(row)
    aii = collections.Counter(pos for h, g, pos, _ in finals if g == "@175;" and h.endswith("aii"))
    return {"rows": rows, "aii": {p: aii[p] for p in POS}, "audit": audit(lines),
            "sizes": {k: len(v) for k, v in base.items()}}


def show(v, spec):
    return "-" if v is None else format(v["mean"] if isinstance(v, dict) else v, spec)


def report(res):
    out = ["# T1208 recount", "",
           "Counts are replicate means for the control tables. Share and z exact use the exact",
           "permutation moments; z is the mean of the replicates and SD its spread.", ""]
    title = None
    for r in res["rows"]:
        if r["table"] != title:
            title = r["table"]
            out += ["", f"## {title}", "",
                    "| Glyph | Inner | Line | Gap | Line share | z | SD | z exact | Gap share | z | SD | z exact |",
                    "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        cells = [r["glyph"]] + [show(r[p], ".10g") for p in POS]
        for p in ("line", "gap"):
            z = r.get(p + "_z")
            cells += [show(r.get(p + "_share"), "+.5f"), show(z, "+.3f"),
                      "-" if z is None else f"{z['sd']:.3f}", show(r.get(p + "_z_exact"), "+.3f")]
        out.append("| " + " | ".join(cells) + " |")
    out += ["", f"Final @175; after aii: {res['aii']}. Sample sizes: {res['sizes']}.", "",
            "| Page | Word | Position | Eligible | ZL3b line |", "|---|---|---|---|---:|"]
    out += ["| " + " | ".join(map(str, a)) + " |" for a in res["audit"]]
    return "\n".join(out) + "\n"


def save(res, out, name):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name + ".md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(res))
    with open(os.path.join(out, name + ".json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    low_priority()
    data, out = sys.argv[1], sys.argv[2]
    reps = int(sys.argv[sys.argv.index("--reps") + 1]) if "--reps" in sys.argv else 40
    save(run(read_lines(os.path.join(data, "ivtff", "ZL3b-n.txt")), reps), out, "recount")
