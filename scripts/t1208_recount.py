"""T1208: recount of T621's line-end forms. Stdlib only; imports nothing from the reviewed task.
Usage: python3 -I -B t1208_recount.py DATA_DIR OUT_DIR [--reps N] [--quick]"""
import collections, json, math, os, random, re, sys

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
WORD = re.compile(r"(?:[a-z]|@[0-9]{3};)+")
RARE = ("@175;", "@243;")
EDGES = ("line", "gap")
POS = ("inner", "line", "gap")
ALPHA = .5
NPERM = 500
# Reviewed conventions; the value in OTHER is my blind reading.
REVIEWED = {"line_word": "last kept", "gap_word": "carried", "tilde": "join", "excess": "model",
            "center": "draws", "sd": "population", "plant": "uniform", "heads": "inner only"}
OTHER = {"line_word": "last token", "gap_word": "adjacent", "tilde": "split", "excess": "share",
         "center": "exact", "sd": "sample", "plant": "exact tenth", "heads": "all"}


def low_priority():
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def read_lines(path, conv):
    """Paragraph lines of A and B pages: (file line, page, ends paragraph, [(word, gap before)])."""
    out, lang = [], {}
    for no, raw in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".GAP.")
        if conv["tilde"] == "split":
            text = text.replace("<~>", ".")
        ends = "<$>" in text
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
        words, gap = [], False
        for w in text.replace(",", ".").split("."):
            if w == "GAP":
                gap = True
            elif w:
                words.append((w, gap))
                gap = False
        out.append((no, m[1], ends, words))
    return out


def units(word):
    out = []
    for part in re.split(r"(@[0-9]{3};)", word):
        out.extend([part] if part.startswith("@") else GLYPH.findall(part))
    return out


def placed(lines, conv):
    """Every word with its position: inner, line, gap or parend."""
    for no, page, ends, words in lines:
        kept = [i for i, (w, _) in enumerate(words) if WORD.fullmatch(w)]
        if not kept:
            continue
        final = kept[-1] if conv["line_word"] == "last kept" else len(words) - 1
        for i, (w, _) in enumerate(words):
            if i == final:
                pos = "parend" if ends else "line"
            else:
                if conv["gap_word"] == "carried":
                    nxt = next((k for k in kept if k > i), None)
                    gap = nxt is not None and any(g for _, g in words[i + 1:nxt + 1])
                else:
                    gap = i + 1 < len(words) and words[i + 1][1]
                pos = "gap" if gap else "inner"
            yield no, page, w, pos


def samples(lines, conv):
    """Tokens (head, glyph, position, file line) for word ends and for plume slots."""
    finals, plumes = [], []
    for no, page, w, pos in placed(lines, conv):
        if pos == "parend" or not WORD.fullmatch(w):
            continue
        g = units(w)
        if len(g) < 2:
            continue
        finals.append((tuple(g[:-1]), g[-1], pos, no))
        plain = tuple("ch" if x == "sh" else x for x in g)
        slot = 0
        for x in g:
            if x in ("ch", "sh"):
                plumes.append(((plain, slot), x, pos, no))
                slot += 1
    return finals, plumes


def audit(lines, conv):
    rows = []
    for no, page, w, pos in placed(lines, conv):
        if any(r in w for r in RARE):
            g = units(w) if WORD.fullmatch(w) else []
            rows.append((page, w, "in" if pos == "inner" else "paragraph end" if pos == "parend" else pos,
                         "yes" if len(g) > 1 and pos != "parend" else "no", bool(g) and g[-1] in RARE, no))
    return rows


def by_head(items):
    by = collections.defaultdict(list)
    for i, t in enumerate(items):
        by[t[0]].append(i)
    return list(by.values())


def at_edges(labels, local):
    at = [labels[j] for j in local]
    return at.count("line"), at.count("gap")


