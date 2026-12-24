"""T1578 stage 2: Gaskell-Bowern measures and classifier under the reviewed code's conventions (own code, stdlib only).
usage: python3 -I -B t1578_cls.py DL OUT REPLAY STAGE      STAGE: gate | score
"""
import sys, os, re, math, json, random, csv, zipfile, zlib, string, unicodedata
from collections import Counter, defaultdict, deque
from functools import lru_cache
from multiprocessing import Pool

DL, OUT, REPLAY, STAGE = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
os.makedirs(OUT, exist_ok=True)

NAMES = ("wordlen_mean wordlen_std wordlen_skew wordlen_unique_mean wordlen_unique_std wordlen_unique_skew wordlen_autocorr "
         "wordunique_mean wordunique_std wordunique_skew wordchange_mean wordchange_std wordchange_skew worddist_max worddist_shape "
         "wordbias_mean wordbias_std wordbias_skew wordbias_lines_mean wordbias_lines_std wordbias_lines_skew chardist_max chardist_shape "
         "ngramdist_max ngramdist_shape charbias_mean charbias_std charbias_skew charbias_words_mean charbias_words_std charbias_words_skew "
         "unique_words repeated_words tripled_words unique_chars repeated_chars tripled_chars unique_ngrams entropy compression zipf "
         "flipped_pairs").split()
WORDS, DRAWS = 200, 100
FOLD = str.maketrans({"æ": "ae", "Æ": "AE", "œ": "oe", "Œ": "OE", "ø": "o", "Ø": "O", "þ": "th", "Þ": "Th", "ð": "d", "Ð": "D", "đ": "d",
                      "ł": "l", "Ł": "L", "ß": "ss", "ı": "i", "ʼ": "'", "’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "--",
                      "…": "...", "ƿ": "w", "ʻ": "'", "«": "<<", "»": ">>", "﻿": "", "\xa0": " "})


def fold(t):
    t = unicodedata.normalize("NFKD", t.translate(FOLD))
    return "".join(c for c in t if not unicodedata.combining(c))


def clean(raw, voynich=False, digits=False):
    out = []
    for l in raw:
        l = fold(l.strip())
        l = "".join(c for c in l if ord(c) < 128)
        if not voynich:
            l = l.lower().translate(str.maketrans("", "", string.punctuation))
        if not digits:
            l = re.sub(r"\d+", "", l)
        out.append("" if l == "__________" else l)
    return out


def mean(v):
    return sum(v) / len(v)


def sd1(v):
    m = mean(v)
    return (sum((x - m) ** 2 for x in v) / (len(v) - 1)) ** 0.5 if len(v) > 1 else float("nan")


def skew(v):
    m = mean(v)
    s = sum((x - m) ** 2 for x in v) / len(v)
    return (sum((x - m) ** 3 for x in v) / len(v)) / s ** 1.5 if s > 0 else float("nan")


@lru_cache(maxsize=None)
def lev(a, b):
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def draw(lines, rnd, size=WORDS):
    n, out = 0, []
    while n < size:
        for t in range(rnd.randint(0, len(lines)), len(lines)):
            out.append(lines[t])
            n += len(lines[t].split(" "))
            if n >= size:
                break
    return out, n


def spread(values, weights):
    x = []
    for v, w in zip(values, weights):
        x.extend([v] * w)
    return [mean(x), sd1(x), skew(x)]


def variation(heat):
    out = []
    for h in heat:
        m = mean(h)
        out.append(sd1(h) / m)
    return out


def entropy_rate(lines):
    stats, model, buf = Counter(), defaultdict(Counter), deque(maxlen=2)
    for l in lines:
        for c in l.lower().strip() + " ":
            p = tuple(buf)
            buf.append(c)
            if len(p) == 2:
                stats[p] += 1
                model[p][c] += 1
    tot = sum(stats.values())
    h = 0.0
    for p in sorted(model):
        m = model[p]
        h += -sum(v / stats[p] * math.log2(v / stats[p]) for v in m.values()) * stats[p]
    return h / tot


