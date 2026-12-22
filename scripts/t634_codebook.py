"""T634: T595's two scribes, sheet by sheet, copy a word's cipher from their codebook. Plan: results/t634/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t634_codebook.py REPO BIBLES WORK DL OUTDIR SLOTDL plan|poured|cell L M|voynich L|score"""
import collections, html, json, os, random, re, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t459_hands  # noqa: E402

ZL = Path(sys.argv[4]).resolve() / "ivtff/ZL3b-n.txt" if len(sys.argv) > 4 else None
if ZL is not None and not t459_hands.ZL.exists(): t459_hands.page_info.__defaults__ = (ZL,)

import t609_topical as A  # noqa: E402
import t617_spelling as T17  # noqa: E402

A.SEEDS = T17.SEEDS = SEEDS = range(1060, 1065)
MS = (0, .5, .9, 1)
ARMS = ("latin", "chapter")
STATE = {"book": None}


class WList(list):
    """Pieces cut in advance as T609 cuts them but word by word (the static stream), the words, and each word's cut."""
    def __init__(self, units=(), words=(), cuts=()):
        super().__init__(units); self.words, self.cuts = list(words), list(cuts)


def static_cut(N, words):
    random.seed(N.SEED)
    cuts = [N.cipher.respace_plaintext(w) for w in words]
    return WList([u for ps in cuts for u in ps], words, cuts)


def bible_words(N):
    """The first 56,000 letters of the Bible as cleaned words (T577's cut of the Bible)."""
    import vx
    words, n = [], 0
    for w in vx.bible("Latin"):
        t = N.cipher.clean_line(w)[:N.LETTERS - n]
        if not t: continue
        words.append(t); n += len(t)
        if n == N.LETTERS: break
    return words


def chapter_words(N, bibles):
    """Per eligible chapter (3,000 letters or more), its cleaned words, T609's chapters."""
    raw = (bibles / "Latin.xml").read_text(encoding="utf-8")
    text = {}
    for key, seg in re.findall(r"<seg id=['\"](b\.\w+\.\d+)\.\d+['\"][^>]*>(.*?)</seg>", raw, flags=re.S):
        text.setdefault(key, []).append(html.unescape(seg))
    out = []
    for verses in text.values():
        joined = " ".join(verses)
        if len(N.cipher.clean_line(joined).replace(" ", "")) >= A.MIN_CHAPTER:
            out.append([c for w in joined.split() if (c := N.cipher.clean_line(w))])
    return out


def chapters(N, bibles): return [static_cut(N, ws) for ws in chapter_words(N, bibles)]


def exemplar(arm, N, U):
    assert arm == "latin"
    return static_cut(N, bible_words(N)), N.LETTERS


class Stream:
    """The words one reader (the whole run, or one leaf) takes from the text, a word at a time; the book cuts each."""
    def __init__(self, text, N):
        self.text, self.N, self.p, self.queue = text, N, 0, collections.deque()

    def next(self, book):
        if not self.queue:
            i = self.p % len(self.text.words); self.p += 1
            w = self.text.words[i]
            ps, copy, enter = book.decide(w, self.text.cuts[i])
            self.queue.extend((w, k, len(ps), u, copy, enter) for k, u in enumerate(ps))
        return self.queue.popleft()


class WFeed(A.Feed):
    """T609's feed; when a codebook is open the pieces come from a stream cut word by word."""
    def __init__(self, units):
        super().__init__(units)
        self.text, self.stream, self.cur, self.at = units if hasattr(units, "cuts") else None, None, None, None

    def __getitem__(self, i):
        book = STATE["book"]
        if self.text is None or book is None or not isinstance(i, int): return super().__getitem__(i)
        if self.stream is None: self.stream = Stream(self.text, book.N)
        if i != self.at:
            assert i == (self.at + 1 if self.at is not None else 0)
            self.at, self.cur = i, self.stream.next(book)
        self.used = max(self.used, i + 1)
        return self.cur[3]