class Test:
    """One glyph in one sample. The statistic at a line or gap position is
    const + sum over heads of (weights . positions of that glyph), divided by the token count."""

    def __init__(self, items, glyph, conv):
        size = len({t[1] for t in items})
        self.items, self.glyph = items, glyph
        self.count = collections.Counter(t[2] for t in items if t[1] == glyph)
        self.k = dict.fromkeys(EDGES, 0)
        self.const = dict.fromkeys(EDGES, 0.)
        self.heads = []
        for h, idx in enumerate(by_head(items)):
            labels = [items[i][2] for i in idx]
            local = [j for j, i in enumerate(idx) if items[i][1] == glyph]
            n, inner, size_t = {p: labels.count(p) for p in EDGES}, labels.count("inner"), len(labels)
            if conv["excess"] == "model":
                if not inner and conv["heads"] == "inner only":
                    continue
                d = inner + ALPHA * size
                w = {p: {q: (p == q) + n[p] / d for q in EDGES} for p in EDGES}
                c = {p: -n[p] * (len(local) + ALPHA) / d for p in EDGES}
            else:
                w = {p: {q: float(p == q) for q in EDGES} for p in EDGES}
                c = {p: -n[p] * len(local) / size_t for p in EDGES}
            for p in EDGES:
                self.k[p] += n[p]
                self.const[p] += c[p]
            if local:
                self.heads.append((labels, len(local), local, w, h))

    def value(self, p, held):
        """held: for each head with the glyph, how many of its copies sit at line and at gap."""
        v = self.const[p]
        for (_, _, _, w, _), (a, b) in zip(self.heads, held):
            v += a * w[p]["line"] + b * w[p]["gap"]
        return v

    def observed(self):
        held = [at_edges(labels, local) for labels, _, local, _, _ in self.heads]
        return {p: self.value(p, held) for p in EDGES}

    def moments(self):
        """Exact mean and variance of the statistic under permuting positions within heads."""
        mean = {p: self.const[p] for p in EDGES}
        var = dict.fromkeys(EDGES, 0.)
        for labels, k, _, w, _ in self.heads:
            n = len(labels)
            for p in EDGES:
                vals = [w[p].get(q, 0.) for q in labels]
                mu = sum(vals) / n
                mean[p] += k * mu
                if n > 1:
                    var[p] += k * (n - k) / (n - 1) * sum((v - mu) ** 2 for v in vals) / n
        return mean, var

    def sample(self, rng, count=NPERM):
        fixed, moving = {p: self.const[p] for p in EDGES}, []
        for labels, k, _, w, _ in self.heads:
            line, gap = labels.count("line"), labels.count("gap")
            n = len(labels)
            if k == n or line == n or gap == n or not (line or gap):
                a, b = line * k / n, gap * k / n
                for p in EDGES:
                    fixed[p] += a * w[p]["line"] + b * w[p]["gap"]
            else:
                flip = 2 * k > n
                moving.append((labels, n - k if flip else k, flip, line, gap, w["line"]["line"], w["line"]["gap"],
                               w["gap"]["line"], w["gap"]["gap"]))
        out = {p: [] for p in EDGES}
        for _ in range(count):
            x, y = fixed["line"], fixed["gap"]
            for labels, k, flip, line, gap, ll, lg, gl, gg in moving:
                got = rng.sample(labels, k)
                a, b = got.count("line"), got.count("gap")
                if flip:
                    a, b = line - a, gap - b
                x += a * ll + b * lg
                y += a * gl + b * gg
            out["line"].append(x)
            out["gap"].append(y)
        return out


def moments_of(xs, conv):
    m = math.fsum(xs) / len(xs)
    return m, math.sqrt(math.fsum((x - m) ** 2 for x in xs) / (len(xs) - (conv["sd"] == "sample")))


def score(test, draws, conv):
    """Centered share and z per edge, plus their exact-moment versions."""
    obs, (mean, var), rec = test.observed(), test.moments(), {p: test.count[p] for p in POS}
    for p in EDGES:
        if not sum(test.count.values()):
            continue
        k = max(test.k[p], 1)
        m, s = moments_of(draws[p], conv)
        rec[p + "_share"] = (obs[p] - (m if conv["center"] == "draws" else mean[p])) / k
        rec[p + "_share_exact"] = (obs[p] - mean[p]) / k
        rec[p + "_z"] = (obs[p] - m) / (s or 1e-9)
        rec[p + "_z_exact"] = (obs[p] - mean[p]) / math.sqrt(var[p]) if var[p] > 1e-18 else None
    return rec


def shuffled(items, groups, rng):
    out = list(items)
    for idx in groups:
        pos = [items[i][2] for i in idx]
        rng.shuffle(pos)
        for i, p in zip(idx, pos):
            out[i] = (items[i][0], items[i][1], p, items[i][3])
    return out


def replay_draws(items, tests, seed):
    """500 permutations in the reviewed draw order: every head, in first-seen order, per draw."""
    rng = random.Random(seed)
    base = [[items[i][2] for i in idx] for idx in by_head(items)]
    out = [{p: [] for p in EDGES} for _ in tests]
    for _ in range(NPERM):
        perm = []
        for labels in base:
            ps = labels[:]
            rng.shuffle(ps)
            perm.append(ps)
        for t, got in zip(tests, out):
            held = [at_edges(perm[h], local) for _, _, local, _, h in t.heads]
            for p in EDGES:
                got[p].append(t.value(p, held))
    return out


def plant(items, kind, rng, conv):
    out = list(items)
    line = [i for i, t in enumerate(items) if t[2] == "line"]
    new = {}
    if kind == "plumes":
        new = {i: "ch" for i in line}
    elif conv["plant"] == "uniform":
        for i in line:
            u = rng.random()
            if u < .2:
                new[i] = RARE[u >= .1]
    else:
        k = round(.1 * len(line))
        new = {i: RARE[n >= k] for n, i in enumerate(rng.sample(line, 2 * k))}
    for i, g in new.items():
        out[i] = (items[i][0], g, items[i][2], items[i][3])
    return out


TABLES = (("Finals shuffled", "finals", "shuffled", RARE, 6210),
          ("Finals planted", "finals", "planted", RARE, 6212),
          ("Plumes shuffled", "plumes", "shuffled", ("ch",), 6211),
          ("Plumes planted", "plumes", "planted", ("ch",), 6213),
          ("Manuscript finals", "finals", None, RARE + ("m",), 6214),
          ("Manuscript plumes", "plumes", None, ("ch", "sh"), 6215))