def measures(lines, num_words):
    rows = [[w for w in l.split(" ") if w] for l in lines]
    doc = [w for r in rows for w in r]
    bank = Counter()
    in_line, in_doc = {}, {}
    for i, r in enumerate(rows):
        for j, w in enumerate(r):
            bank[w] += 1
            in_line.setdefault(w, [0] * 5)[math.floor(j / len(r) * 5)] += 1
            in_doc.setdefault(w, [0] * 5)[math.floor(i / len(rows) * 5)] += 1
    types = list(in_line)
    cnt = [bank[w] for w in types]
    L = [float(len(w)) for w in doc]
    U = [float(len(w)) for w in types]
    mL = mean(L)
    z = [x - mL for x in L]
    n = len(z)
    near = [0.0] * n
    near[0], near[-1] = z[1], z[-2]
    for i in range(1, n - 1):
        near[i] = (z[i - 1] + z[i + 1]) / 2
    auto = sum(a * b for a, b in zip(z, near)) / sum(a * a for a in z)
    nt = len(types)
    uniq = [lev(types[a], types[b]) / U[a] for a in range(nt) for b in range(a, nt)]
    um = mean(uniq)
    at = {w: i for i, w in enumerate(types)}
    ids = [at[w] for w in doc]
    change = [1.0] + [lev(types[ids[i]], types[ids[i - 1]]) / U[ids[i]] for i in range(1, len(ids)) if ids[i] != ids[i - 1]]
    change = [c / um for c in change]
    big = set(zip(doc, doc[1:]))
    repeats = sum(x == y for x, y in zip(doc, doc[1:]))
    triples = sum(x == y == q for x, y, q in zip(doc, doc[1:], doc[2:]))
    flips = sum((y, x) in big for x, y in zip(doc, doc[1:]))
    chars = Counter("".join(doc))
    nc = sum(chars.values())
    cr = ct = 0
    last2 = ""
    for w in doc:
        last = ""
        for c in w:
            if c == last:
                cr += 1
                ct += last == last2
            last2, last = last, c
    grams, heat_w, heat_l = Counter(), {}, {}
    for w in types:
        for i in range(len(w)):
            for k in (1, 2, 3):
                if i + k <= len(w):
                    g = w[i:i + k]
                    grams[g] += bank[w]
                    if k == 1:
                        heat_w.setdefault(g, [0] * 5)[round(i / len(w) * 4)] += 1
    for l in lines:
        for i, c in enumerate(l):
            if c != " ":
                heat_l.setdefault(c, [0] * 10)[round(i / len(l) * 9)] += 1
    letters = list(heat_w)
    wt = [grams[c] for c in letters]
    top = sorted(cnt, reverse=True)[:25]
    cs = sorted(chars.values(), reverse=True)
    cs = [v / nc for v in cs]
    gs = sorted(grams.values(), reverse=True)
    half = top[:int(len(top) / 2)]
    nh = len(half)
    z1 = 1 - sum(math.log(h / half[-1]) for h in half) / nh
    z2 = .5 - sum(half[-1] / h for h in half) / nh
    s = " ".join(doc)
    return [mL, sd1(L), skew(L), mean(U), sd1(U), skew(U), auto,
            um, sd1(uniq), skew(uniq), mean(change), sd1(change), skew(change), float(top[0]), mean(top) - min(top),
            *spread(variation([in_line[w] for w in types]), cnt), *spread(variation([in_doc[w] for w in types]), cnt),
            cs[0], mean(cs) - min(cs), float(gs[0]), mean(gs) - min(gs),
            *spread(variation([heat_l[c] for c in letters]), wt), *spread(variation([heat_w[c] for c in letters]), wt),
            float(len(types)), repeats / num_words, triples / num_words, float(len(chars)), cr / nc, ct / nc, float(len(grams)),
            entropy_rate(lines), len(zlib.compress(s.encode(), 9)) / len(s),
            4 * nh * (z1 ** 2 + 6 * z1 * z2 + 12 * z2 ** 2), flips / num_words]


