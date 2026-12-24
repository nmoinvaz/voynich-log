"""T1764: does a scribe's page lean carry over only while the same scribe writes?

Method: results/t1764/plan.md.

Usage: t1764_carry.py check
       t1764_carry.py counts DL OUT
       t1764_carry.py size DL OUT PART SCRATCH      then  t1764_carry.py merge size OUT SCRATCH
       t1764_carry.py forecast DL OUT PART SCRATCH  then  t1764_carry.py merge forecast OUT SCRATCH
       t1764_carry.py control DL OUT
       t1764_carry.py bisect DL OUT              only after a forecast that missed
       t1764_carry.py score DL OUT
"""
import hashlib
import math
import random
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from itertools import groupby
from operator import itemgetter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1759_lag as l  # noqa: E402
import t1764_load  # noqa: E402

p, t1747, t1736, t = l.p, l.t1747, l.t1736, l.t
# T1752's page z code, with this task's floor of twin tokens per page
p.FLOOR = FLOOR = 10

PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED, SIZE_SEED = 10000, 1764, 17641, 17642, 17643
RHO, LEAN_SD, COPIES, NEED_COPIES, MOST_FALSE, DRAWS, NEED_DRAWS = 0.43, 0.6, 1000, 970, 20, 20, 18
ALPHA, REFUTE, SLACK, MIN_PAIRS, MIN_WRITER_PAGES, BINS = 0.01, 0.05, 1e-9, 3, 10, 50
MOST_HITS = p.MOST_HITS
ISSUE_PAIRS = (681, 209)
PIN = ("scripts/t1759_lag.py", "f48563e7b2f0f1a047b110f20adabd9e7d14db89b58bcb5ce8fc5dab7570caf7")


def check_pins():
    l.check_pins()
    if hashlib.sha256((l.ROOT / PIN[0]).read_bytes()).hexdigest() != PIN[1]:
        raise SystemExit(f"{PIN[0]}: unexpected SHA-256")


# pages

def books_of(corpus, ends=False, diplomatic_writers=False, all_lines=False):
    """[{book, ids, writers, ms}] under the plan's reading, or one of its three side readings.

    `ms` is the dict t1731 and t1736 read. A padded line keeps its first and last word mid-line."""
    out = []
    pad = [(None, False, None)] * 2
    for book in corpus:
        writers, lines = [], []
        for i, page in enumerate(book["pages"]):
            source = [w for w, _ in page["lines"]] if diplomatic_writers else page["basic"]
            writer = t1764_load.writer_of(source)
            writers.append(writer)
            for who, words in page["lines"]:
                if writer is not None and (all_lines or who == writer):
                    lines.append((i, pad + words + pad if ends else words))
        ids = [page["id"] for page in book["pages"]]
        ms = {"language": "German", "pages": [{"id": x, "gt": True} for x in ids], "lines": lines, "stats": {}}
        out.append({"book": book["book"], "ids": ids, "writers": writers, "ms": ms})
    return out


class Corpus:
    """Books with their twins, designs, kept pages and the pairs of consecutive kept pages.

    Pages are numbered through the books in turn."""

    def __init__(self, books, perms=PERMS):
        self.books = books
        self.twins = t.twins_of({"lines": [x for b in books for x in b["ms"]["lines"]]})
        self.designs = [t1736.build(b["ms"], self.twins) for b in books]
        self.writers, self.kept, self.tokens, self.spans, labelled = [], [], [], [], []
        for book, design in zip(books, self.designs):
            cells = t1747.cells_of(design)
            tokens = [cells.get(x, (0, 0, 0.0, 0.0))[0] for x in book["ids"]]
            kept = [w is not None and keep
                    for w, keep in zip(book["writers"], l.scored_of(book["ms"]["pages"], design))]
            self.spans.append((len(self.kept), len(kept)))
            self.writers += book["writers"]
            self.tokens += tokens
            self.kept += kept
            labelled.append(([(i, i) for i in range(len(kept))], book["writers"], kept))
        # its pairs are the same-writer pairs, its blocks each writer's pages in one book
        self.blocks = l.LagPool(labelled, 1, perms=0)
        self.same = list(zip(*self.blocks.pairs))
        self.pairs = [[(a, a + 1) for a in range(base, base + n - 1) if self.kept[a] and self.kept[a + 1]]
                      for base, n in self.spans]

    def z(self):
        """The real pages' z, centered within writer x book."""
        z = []
        for book, design in zip(self.books, self.designs):
            z += p.z_of(book["ms"]["pages"], design, design["observed"])
        return self.blocks.centered(z)

    def planter(self):
        """A function of (leans, rng) that redeals every book's forms and returns the centered z."""
        plant = p.planter([(b["ms"], self.twins) for b in self.books])
        return lambda leans, rng: self.blocks.centered(plant(leans, rng))


