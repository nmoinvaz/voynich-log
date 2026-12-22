"""T609: T595's two scribes writing sheet by sheet from topical Latin. Plan: results/t609/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t609_topical.py REPO BIBLES WORK DL OUTDIR SLOTDL plan|t554 L|pair L ARM...|score ARM...|repro"""
import html, json, os, random, re, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

RES = HERE.parent / "results"
SEEDS, BAR, MIN_CHAPTER = range(1030, 1035), .985, 3000


class Feed(list):
    """Plaintext pieces; counts how far the scribe read."""
    used = 0

    def __getitem__(self, i):
        if isinstance(i, int): self.used = max(self.used, i + 1)
        return super().__getitem__(i)


class Chapters(list):
    """Control (d): each leaf reads its sheet's chapter from the start."""
    def __init__(self, chapters):
        super().__init__(u for c in chapters for u in c)
        self.chapters, self.leaf, self.at, self.last = chapters, None, {}, None
        self.used, self.rereads = 0, 0

    def __getitem__(self, i):
        if not isinstance(i, int): return super().__getitem__(i)
        if self.last is None or self.last[:2] != (i, self.leaf):
            chapter, n = self.chapters[self.leaf[0]], self.at.get(self.leaf, 0)
            self.at[self.leaf] = n + 1; self.rereads += n > 0 and n % len(chapter) == 0
            self.last = i, self.leaf, chapter[n % len(chapter)]
            self.used = max(self.used, i + 1)
        return self.last[2]


class Skeleton(list):
    """Page skeletons in writing order; taking one says which leaf is under the pen."""
    def __init__(self, pages, feed, leaves):
        super().__init__(pages); self.feed, self.leaves = feed, leaves

    def __iter__(self):
        for page, leaf in zip(list.__iter__(self), self.leaves):
            self.feed.leaf = leaf; yield page


def pieces(N, words):
    """The first 56,000 cleaned letters cut as t461 cuts them."""
    s = N.cipher.clean_line(" ".join(words))[:N.LETTERS]
    letters = len(s.replace(" ", ""))
    random.seed(N.SEED)
    return N.cipher.respace_plaintext(s), letters


def chapters(N, bibles):
    raw = (bibles / "Latin.xml").read_text(encoding="utf-8")
    text = {}
    for key, seg in re.findall(r"<seg id=['\"](b\.\w+\.\d+)\.\d+['\"][^>]*>(.*?)</seg>", raw, flags=re.S):
        text.setdefault(key, []).append(html.unescape(seg))
    random.seed(N.SEED)
    out = []
    for verses in text.values():
        s = N.cipher.clean_line(" ".join(verses))
        if len(s.replace(" ", "")) >= MIN_CHAPTER: out.append(N.cipher.respace_plaintext(s))
    return out


def exemplar(arm, N, U):
    """(pieces, letters available) for an arm; Apicius starts again when it runs out."""
    dl = Path(sys.argv[4]).resolve()
    if arm == "latin": return list(U.UNITS["Latin"]), N.LETTERS
    import t449_formula_copy as T449
    if arm == "apicius":
        units, letters = pieces(N, T449.apicius(dl))
        return units * (1 if letters >= N.LETTERS else 2), letters
    words = T449.pliny_books(dl, 20, 27)
    assert words[:3] == ["subtype", "book", "n"]
    return pieces(N, words[3:])


def make_plan(out):
    import t554_sheet_revisions as V
    V.setup()
    sheets = sorted({V.sheet_of(p) for L in "AB" for p in V.PAGES[L]})
    res = {"sheets": len(sheets)}
    for L in "AB":
        leaf = [(sheets.index(V.sheet_of(p)), int(V.W303["info"][V.key_of(p)]["F"] not in "abcdef")) for p in V.PAGES[L]]
        res[L] = {"leaf": leaf, "order": {s: V.plan("sheet", L, s)[0] for s in SEEDS}}
    (out / "plan.json").write_text(json.dumps(res) + "\n")


def t554(out, L):
    import t554_sheet_revisions as V
    V.setup()
    (out / "t554").mkdir(exist_ok=True)
    runs = {}
    for seed in SEEDS:
        T, info = V.generate("sheet", L, seed)
        stem = out / "t554" / f"{L}_seed{seed}"
        Path(f"{stem}.lines.jsonl").write_text(V.C.F.dump(T)); Path(f"{stem}.layout.json").write_text(V.S22.layout(T))
        runs[seed] = info
        (out / f"runs_t554_{L}.json").write_text(json.dumps(runs, indent=1) + "\n")
        print("t554", L, seed, info["recovered"], flush=True)


def repro(out):
    """After control 1 failed: does T554's code still give its registered seed 740 texts?"""
    import t554_sheet_revisions as V
    V.setup()
    res = {}
    for L in "AB":
        T = V.generate("sheet", L, 740)[0]
        res[L] = [V.C.F.dump(T) == (RES / f"t554/{L}_seed740.lines.jsonl").read_text(),
                  V.S22.layout(T) == (RES / f"t554/{L}_seed740.layout.json").read_text()]
    (out / "repro.json").write_text(json.dumps(res) + "\n")
    print(res)