class WChapters(A.Chapters):
    """T609's same-chapter feed: each leaf reads its chapter from the start through its own stream."""
    def __init__(self, chapters):
        super().__init__(chapters)
        self.streams, self.cur = {}, None

    def __getitem__(self, i):
        book = STATE["book"]
        if book is None or not isinstance(i, int): return super().__getitem__(i)
        if self.last is None or self.last[:2] != (i, self.leaf):
            if self.leaf not in self.streams:
                self.streams[self.leaf] = Stream(self.chapters[self.leaf[0]], book.N)
            self.last = i, self.leaf, self.streams[self.leaf].next(book)
            self.used = max(self.used, i + 1)
            self.rereads = sum(s.p // len(s.text.words) for s in self.streams.values())
        self.cur = self.last[2]
        return self.cur[3]


class Book:
    """One scribe's codebook: for each Latin word, the cut and the table spelling of each piece as first written."""
    def __init__(self, N, m, seed):
        self.N, self.m, self.seed, self.rnd = N, m, seed, random.Random(f"codebook {seed}")
        self.cuts, self.book, self.cur, self.pending, self.copied = {}, {}, None, None, None
        self.count = collections.Counter()

    def valid(self, G, unit, s):
        """Whether those tables give this spelling for this piece, by the base scribe's own test."""
        N = self.N
        if len(unit) == 1: return any(G.get(f"unigram_{t}_{unit}") == s for t in N.TABLES)
        for t in N.TABLES:
            p = f"prefix_{t}_{unit[0]}"
            if p not in G: continue
            for t2 in N.TABLES:
                q = f"suffix_{t2}_{unit[1]}"
                if q not in G or G[p] + G[q] != s: continue
                if s not in N.cipher.unigram_glyphs and not any(x != (p, q) for x in N.cipher.bigram_catalog.get(s, ())): return True
        return False

    def decide(self, w, default):
        """At a word's first piece: copy the entry (its stored cut) or take the text's cut and spell afresh."""
        self.flush()
        seen = w in self.cuts
        copy = seen and bool(self.m) and (self.m >= 1 or self.rnd.random() < self.m)
        ps = self.cuts[w] if copy else default
        if not seen: self.cuts[w] = ps; self.book[w] = [None] * len(ps)
        self.count["words"] += 1; self.count["seen"] += seen; self.count["copied words"] += copy
        return ps, copy, ps == self.cuts[w]

    def flush(self):
        """Enter the last piece written afresh, unless its word already has a valid entry for it."""
        if self.pending is None: return
        (w, k, n, u, copy, enter), s, G = self.pending; self.pending = None
        if not enter: return
        entry = self.book[w]
        if entry[k] is None or not self.valid(G, u, entry[k]): entry[k] = s

    def spell(self, plain, sc, unit, last, info):
        w, k, n, u, copy, enter = info
        if info is not self.cur:
            self.flush(); self.cur, self.copied = info, None
            self.count["pieces"] += 1
            if copy:
                stored = self.book[w][k]
                if stored is None: self.count["unwritten pieces"] += 1
                elif self.valid(self.N.G, unit, stored): self.copied = stored; self.count["copied pieces"] += 1
                else: self.count["refreshed pieces"] += 1
        if self.copied is not None: return self.copied
        s = plain(sc, unit, last)
        self.pending = (info, s, self.N.G)
        return s


def install():
    """Put the codebook between the pen's last-glyph change and the base scribe's spelling."""
    import t461_naibbe_state as N
    import t512_revised_tables as M
    base = N.Scribe.__mro__[1]
    plain = base.word

    def word(self, unit, last):
        book, feed = STATE["book"], M.U.UNITS["Latin"]
        info = getattr(feed, "cur", None)
        if book is None or info is None or getattr(self, "hist", None) is None: return plain(self, unit, last)
        assert info[3] == unit
        return book.spell(plain, self, unit, last, info)

    base.word = word


def codebook_desk(orig, m):
    def desk(folder):
        make, V, dump, layout = orig(folder)
        if not STATE.get("installed"): install(); STATE["installed"] = True

        import t461_naibbe_state as N

        def make2(arm, seed):
            STATE["book"] = Book(N, m, seed) if seed in SEEDS else None
            try: T, rec, extra = make(arm, seed)
            finally: book, STATE["book"] = STATE["book"], None
            if book is not None:
                extra = {**extra, "codebook": dict(book.count), "entries": len(book.book)}
            return T, rec, extra
        return make2, V, dump, layout
    return desk


def load(p): return json.loads(Path(p).read_text())
def save(p, x): Path(p).write_text(json.dumps(x, indent=1) + "\n")
def cell_name(m): return f"m{round(m * 100):03d}"


def plan(out): A.make_plan(out)


def cell(out, L, m):
    import t595_two_scribes as T95
    d = out / cell_name(m); d.mkdir(exist_ok=True)
    (d / "plan.json").write_text((out / "plan.json").read_text())
    A.Feed, A.Chapters, A.chapters, A.exemplar = WFeed, WChapters, chapters, exemplar
    T95.desk_a, T95.desk_b = codebook_desk(T95.desk_a, m), codebook_desk(T95.desk_b, m)
    A.pair(d, L, list(ARMS))


def voynich(out, L):
    """The Voynich section's measures as T609 and T595 take them, saved for the report."""
    import t595_two_scribes as T95
    make, V, dump, layout = {"A": T95.desk_a, "B": T95.desk_b}[L](out / "voynich_pair")
    x = V.voynich(L)
    words = V.SC.words(V.SC.structure(L))
    save(out / f"voynich_{L}.json", {**x, "tokens": len(words)})
    print("voynich", L, round(x["t448"]["types"]), round(x["gates"]["single"], 3), round(x["gates"]["edge"], 3), flush=True)


def poured_running(out):
    """Poured Latin for arm (a): running Bible words laid straight through in writing order, no cipher."""
    import t554_sheet_revisions as V
    V.setup()
    import gates
    import t461_naibbe_state as N
    SC, T448 = V.SC, V.T448
    random.seed(N.SEED)
    words = []
    for w in __import__("vx").bible("Latin"):
        if t := N.cipher.clean_line(w): words.append(t)
    P = load(out / "plan.json")
    d = out / "poured" / "latin"; d.mkdir(parents=True, exist_ok=True)
    res = {}
    for L in "AB":
        sk = V.SK0[L]
        vm = SC.mean_len(SC.words(V.U.V[L]))
        scale = SC.mean_len(words[:20000]) / vm
        for seed in SEEDS:
            at, T = 0, [None] * len(sk)
            for i in P[L]["order"][str(seed)]:
                n = sum(n for n, _ in sk[i])
                take = words[at:at + n]; at += n
                assert len(take) == n, "bible words used up"
                T[i] = SC.wrap_into([tuple(w) for w in take], [sk[i]], scale)[0]
            stem = d / f"{L}_seed{seed}"
            Path(f"{stem}.lines.jsonl").write_text(V.C.F.dump(T)); Path(f"{stem}.layout.json").write_text(V.S22.layout(T))
            lines = N.flat(T)
            res[f"{L}|{seed}"] = {"types": T448.measures(T, T448.SEED)["types"], "single": gates.singleton_share(lines),
                                  "edge": gates.edge_excess(lines), "words": at}
            save(out / "poured_latin.json", res)
            print("poured latin", L, seed, res[f"{L}|{seed}"], flush=True)


def poured(out):
    poured_running(out)
    T17.poured(out)


def score(out, only=()):
    import t554_sheet_revisions as V
    V.setup()
    path = out / (f"score_{only[0].replace('|', '_')}.json" if only else "score.json")
    res = load(path) if path.exists() else {}
    if "voynich" not in res: res["voynich"] = V.sheet_stats({L: V.U.V[L] for L in "AB"})
    print("Voynich", f"{res['voynich']['partner']:+.2f} {res['voynich']['slope']:+.3f}", flush=True)
    jobs = [(f"{cell_name(m)}|{arm}", out / cell_name(m) / arm) for m in MS for arm in ARMS]
    jobs += [("poured|latin", out / "poured" / "latin"), ("poured|chapter", out / "poured" / "chapter")]
    for name, folder in jobs:
        if only and name not in only: continue
        for s in SEEDS:
            stems = {L: folder / f"{L}_seed{s}" for L in "AB"}
            if not all(Path(f"{p}.lines.jsonl").exists() for p in stems.values()): continue
            x = res[f"{name}|{s}"] = V.sheet_stats({L: V.read(p) for L, p in stems.items()})
            print(name, s, f"partner {x['partner']:+.2f} slope {x['slope']:+.3f}  B {x['partner_B']:+.2f}", flush=True)
            save(path, res)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    out, stage, rest = Path(sys.argv[5]).resolve(), sys.argv[7], sys.argv[8:]
    out.mkdir(parents=True, exist_ok=True)
    if stage == "plan": plan(out)
    elif stage == "poured": poured(out)
    elif stage == "cell": cell(out, rest[0], float(rest[1]))
    elif stage == "voynich": voynich(out, rest[0])
    else: score(out, rest)