class Contrast:
    """D over the books' pairs, and 10,000 deals of the same and change labels within each book."""

    def __init__(self, pairs, writers, perms=PERMS, seed=NULL_SEED):
        self.pairs = [x for book in pairs for x in book]
        flags, spans = [], []
        for book in pairs:
            spans.append((len(flags), len(book)))
            flags += [writers[a] != writers[b] for a, b in book]
        self.n_change = sum(flags)
        self.n_same = len(flags) - self.n_change
        self.defined = min(self.n_same, self.n_change) >= MIN_PAIRS
        self.getters = []
        if not self.defined:
            return
        self.observed = itemgetter(*[i for i, change in enumerate(flags) if change])
        rng = random.Random(seed)
        labels = [flags[a:a + n] for a, n in spans]
        for _ in range(perms):
            chosen = []
            for (a, n), book in zip(spans, labels):
                rng.shuffle(book)
                chosen += [a + i for i in range(n) if book[i]]
            self.getters.append(itemgetter(*chosen))

    def products(self, z):
        return [z[a] * z[b] for a, b in self.pairs]

    def d(self, products, total, getter):
        change = sum(getter(products))
        return (total - change) / self.n_same - change / self.n_change

    def hits(self, z, stop=None):
        """Observed D, and the deals with D at or above it, counting up to `stop`."""
        products = self.products(z)
        total = sum(products)
        observed = self.d(products, total, self.observed)
        out = 0
        for getter in self.getters:
            if self.d(products, total, getter) >= observed - SLACK:
                out += 1
                if out == stop:
                    break
        return observed, out

    def below_alpha(self, z):
        return self.hits(z, MOST_HITS + 1)[1] <= MOST_HITS

    def reading(self, z, histogram=False):
        out = {"same_pairs": self.n_same, "change_pairs": self.n_change}
        if not self.defined:
            return {**out, "D": None, "p": None}
        products = self.products(z)
        total = sum(products)
        observed, hits = self.hits(z)
        null = sorted(self.d(products, total, g) for g in self.getters)
        change = sum(self.observed(products))
        out.update(D=observed, hits=hits, p=(1 + hits) / (1 + len(null)),
                   mean_product_same=(total - change) / self.n_same, mean_product_change=change / self.n_change,
                   null_mean=math.fsum(null) / len(null), null_median=t.t1663.quantile(null, 50),
                   null_q95=t.t1663.quantile(null, 95), null_q99=t.t1663.quantile(null, 99),
                   null_min=null[0], null_max=null[-1])
        if histogram:
            width = (null[-1] - null[0]) / BINS
            counts = Counter(min(BINS - 1, int((x - null[0]) / width)) for x in null)
            out["null_histogram"] = [counts[i] for i in range(BINS)]
        return out


def contrast_of(corpus, perms=PERMS):
    return Contrast(corpus.pairs, corpus.writers, perms)


def verdict(value):
    return "supported" if value < ALPHA else "refuted" if value > REFUTE else "mixed"


# planted leans

def runs_of(writers):
    """Lengths of the stretches of adjacent pages with one writer."""
    return [len(list(group)) for _, group in groupby(writers)]


def leans_of(corpus, rho, rng, restart):
    """One lean per page: an AR(1) series per writer's run, or per book when not restarting."""
    out = []
    for base, n in corpus.spans:
        for length in runs_of(corpus.writers[base:base + n]) if restart else [n]:
            out += [LEAN_SD * x for x in t1747.series(length, rho, rng)]
    return out


def copies_below(corpus, contrast, plant, rho, seed, copies, restart, part=0, parts=1):
    """Copies of this part with p below ALPHA. Each copy has its own generator."""
    below = 0
    for i in range(part, copies, parts):
        rng = random.Random(seed * 100000 + i)
        below += contrast.below_alpha(plant(leans_of(corpus, rho, rng, restart), rng))
    return below