def pair(out, L, arms):
    import t595_two_scribes as T95
    (out / "pair").mkdir(exist_ok=True)
    make, V, dump, layout = {"A": T95.desk_a, "B": T95.desk_b}[L](out / "pair")
    import t461_naibbe_state as N
    import t512_revised_tables as M
    import t489_fusion
    U = M.U
    assert t489_fusion.U is U
    plan = json.loads((out / "plan.json").read_text())
    ref_arm, ref_seed, ref = T95.CONTROL[L]
    pages, quires, latin = list(U.SK[L]), list(M.QUIRES[L]), U.UNITS["Latin"]
    assert len(pages) == len(plan[L]["leaf"])

    def check():
        T, recovered, extra = make(ref_arm, ref_seed)
        x = {"reference": ref, "identical": [dump(T) == (RES / f"{ref}.lines.jsonl").read_text(),
                                             layout(T) == (RES / f"{ref}.layout.json").read_text()], "recovered": recovered, **extra}
        x["pass"] = all(x["identical"]) and T95.sound(x)
        (out / f"control_{L}.json").write_text(json.dumps(x, indent=1) + "\n")
        print(L, "wrapper control", x["identical"], recovered, x["pass"], flush=True)
        if not x["pass"]: sys.exit("control-failed")

    def write(arm, seed, order, feed):
        skel = [pages[i] for i in order]
        U.SK[L] = Skeleton(skel, feed, [tuple(plan[L]["leaf"][i]) for i in order])
        M.QUIRES[L], U.UNITS["Latin"] = [quires[i] for i in order], feed
        try: T, recovered, extra = make(L, seed)
        finally: U.SK[L], M.QUIRES[L], U.UNITS["Latin"] = pages, quires, latin
        bound = [None] * len(T)
        for page, i in zip(T, order): bound[i] = page
        return bound, recovered, extra

    # the wrapper with binding order and the Bible must give the registered text
    U.SK[L] = Skeleton(pages, Feed(latin), [tuple(x) for x in plan[L]["leaf"]]); U.UNITS["Latin"] = Feed(latin)
    check()
    U.SK[L], U.UNITS["Latin"] = pages, latin

    voy = V.voynich(L)
    for arm in arms:
        (out / arm).mkdir(exist_ok=True)
        if arm == "chapter":
            chs = chapters(N, Path(sys.argv[2]).resolve())
            assert len(chs) >= plan["sheets"]
        else: units, letters = exemplar(arm, N, U)
        runs = {}
        for seed in SEEDS:
            feed = Chapters(chs[:plan["sheets"]]) if arm == "chapter" else Feed(units)
            try: T, recovered, extra = write(arm, seed, plan[L]["order"][str(seed)], feed)
            except (RuntimeError, ValueError) as e: runs[seed] = {"undecodable": str(e)}
            else:
                stem = out / arm / f"{L}_seed{seed}"
                Path(f"{stem}.lines.jsonl").write_text(dump(T)); Path(f"{stem}.layout.json").write_text(layout(T))
                x = V.measure(T, L)
                read = sum(map(len, list.__getitem__(feed, slice(0, feed.used))))
                use = {"pieces": feed.used, "letters": read}
                if arm == "chapter": use = {"pieces": feed.used, "leaf rereads": feed.rereads}
                elif arm == "apicius": use["letters repeated"] = max(0, read - letters)
                runs[seed] = {**x, "misses": V.T448.misses(x["t448"], voy["t448"]), "recovered": recovered, **extra, "used": use}
            (out / f"runs_{arm}_{L}.json").write_text(json.dumps(runs, indent=1) + "\n")
            x = runs[seed]
            print(arm, L, seed, x.get("undecodable") or (round(x["recovered"], 4), round(x["gates"]["edge"], 3),
                  round(x["t448"]["types"]), x["used"], x["misses"]), flush=True)


def score(out, arms):
    import t554_sheet_revisions as V
    V.setup()
    path = out / "score.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    res["voynich"] = V.sheet_stats({L: V.U.V[L] for L in "AB"})
    print("Voynich", f"{res['voynich']['partner']:+.2f} {res['voynich']['slope']:+.3f}", flush=True)
    for arm in arms:
        for s in SEEDS:
            stems = {L: out / arm / f"{L}_seed{s}" for L in "AB"}
            x = res[f"{arm}|{s}"] = V.sheet_stats({L: V.read(p) for L, p in stems.items()})
            print(arm, s, f"partner {x['partner']:+.2f} slope {x['slope']:+.3f}", flush=True)
            path.write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, stage, rest = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8:]
    out.mkdir(parents=True, exist_ok=True)
    if stage == "plan": make_plan(out)
    elif stage == "repro": repro(out)
    elif stage == "t554": t554(out, rest[0])
    elif stage == "pair": pair(out, rest[0], rest[1:])
    else: score(out, rest)