def table(lines, seed, draws=DRAWS):
    rnd = random.Random(seed)
    rows = [measures(*draw(lines, rnd)) for _ in range(draws)]
    return [mean([r[j] for r in rows]) for j in range(42)], [sd1([r[j] for r in rows]) / math.sqrt(draws) for j in range(42)]


def runs(lines, size=WORDS):
    out, cur, n = [], [], 0
    for l in lines:
        k = len(l.split())
        if not k:
            continue
        cur.append(" ".join(l.split()))
        n += k
        if n >= size:
            out.append((cur, n))
            cur, n = [], 0
    return out


def job(a):
    key, lines, seed = a
    return key, table(lines, seed)


# ---------------------------------------------------------------- data
def published():
    rows = list(csv.reader(open(os.path.join(DL, "gaskell", "repo", "results", "metrics_paperv1.csv"), encoding="utf-8")))
    assert rows[0][1:] == NAMES
    return {r[0]: [float(v) for v in r[1:]] for r in rows[1:]}, {r[0]: r[1:] for r in rows[1:]}


def zip_texts(name):
    out = {}
    with zipfile.ZipFile(os.path.join(DL, "gaskell", "repo", "data", name)) as f:
        for n in f.namelist():
            if n.endswith(".txt"):
                stem = os.path.basename(n)[:-4]
                raw = f.read(n).decode("utf-8", errors="replace").split("\n")
                if raw and raw[-1] == "":
                    raw.pop()
                out[stem] = raw
    return out


def zl_lines():
    meta, out = {}, []
    HEAD = re.compile(r"<(f\d+[rv]\d?)>\s*<!(.*)>")
    LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&/!]?)(P\w?)>\s*(.*)")
    for raw in open(os.path.join(DL, "ivtff", "ZL3b-n.txt"), encoding="utf-8"):
        h = HEAD.match(raw)
        if h:
            meta[h.group(1)] = dict(re.findall(r"\$(\w)=(\w+)", h.group(2)))
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m.group(5)).replace("<->", ".")
        t = re.sub(r"<[^>]*>", "", t)
        t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        words = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if words:
            out.append((meta.get(m.group(1), {}).get("L"), words))
    return out


# ---------------------------------------------------------------- forest
def build(X, lab, idx, mtry, rng, nf):
    n = len(idx)
    c1 = sum(lab[i] for i in idx)
    if c1 == 0 or c1 == n or n < 2:
        return ("leaf", 1 if 2 * c1 > n else (0 if 2 * c1 < n else rng.randint(0, 1)))
    feats = rng.sample(range(nf), mtry)
    best = None
    g = lambda c, k: 2 * (c / k) * (1 - c / k) if k else 0.0
    parent = g(c1, n) * n
    for f in feats:
        order = sorted(idx, key=lambda i: X[i][f])
        left1 = 0
        for k in range(1, n):
            left1 += lab[order[k - 1]]
            a, b = X[order[k - 1]][f], X[order[k]][f]
            if a == b:
                continue
            imp = g(left1, k) * k + g(c1 - left1, n - k) * (n - k)
            if best is None or imp < best[0]:
                best = (imp, f, (a + b) / 2)
    if best is None or best[0] >= parent - 1e-12:
        return ("leaf", 1 if 2 * c1 > n else (0 if 2 * c1 < n else rng.randint(0, 1)))
    _, f, t = best
    return ("node", f, t, build(X, lab, [i for i in idx if X[i][f] <= t], mtry, rng, nf),
            build(X, lab, [i for i in idx if X[i][f] > t], mtry, rng, nf))


def pred(tree, x):
    while tree[0] == "node":
        tree = tree[3] if x[tree[1]] <= tree[2] else tree[4]
    return tree[1]