# steps

def load(dl, **options):
    check_pins()
    return Corpus(books_of(t1764_load.read(dl), **options))


def premise(books):
    """Same and change pairs by page writer before any token floor."""
    out = Counter()
    for book in books:
        for a, b in zip(book["writers"], book["writers"][1:]):
            if a is not None and b is not None:
                out[a == b] += 1
    return out[True], out[False]


def counts(dl, out):
    corpus = load(dl)
    before = premise(corpus.books)
    if before != ISSUE_PAIRS:
        raise ValueError(f"pairs by writer before the floor are {before}, not {ISSUE_PAIRS}")
    books, writer_pairs = {}, Counter()
    for book, (base, n), pairs, design in zip(corpus.books, corpus.spans, corpus.pairs, corpus.designs):
        w, kept = corpus.writers, range(base, base + n)
        change = sum(w[a] != w[b] for a, b in pairs)
        writer_pairs.update("-".join(sorted((w[a], w[b]), key=int)) for a, b in pairs if w[a] != w[b])
        books[book["book"]] = {
            "pages": n, "pages_with_a_writer": sum(x is not None for x in book["writers"]),
            "pages_by_writer": Counter(x for x in book["writers"] if x is not None),
            "kept_pages": sum(corpus.kept[i] for i in kept),
            "kept_pages_by_writer": Counter(w[i] for i in kept if corpus.kept[i]),
            "same_pairs": len(pairs) - change, "change_pairs": change,
            "twin_tokens": design["tokens"],
            "twin_tokens_on_kept_pages": sum(corpus.tokens[i] for i in kept if corpus.kept[i]),
            "lines_counted": len(book["ms"]["lines"])}
    contrast = contrast_of(corpus, perms=0)
    if contrast.n_same != len(corpus.same):
        raise ValueError("same pairs differ from the block pool's")
    t.dump(out, "counts.json", {
        "pairs_before_floor": {"same": before[0], "change": before[1]},
        "books": books, "same_pairs": contrast.n_same, "change_pairs": contrast.n_change,
        "change_pairs_by_writers": writer_pairs, "twin_types": len(corpus.twins),
        "twin_full_and_abbreviated": [sum(f for f, _ in corpus.twins.values()),
                                      sum(a for _, a in corpus.twins.values())],
        "kept_pages": sum(corpus.kept), "enough_pairs": contrast.defined})


def committed(dl, out):
    """The corpus and its contrast, after checking the counts against the committed file."""
    corpus = load(dl)
    contrast = contrast_of(corpus)
    ours = t.load_json(out, "counts.json")
    got = (contrast.n_same, contrast.n_change, len(corpus.twins), sum(corpus.kept))
    if got != (ours["same_pairs"], ours["change_pairs"], ours["twin_types"], ours["kept_pages"]):
        raise ValueError("counts differ from the committed file")
    if not contrast.defined:
        raise SystemExit("too few pairs: undecided")
    return corpus, contrast


def gate_part(step, dl, out, part, scratch):
    corpus, contrast = committed(dl, out)
    seed, restart = {"size": (SIZE_SEED, False), "forecast": (FORECAST_SEED, True)}[step]
    below = copies_below(corpus, contrast, corpus.planter(), RHO, seed, COPIES, restart, part, p.PARTS)
    t.dump(scratch, f"{step}_{part}.json", {"below_alpha": below})


def merge(step, out, scratch):
    below = sum(t.load_json(scratch, f"{step}_{part}.json")["below_alpha"] for part in range(p.PARTS))
    data = {"copies": COPIES, "rho": RHO, "lean_sd": LEAN_SD, "below_alpha": below}
    if step == "size":
        data.update(most=MOST_FALSE, **{"pass": below <= MOST_FALSE})
    else:
        data.update(need=NEED_COPIES, **{"pass": below >= NEED_COPIES})
    t.dump(out, f"{step}.json", data)


def least_rho(power, low, high):
    """The least lag-one value, to .01, at which power(rho) reaches NEED_COPIES, and every value tried.

    `low` is a value that missed. None if `high` misses too."""
    tried = [(high, power(high))]
    if tried[0][1] < NEED_COPIES:
        return None, tried
    while round(high - low, 2) > 0.01:
        mid = round((low + high) / 2, 2)
        tried.append((mid, power(mid)))
        low, high = (low, mid) if tried[-1][1] >= NEED_COPIES else (mid, high)
    return high, tried