def reviewed_data(finals, plumes, conv):
    """One Random(621) for the base shuffles and plants, as the reviewed run."""
    rng, data = random.Random(621), {}
    for name, items in (("Finals", finals), ("Plumes", plumes)):
        base = shuffled(items, by_head(items), rng)
        data[name + " shuffled"] = base
        data[name + " planted"] = plant(base, name.lower(), rng, conv)
    data["Manuscript finals"], data["Manuscript plumes"] = finals, plumes
    return data


def replay(finals, plumes, conv):
    data = reviewed_data(finals, plumes, conv)
    rows = []
    for title, _, _, glyphs, seed in TABLES:
        tests = [Test(data[title], g, conv) for g in glyphs]
        draws = replay_draws(data[title], tests, seed)
        for g, t, d in zip(glyphs, tests, draws):
            rows.append(dict(score(t, d, conv), table=title, glyph=g, words=dict(t.k)))
    return rows


def replicates(finals, plumes, conv, reps):
    base = {"finals": finals, "plumes": plumes}
    rows = []
    for title, kind, control, glyphs, _ in TABLES:
        groups = by_head(base[kind])
        made = []
        for r in range(reps if control else 1):
            items = base[kind]
            if control:
                rng = random.Random(f"t1208:{title}:data:{r}")
                items = shuffled(items, groups, rng)
                if control == "planted":
                    items = plant(items, kind, rng, conv)
            made.append(items)
        for glyph in glyphs:
            got = []
            test = None
            for r in range(reps):
                if control or test is None:
                    test = Test(made[r if control else 0], glyph, conv)
                draws = test.sample(random.Random(f"t1208:{title}:{glyph}:{r}"))
                got.append(score(test, draws, conv))
            row = {"table": title, "glyph": glyph}
            for key in got[0]:
                xs = [g[key] for g in got]
                if None in xs:
                    row[key] = None
                    continue
                m = math.fsum(xs) / len(xs)
                sd = math.sqrt(math.fsum((x - m) ** 2 for x in xs) / max(len(xs) - 1, 1))
                row[key] = {"mean": m, "sd": sd, "min": min(xs), "max": max(xs)}
            rows.append(row)
            print(title, glyph, file=sys.stderr, flush=True)
    return rows


def run(path, conv, reps):
    lines = read_lines(path, conv)
    finals, plumes = samples(lines, conv)
    aii = collections.Counter(p for h, g, p, _ in finals if g == RARE[0] and h[-3:] == ("a", "i", "i"))
    res = {"conventions": conv, "replay": replay(finals, plumes, conv), "audit": audit(lines, conv),
           "aii": {p: aii[p] for p in POS}, "sizes": {"finals": len(finals), "plumes": len(plumes)}}
    if reps:
        res["replicates"] = replicates(finals, plumes, conv, reps)
    return res


def cell(v, spec):
    return "-" if v is None else format(v, spec)


def report(res):
    out = ["# T1208 recount, reviewed conventions", "",
           "## Replay of the reviewed seeds", "",
           "| Table | Glyph | Inner | Line | Gap | Line share | z | Exact share | Exact z | Gap share | z | Exact share | Exact z |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in res["replay"]:
        cells = [r["table"], r["glyph"]] + [str(r[p]) for p in POS]
        for p in EDGES:
            cells += [cell(r.get(p + "_share"), "+.5f"), cell(r.get(p + "_z"), "+.2f"),
                      cell(r.get(p + "_share_exact"), "+.5f"), cell(r.get(p + "_z_exact"), "+.2f")]
        out.append("| " + " | ".join(cells) + " |")
    if "replicates" in res:
        out += ["", "## My replicates (500 permutations each; mean and SD)", "",
                "| Table | Glyph | Line | Gap | Line share | SD | Line z | SD | Gap z | SD |",
                "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for r in res["replicates"]:
            cells = [r["table"], r["glyph"]] + [cell(r[p] and r[p]["mean"], ".1f") for p in EDGES]
            for key, spec in (("line_share", "+.5f"), ("line_z", "+.3f"), ("gap_z", "+.3f")):
                v = r.get(key)
                cells += ["-", "-"] if v is None else [format(v["mean"], spec), format(v["sd"], ".5f" if "share" in key else ".3f")]
            out.append("| " + " | ".join(cells) + " |")
    out += ["", f"Final @175; after aii: {res['aii']}. Sample sizes: {res['sizes']}.", "",
            "| Page | Word | Position | Eligible | Code is last | ZL3b line |", "|---|---|---|---|---|---:|"]
    out += ["| " + " | ".join(map(str, a)) + " |" for a in res["audit"]]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    low_priority()
    data, out = sys.argv[1], sys.argv[2]
    reps = int(sys.argv[sys.argv.index("--reps") + 1]) if "--reps" in sys.argv else 40
    path = os.path.join(data, "ivtff", "ZL3b-n.txt")
    res = run(path, REVIEWED, 0 if "--quick" in sys.argv else reps)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "recount.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write(report(res))
    with open(os.path.join(out, "recount.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
