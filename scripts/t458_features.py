"""T458: the 42 text measures of Gaskell & Bowern (CEUR 3313 paper 4), rewritten from their stats.py.
draw() repeats their sampler, wrapping included. measures() scores one draw. table() averages over draws."""
import math, random, re, string, unicodedata, zipfile, zlib
from collections import Counter, defaultdict, deque
from pathlib import Path
import numpy as np

NAMES = ("wordlen_mean wordlen_std wordlen_skew wordlen_unique_mean wordlen_unique_std wordlen_unique_skew wordlen_autocorr "
         "wordunique_mean wordunique_std wordunique_skew wordchange_mean wordchange_std wordchange_skew worddist_max worddist_shape "
         "wordbias_mean wordbias_std wordbias_skew wordbias_lines_mean wordbias_lines_std wordbias_lines_skew chardist_max chardist_shape "
         "ngramdist_max ngramdist_shape charbias_mean charbias_std charbias_skew charbias_words_mean charbias_words_std charbias_words_skew "
         "unique_words repeated_words tripled_words unique_chars repeated_chars tripled_chars unique_ngrams entropy compression zipf "
         "flipped_pairs").split()
WORDS, DRAWS = 200, 100
FOLD = str.maketrans({"æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE", "ø": "o", "Ø": "O", "þ": "th", "Þ": "Th", "ð": "d", "Ð": "D", "đ": "d", "ł": "l",
                      "Ł": "L", "ß": "ss", "ı": "i", "ʼ": "'", "’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "--", "…": "...", "ƿ": "w", "ʻ": "'", "«": "<<", "»": ">>", "\ufeff": "", "\xa0": " "})


def ascii_fold(t):
    t = unicodedata.normalize("NFKD", t.translate(FOLD))
    return "".join(c for c in t if not unicodedata.combining(c))


def clean(raw, voynich=False, digits=False):
    """Their cleaning. Returns (lines, share of letters that are not Latin)."""
    out, bad, n = [], 0, 0
    for l in raw:
        l = ascii_fold(l.strip()); n += sum(c.isalpha() for c in l); bad += sum(c.isalpha() and ord(c) > 127 for c in l)
        l = "".join(c for c in l if ord(c) < 128)
        if not voynich: l = l.lower().translate(str.maketrans("", "", string.punctuation))
        if not digits: l = re.sub(r"\d+", "", l)
        out.append("" if l == "__________" else l)
    return out, bad / max(n, 1)


def draw(lines, rnd, size=WORDS):
    n, out = 0, []
    while n < size:
        for t in range(rnd.randint(0, len(lines)), len(lines)):
            out.append(lines[t]); n += len(lines[t].split(" "))
            if n >= size: break
    return out, n


def std(x): return float(np.std(x, ddof=1))


def skew(x):
    x = np.asarray(x, float); d = x - x.mean(); s = (d * d).mean()
    return float((d ** 3).mean() / s ** 1.5) if s > 0 else float("nan")


def distances(a, b):
    """Edit distance for rows of a against rows of b (0-padded letter codes)."""
    la, lb = (a > 0).sum(1), (b > 0).sum(1); W = b.shape[1]; rows = np.arange(len(a))
    prev = np.tile(np.arange(W + 1), (len(a), 1)); out = np.where(la == 0, lb, 0)
    for i in range(1, a.shape[1] + 1):
        cur = np.empty_like(prev); cur[:, 0] = i
        step = prev[:, :-1] + (a[:, i - 1:i] != b); up = prev[:, 1:] + 1; best = np.minimum(step, up)
        for j in range(1, W + 1): cur[:, j] = np.minimum(best[:, j - 1], cur[:, j - 1] + 1)
        prev = cur; done = la == i; out[done] = cur[rows[done], lb[done]]
    return out


def codes(words):
    W = max(map(len, words)); m = np.zeros((len(words), W), np.int32)
    for i, w in enumerate(words): m[i, :len(w)] = [ord(c) for c in w]
    return m


def rate(lines):
    stats, model, buf = Counter(), defaultdict(Counter), deque(maxlen=2)
    for l in lines:
        for c in l.lower().strip() + " ":
            p = tuple(buf); buf.append(c)
            if len(p) == 2: stats[p] += 1; model[p][c] += 1
    h = sum(-sum(v / stats[p] * math.log2(v / stats[p]) for v in m.values()) * stats[p] for p, m in model.items())
    return h / sum(stats.values())


def variation(heat): h = np.asarray(heat, float); return np.std(h, axis=1, ddof=1) / h.mean(1)


def spread(values, weights):
    x = np.repeat(values, weights); return [float(x.mean()), std(x), skew(x)]


def measures(lines, num_words):
    rows = [[w for w in l.split(" ") if w] for l in lines]; doc = [w for r in rows for w in r]
    bank = Counter(); in_line, in_doc = {}, {}
    for i, r in enumerate(rows):
        for j, w in enumerate(r):
            bank[w] += 1; in_line.setdefault(w, [0] * 5)[math.floor(j / len(r) * 5)] += 1
            in_doc.setdefault(w, [0] * 5)[math.floor(i / len(rows) * 5)] += 1
    types = list(in_line); cnt = np.array([bank[w] for w in types]); L = np.array([len(w) for w in doc], float); U = np.array([len(w) for w in types], float)
    z = L - L.mean(); near = np.empty_like(z); near[0], near[-1] = z[1], z[-2]; near[1:-1] = (z[:-2] + z[2:]) / 2
    M = codes(types); a, b = np.triu_indices(len(types)); uniq = distances(M[a], M[b]) / U[a]; um = uniq.mean()
    at = {w: i for i, w in enumerate(types)}; ids = np.array([at[w] for w in doc]); ch = np.nonzero(ids[1:] != ids[:-1])[0] + 1
    change = np.concatenate([[1.0], distances(M[ids[ch]], M[ids[ch - 1]]) / U[ids[ch]]]) / um
    big = set(zip(doc, doc[1:]))
    repeats = sum(x == y for x, y in zip(doc, doc[1:]))
    triples = sum(x == y == z_ for x, y, z_ in zip(doc, doc[1:], doc[2:]))
    flips = sum((y, x) in big for x, y in zip(doc, doc[1:]))
    chars = Counter("".join(doc)); nc = sum(chars.values()); cr = ct = 0; last2 = ""
    for w in doc:
        last = ""
        for c in w:
            if c == last:
                cr += 1; ct += last == last2
            last2, last = last, c
    grams, heat_w, heat_l = Counter(), {}, {}
    for w in types:
        for i in range(len(w)):
            for k in (1, 2, 3):
                if i + k <= len(w):
                    g = w[i:i + k]; grams[g] += bank[w]
                    if k == 1: heat_w.setdefault(g, [0] * 5)[round(i / len(w) * 4)] += 1
    for l in lines:
        for i, c in enumerate(l):
            if c != " ": heat_l.setdefault(c, [0] * 10)[round(i / len(l) * 9)] += 1
    letters = list(heat_w); wt = [grams[c] for c in letters]
    top = np.array(sorted(cnt, reverse=True)[:25], float); cs = np.array(sorted(chars.values(), reverse=True)) / nc; gs = np.array(sorted(grams.values(), reverse=True), float)
    half = top[:int(len(top) / 2)]; n = len(half)
    z1 = 1 - np.log(half / half[-1]).sum() / n; z2 = .5 - (half[-1] / half).sum() / n
    s = " ".join(doc)
    return [L.mean(), std(L), skew(L), U.mean(), std(U), skew(U), float((z * near).sum() / (z * z).sum()),
            um, std(uniq), skew(uniq), change.mean(), std(change), skew(change), top[0], top.mean() - top.min(),
            *spread(variation([in_line[w] for w in types]), cnt), *spread(variation([in_doc[w] for w in types]), cnt),
            cs[0], cs.mean() - cs.min(), gs[0], gs.mean() - gs.min(),
            *spread(variation([heat_l[c] for c in letters]), wt), *spread(variation([heat_w[c] for c in letters]), wt),
            len(types), repeats / num_words, triples / num_words, len(chars), cr / nc, ct / nc, len(grams), rate(lines),
            len(zlib.compress(s.encode(), 9)) / len(s), 4 * n * (z1 ** 2 + 6 * z1 * z2 + 12 * z2 ** 2), flips / num_words]


def table(lines, seed, draws=DRAWS):
    rnd = random.Random(seed)
    return np.mean([measures(*draw(lines, rnd)) for _ in range(draws)], axis=0)


def runs(lines, size=WORDS):
    """Non-overlapping runs of whole lines with at least `size` words, blank lines dropped."""
    out, cur, n = [], [], 0
    for l in lines:
        k = len(l.split())
        if not k: continue
        cur.append(" ".join(l.split())); n += k
        if n >= size: out.append((cur, n)); cur, n = [], 0
    return out


def corpus(dl):
    """{name: raw lines} for the authors' gibberish, meaningful and Voynich files."""
    out = {}
    for z in ("gibberish_transcriptions", "meaningful", "voynichese"):
        with zipfile.ZipFile(Path(dl) / f"gaskell/repo/data/{z}.zip") as f:
            for n in f.namelist():
                stem = Path(n).name[:-4]
                if n.endswith(".txt") and " - " in stem: out[stem] = f.read(n).decode("utf-8", errors="replace").split("\n")
    for k, v in out.items():
        if v and v[-1] == "": v.pop()
    return out