def bisect(dl, out):
    if t.load_json(out, "forecast.json")["pass"]:
        raise SystemExit("the forecast passed")
    corpus, contrast = committed(dl, out)
    plant = corpus.planter()
    rho, tried = least_rho(lambda r: copies_below(corpus, contrast, plant, r, FORECAST_SEED, COPIES, True),
                           RHO, 0.99)
    t.dump(out, "bisect.json", {"need": NEED_COPIES, "copies": COPIES, "lag_one_for_need": rho,
                                "tried": [{"rho": r, "below_alpha": n} for r, n in tried]})


def control(dl, out):
    p.gates(out, ("size", "forecast"))
    corpus, contrast = committed(dl, out)
    below = copies_below(corpus, contrast, corpus.planter(), RHO, CONTROL_SEED, DRAWS, True)
    t.dump(out, "control.json", {"copies": DRAWS, "below_alpha": below, "need": NEED_DRAWS,
                                 "pass": below >= NEED_DRAWS})


def writer_leans(corpus):
    """T1736's mean z squared for each writer x book with enough kept pages."""
    out = {}
    for book, (base, n) in zip(corpus.books, corpus.spans):
        kept = Counter(corpus.writers[i] for i in range(base, base + n) if corpus.kept[i])
        for writer, pages in sorted(kept.items(), key=lambda x: int(x[0])):
            if pages >= MIN_WRITER_PAGES:
                lines = [x for x in book["ms"]["lines"]
                         if corpus.kept[base + x[0]] and book["writers"][x[0]] == writer]
                got = t.reading(t1736.build({**book["ms"], "lines": lines}, corpus.twins))
                out[f"{book['book']}/writer {writer}"] = {"kept_pages": pages, **got}
    return out


def change_by_writers(corpus, z):
    out = {}
    w = corpus.writers
    for pairs in corpus.pairs:
        for a, b in pairs:
            if w[a] != w[b]:
                out.setdefault("-".join(sorted((w[a], w[b]), key=int)), []).append(z[a] * z[b])
    return {k: {"pairs": len(v), "mean_product": math.fsum(v) / len(v)} for k, v in out.items()}


def shuffled_order(corpus, z):
    """T1752's statistic on the same-writer pairs: page order shuffled within writer x book."""
    labelled = [([(i, i) for i in range(n)], corpus.writers[base:base + n], corpus.kept[base:base + n])
                for base, n in corpus.spans]
    got = l.reading(labelled, z, 1)
    if got["pairs"] != len(corpus.same):
        raise ValueError("shuffled-order pairs differ from the same-writer pairs")
    return got


def score(dl, out):
    p.gates(out, ("size", "forecast", "control"))
    corpus, contrast = committed(dl, out)
    z = corpus.z()
    deciding = contrast.reading(z, histogram=True)
    side = {"same_writer_against_shuffled_page_order": shuffled_order(corpus, z),
            "writer_page_lean": writer_leans(corpus),
            "change_pairs_by_writers": change_by_writers(corpus, z)}
    raw = t1764_load.read(dl)
    for name, options in (("line_ends_kept", {"ends": True}),
                          ("writers_from_diplomatic_lines", {"diplomatic_writers": True}),
                          ("every_line_of_the_page", {"all_lines": True})):
        other = Corpus(books_of(raw, **options))
        side[name] = {**contrast_of(other).reading(other.z()), "twin_types": len(other.twins)}
    t.dump(out, "score.json", {"deciding": deciding, "verdict": verdict(deciding["p"]), "not_deciding": side})


# self-test

