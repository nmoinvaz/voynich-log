"""T870. Independent recount of T854's e-run carryover. Plan: results/t870/plan.md.

Usage: t870_recount.py IVTFF_DIR OUTDIR [DRAWS [ZL,IT]]
Written from results/t854/plan.md and README.md; nothing from scripts/t854_* is imported.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np
from rapidfuzz.distance import Levenshtein
from rapidfuzz.process import cdist

FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
LO, HI, MIN_EDITS = 2, 8, 3
UNIT = re.compile(r"@\d+;|c[tkpf]h|ch|sh|.")
HEAD = re.compile(r"<(f\w+)>\s+<!(.*?)>")
LOC = re.compile(r"<(f\w+)\.\w+,[@+*=&~/!]P\w?>\s*(.*)")
GAP = re.compile(r"<[-~]>")


def parse(text, naive=False):
    """Words of one locus, each a tuple of glyph units, or None when unreadable."""
    text = re.sub(r"<!.*?>", "", text)
    text = GAP.sub("" if naive else ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", lambda m: m[1] or "'", text)
    out = []
    for w in re.split(r"[.,\s]+", text):
        if w:
            units = tuple(UNIT.findall(re.sub(r"[{}']", "", w)))
            out.append(None if "?" in units or not units else units)
    return out


def load(path, naive=False):
    """Pages in file order: dict(words, paragraph, language)."""
    pages, lang = {}, None
    for line in path.read_bytes().decode("latin-1").splitlines():
        if m := HEAD.match(line):
            lang = dict(re.findall(r"\$(\w)=(\w)", m[2])).get("L")
        elif m := LOC.match(line):
            words = parse(m[2], naive)
            if not words:
                continue
            pg = pages.setdefault(m[1], {"words": [], "para": [], "lang": lang, "n": 0})
            pg["n"] += "<%>" in m[2]
            pg["words"] += words
            pg["para"] += [pg["n"]] * len(words)
    return list(pages.values())


def lev(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (x != y))
    return row[-1]


def runs_of(word, glyph="e"):
    """(collapsed word, [run lengths]); each run of the glyph becomes one 'E' unit."""
    out, sizes, k = [], [], 0
    while k < len(word):
        if word[k] == glyph:
            j = k
            while j < len(word) and word[j] == glyph:
                j += 1
            out.append("E*")
            sizes.append(j - k)
            k = j
        else:
            out.append(word[k])
            k += 1
    return tuple(out), sizes


class Book:
    def __init__(self, pages, glyph="e"):
        self.pages = pages
        rows = []  # (page, word index in page, collapsed word, run index, length)
        for p, pg in enumerate(pages):
            for k, w in enumerate(pg["words"]):
                if w is None:
                    continue
                cw, sizes = runs_of(w, glyph)
                rows += [(p, k, cw, s, n) for s, n in enumerate(sizes)]
        self.page = np.array([r[0] for r in rows])
        self.word = np.array([r[1] for r in rows])
        self.mark = np.array([int(r[4] >= 2) for r in rows], float)
        frames = {}
        self.cw = []
        cwids = {}
        fid = []
        for r in rows:
            fid.append(frames.setdefault((r[2], r[3]), len(frames)))
            self.cw.append(cwids.setdefault(r[2], len(cwids)))
        self.cw = np.array(self.cw)
        fid = np.array(fid)
        self.cwlist = list(cwids)
        mean = np.bincount(fid, self.mark) / np.bincount(fid)
        self.res = self.mark - mean[fid]
        self.scale = float(np.mean(self.res ** 2))
        self.n_words = np.array([len(pg["words"]) for pg in pages])
        self.rows = rows
        self._frames = frames

    def eligible(self, p, q=None):
        """Index pairs (a, b), run a on page p and run b on page q (or earlier index on p), with edits >= 3."""
        ia = np.flatnonzero(self.page == p)
        ib = ia if q is None else np.flatnonzero(self.page == q)
        if len(ia) == 0 or len(ib) == 0:
            return np.zeros((2, 0), int)
        ua, ub = np.unique(self.cw[ia]), np.unique(self.cw[ib])
        chars = {}
        def text(cw):
            return "".join(chr(0x100 + chars.setdefault(u, len(chars))) for u in self.cwlist[cw])
        d = cdist([text(u) for u in ua], [text(u) for u in ub], scorer=Levenshtein.distance, dtype=np.int32, workers=1)
        la, lb = {u: i for i, u in enumerate(ua)}, {u: i for i, u in enumerate(ub)}
        ma = np.array([la[u] for u in self.cw[ia]])
        mb = np.array([lb[u] for u in self.cw[ib]])
        ok = d[np.ix_(ma, mb)] >= MIN_EDITS
        if q is None:
            ok &= self.word[ia][:, None] != self.word[ib][None, :]
            ok &= np.triu(np.ones_like(ok), 1)
        a, b = np.nonzero(ok)
        return np.vstack([ia[a], ib[b]])


def pair_count_window(n, m=None):
    """Number of (place a, place b) with a - b in LO..HI (m given), or unordered with |a - b| in LO..HI."""
    if m is None:
        return sum(max(n - d, 0) for d in range(LO, HI + 1))
    return sum(1 for a in range(n) for b in range(m) if LO <= a - b <= HI)


def shuffle_positions(n_words, rng):
    """Per page, a random permutation: position of each word."""
    return [rng.permutation(n) for n in n_words]


def measure(book, same, draws, rng, scale, kind="same", seed_extra=0):
    """real mean, null (large sample mean of means), exact null, p."""
    pages = book.pages
    A, B = same
    prod = book.res[A] * book.res[B]
    pa, pb = book.page[A], book.page[B]
    off = np.concatenate([[0], np.cumsum(book.n_words)])
    gA, gB = off[pa] + book.word[A], off[pb] + book.word[B]
    total = off[-1]
    lag = book.word[A] - book.word[B]
    if kind == "same":
        lag = np.abs(lag)
    real_keep = (lag >= LO) & (lag <= HI)
    real_n = int(real_keep.sum())
    real_mean = float(prod[real_keep].sum() / real_n)
    # exact expectation of sum and count
    pg = np.unique(pa)
    es = ec = 0.0
    if kind == "same":
        q = {p: pair_count_window(int(book.n_words[p])) / (book.n_words[p] * (book.n_words[p] - 1) / 2) for p in pg}
        qa = np.array([q[p] for p in pa])
    else:
        cache = {}
        qa = np.empty(len(pa))
        for x, (p, r) in enumerate(zip(pa, pb)):
            key = (p, r)
            if key not in cache:
                n, m = int(book.n_words[p]), int(book.n_words[r])
                cache[key] = pair_count_window(n, m) / (n * m)
            qa[x] = cache[key]
    es, ec = float((qa * prod).sum()), float(qa.sum())
    exact_null = es / ec
    # Monte Carlo
    means = np.empty(draws)
    sums, counts = np.empty(draws), np.empty(draws)
    for d in range(draws):
        pos = np.empty(total, np.int32)
        for p, n in enumerate(book.n_words):
            pos[off[p]:off[p] + n] = rng.permutation(n)
        l = pos[gA] - pos[gB]
        if kind == "same":
            l = np.abs(l)
        keep = (l >= LO) & (l <= HI)
        c = keep.sum()
        means[d] = prod[keep].sum() / c if c else np.nan
        sums[d], counts[d] = prod[keep].sum(), c
    null = float(np.nanmean(means))
    # control variate: the first-order expansion of S/C about its exact expectations has the exact mean
    # es/ec; the rest, E[S/C - expansion], is the ratio's bias, estimated with far less noise
    lin = es / ec + (sums - es) / ec - es * (counts - ec) / ec ** 2
    gap = means - lin
    cv = exact_null + float(np.nanmean(gap))
    cv_se = float(np.nanstd(gap) / np.sqrt(draws))
    return {
        "pairs": real_n,
        "mean": real_mean,
        "null_exact": exact_null,
        "null_mc": null,
        "sd": float(np.nanstd(means) / scale),
        "null_cv": cv,
        "null_cv_se": cv_se,
        "r_cv": (real_mean - cv) / scale,
        "r_cv_se": cv_se / scale,
        "r_exact": (real_mean - exact_null) / scale,
        "r_mc": (real_mean - null) / scale,
        "p": float((1 + np.sum(means >= real_mean)) / (1 + draws)),
        "p_first999": float((1 + np.sum(means[:999] >= real_mean)) / 1000),
        "draws": draws,
        "scale": scale,
    }


def placebo_pairs(book):
    """Run i on page p, run j on the next page with text: all eligible pairs."""
    out = []
    pages_with_runs = sorted(set(book.page.tolist()))
    all_pages = [p for p, pg in enumerate(book.pages) if pg["words"]]
    nxt = {a: b for a, b in zip(all_pages, all_pages[1:])}
    for p in all_pages[:-1]:
        out.append(book.eligible(p, nxt[p]))
    return np.hstack(out)


def direct(book):
    """Second count: plain loops over words, no arrays."""
    rows = {}
    totals = {}
    for p, pg in enumerate(book.pages):
        for k, w in enumerate(pg["words"]):
            if w is None:
                continue
            cw, sizes = runs_of(w)
            for s, n in enumerate(sizes):
                rows.setdefault(p, []).append((k, cw, s, 1.0 if n >= 2 else 0.0))
                t = totals.setdefault((cw, s), [0.0, 0])
                t[0] += n >= 2
                t[1] += 1
    cache = {}
    pairs, acc, nruns = 0, 0.0, 0
    for p, lst in rows.items():
        nruns += len(lst)
        for a in range(len(lst)):
            ka, fa, sa, ma = lst[a]
            for b in range(a):
                kb, fb, sb, mb = lst[b]
                if LO <= abs(ka - kb) <= HI:
                    if (fa, fb) not in cache:
                        cache[fa, fb] = cache[fb, fa] = lev(fa, fb)
                    if cache[fa, fb] >= MIN_EDITS:
                        ra = ma - totals[fa, sa][0] / totals[fa, sa][1]
                        rb = mb - totals[fb, sb][0] / totals[fb, sb][1]
                        pairs += 1
                        acc += ra * rb
    return pairs, acc / pairs


def main():
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    draws = int(sys.argv[3]) if len(sys.argv) > 3 else 4000
    names = sys.argv[4].split(",") if len(sys.argv) > 4 else list(FILES)
    extra = [int(sys.argv[5])] if len(sys.argv) > 5 else []
    out.mkdir(parents=True, exist_ok=True)
    result = {}
    for name in names:
        fn = FILES[name]
        path = ivtff / fn
        pages = load(path)
        book = Book(pages)
        naive = Book(load(path, naive=True))
        rng = np.random.default_rng([870, ord(name[0]), *extra])
        info = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "pages": len(pages),
                "words": int(sum(len(p["words"]) for p in pages)), "runs": len(book.mark),
                "naive_runs": len(naive.mark), "scale": book.scale}
        print(name, info, flush=True)
        same = np.hstack([book.eligible(p) for p in range(len(pages))])
        info["eligible_same_page_pairs"] = int(same.shape[1])
        main_row = measure(book, same, draws, rng, book.scale)
        print(name, "main", main_row, flush=True)
        across = placebo_pairs(book)
        plac = measure(book, across, draws, rng, book.scale, kind="next")
        print(name, "placebo", plac, flush=True)
        info["direct"] = direct(book)
        print(name, "direct", info["direct"], flush=True)
        result[name] = {"info": info, "main": main_row, "placebo": plac}
    (out / f"recount_{'_'.join(names)}{'_s' + str(extra[0]) if extra else ''}.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