def train_forest(P, ntree=5000, seed=1578):
    names = [n for n in P if not n.startswith("Voynichese")]
    X = [P[n] for n in names]
    lab = [0 if n.startswith("Gibberish") else 1 for n in names]
    rng = random.Random(seed)
    trees = []
    for _ in range(ntree):
        boot = [rng.randrange(len(names)) for _ in names]
        trees.append(build(X, lab, boot, 6, rng, 42))
    return trees


def share(trees, x):
    return sum(pred(t, x) for t in trees) / len(trees)


# ---------------------------------------------------------------- stages
def stage_gate(pool):
    P, Pd = published()
    texts = {}
    for n, raw in zip_texts("voynichese.zip").items():
        texts[n] = clean(raw, voynich=True, digits=(n == "Voynichese - v101"))
    for n, raw in zip_texts("gibberish_transcriptions.zip").items():
        texts[n] = clean(raw)
    names = sorted(n for n in texts if n in P)
    res = dict(pool.imap_unordered(job, [(n, texts[n], 1578 + i) for i, n in enumerate(names)], chunksize=1))
    per = {}
    for j, f in enumerate(NAMES):
        ok, fails = 0, []
        for n in names:
            m, se = res[n][0][j], res[n][1][j]
            dig = Pd[n][j]
            dec = len(dig.split(".")[1]) if "." in dig else 0
            tol = 4 * math.sqrt(2) * se + .5 * 10 ** -dec
            if abs(m - P[n][j]) <= tol:
                ok += 1
            else:
                fails.append(n)
        per[f] = dict(passed=ok, of=len(names), failing=fails[:6])
    out = dict(texts=len(names), per_measure=per, n_measures_ok=sum(1 for v in per.values() if v["passed"] >= 41),
               values={n: res[n] for n in names})
    json.dump(out, open(os.path.join(OUT, "stage2_features_gate.json"), "w"), sort_keys=True)
    json.dump({k: v for k, v in out.items() if k != "values"}, open(os.path.join(OUT, "stage2_features_gate_summary.json"), "w"), sort_keys=True, indent=1)
    print("measures ok", out["n_measures_ok"], "of 42")


def stage_score(pool):
    P, _ = published()
    trees = train_forest(P)
    texts = {}
    for s in (19, 1, 2, 3, 4, 5, 6, 7, 8, 9):
        texts["self %d" % s] = [" ".join("".join(w) for w in json.loads(l)) for l in open(os.path.join(REPLAY, "selfcite_seed%d.lines.jsonl" % s))]
    V = {"Voynich A": [], "Voynich B": []}
    for lang, words in zl_lines():
        if lang in ("A", "B"):
            V["Voynich " + lang].append(" ".join(words))
    texts.update(V)
    blocks = {}
    for n in ("Voynich A", "Voynich B"):
        for i, (b, k) in enumerate(runs(texts[n], 2000)):
            blocks["%s|block %d" % (n, i)] = b
    jobs = []
    REPEATS = 5
    for r in range(REPEATS):
        for i, (n, t) in enumerate(sorted(texts.items())):
            jobs.append(("%s|r%d" % (n, r), t, 1578 + 1000 * r + i))
    for i, (n, t) in enumerate(sorted(blocks.items())):
        jobs.append(("%s|r0" % n, t, 1578 + i))
    res = dict(pool.imap_unordered(job, jobs, chunksize=1))
    out = {"ntree": len(trees), "scores": {}, "voynich_words": {n: sum(len(l.split()) for l in v) for n, v in V.items()}}
    for n in list(texts) + list(blocks):
        reps = [share(trees, res["%s|r%d" % (n, r)][0]) for r in range(REPEATS if n in texts else 1)]
        out["scores"][n] = reps
    json.dump(out, open(os.path.join(OUT, "stage2_classifier_scores.json"), "w"), sort_keys=True, indent=1)


if __name__ == "__main__":
    with Pool(4) as pool:
        {"gate": stage_gate, "score": stage_score}[STAGE](pool)