def made_corpus(pages=120, run=6):
    """Two books of made-up pages whose writers take turns every `run` pages."""
    out = []
    for name in ("A", "B"):
        rows = []
        for i in range(pages):
            writer = str(1 + i // run % 2)
            line = [("x", False, None)]
            for k in range(30):
                word = ("de", "in", "vnd")[k % 3]
                line.append((word, True, word) if (i + k) % 7 < 3 else (word, False, None))
            line.append(("x", False, None))
            rows.append({"id": f"{name}{i:04}", "basic": [writer, writer], "lines": [(writer, line)]})
        out.append({"book": name, "pages": rows})
    return out


def check():
    assert MOST_HITS == 99 and verdict(0.001) == "supported" and verdict(0.01) == "mixed"
    assert verdict(0.05) == "mixed" and verdict(0.0501) == "refuted"
    xml = ('<Unicode xmlns="http://schema.primaresearch.org/PAGE/gts/pagecontent/2013-07-15">'
           "Ab <expan>h<ex>er</ex>n</expan> cʒu/ <del>no </del> . <add><expan>v<ex>n</ex></expan></add> "
           "Ha<del>b</del>t <del><gap/></del>ſı <expan>\n<del>x</del>C .</expan> a<gap/> e<ex>n</ex></Unicode>")
    got = t1764_load.words(ET.fromstring(xml))
    assert got == [("ab", False, None), ("hern", True, "hern"), ("czu", False, None), ("vn", True, "vn"),
                   ("hat", False, None), ("si", False, None), ("c", True, "c"), (None, False, None),
                   (None, False, None)], got
    assert t1764_load.writer_of(["1"] * 4 + ["2", "1,2", None]) == "1"
    assert t1764_load.writer_of(["1"] * 3 + ["2"]) is None and t1764_load.writer_of(["1,2"]) is None
    corpus = Corpus(books_of(made_corpus()))
    assert set(corpus.twins) == {"de", "in", "vnd"} and all(corpus.kept) and set(corpus.tokens) == {30}
    contrast = contrast_of(corpus, perms=999)
    # 120 pages in runs of 6: 19 writer changes per book
    assert (contrast.n_same, contrast.n_change) == (200, 38) and len(corpus.same) == 200
    w = corpus.writers
    for getter in contrast.getters[:50]:
        chosen = getter(contrast.pairs)
        assert len(chosen) == 38 and sum(a < 120 for a, _ in chosen) == 19
    assert runs_of(["1", "1", None, "1", "2", "2"]) == [2, 1, 1, 2]
    z = [1.0 * (i % 5) for i in range(240)]
    d, hits = contrast.hits(z)
    same = [z[a] * z[b] for book in corpus.pairs for a, b in book if w[a] == w[b]]
    change = [z[a] * z[b] for book in corpus.pairs for a, b in book if w[a] != w[b]]
    assert abs(d - (sum(same) / len(same) - sum(change) / len(change))) < 1e-9
    assert hits == contrast.reading(z)["hits"]
    # the whole path: leans planted through the forms, z, centering, D and its deals
    plant = corpus.planter()
    strict = Contrast(corpus.pairs, corpus.writers, perms=9999)
    own = copies_below(corpus, strict, plant, 0.9, 1, 10, True)
    through = copies_below(corpus, strict, plant, 0.9, 2, 10, False)
    assert own >= 6 and through <= 2, (own, through)
    both = sum(copies_below(corpus, strict, plant, 0.9, 1, 10, True, part, 2) for part in (0, 1))
    assert both == own
    means = corpus.blocks.centered(plant([0.0] * 240, random.Random(1)))
    assert all(abs(math.fsum(means[i] for i in block)) < 1e-9 for block in corpus.blocks.blocks)
    assert shuffled_order(corpus, means)["pairs"] == 200
    assert set(writer_leans(corpus)) == {"A/writer 1", "A/writer 2", "B/writer 1", "B/writer 2"}
    assert premise(corpus.books) == (200, 38)
    assert change_by_writers(corpus, z)["1-2"]["pairs"] == 38
    rho, tried = least_rho(lambda r: 1000 if r >= 0.62 else 900, 0.43, 0.99)
    assert rho == 0.62 and tried[0] == (0.99, 1000), (rho, tried)
    assert least_rho(lambda r: 0, 0.43, 0.99) == (None, [(0.99, 0)])
    padded = Corpus(books_of(made_corpus(), ends=True))
    assert set(padded.tokens) == {30}
    print("check passed")


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    if phase == "check":
        check()
    elif phase in ("size", "forecast"):
        gate_part(phase, args[0], args[1], int(args[2]), args[3])
    else:
        {"counts": counts, "merge": merge, "control": control, "bisect": bisect, "score": score}[phase](*args)
