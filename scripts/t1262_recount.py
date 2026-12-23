import argparse, csv, json, math, random, re, sys
from collections import Counter
from pathlib import Path

SEVEN = [("y", "o"), ("y", "d"), ("o", "q"), ("d", "q"), ("s", "q"), ("q", "C"), ("q", "H")]
CLASSES = ["q", "C", "H", "o", "d", "y", "s", "t", "k", "p", "f", "X"]
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
REPS, DRAWS, BOOT, TRIALS = 20, 10000, 2000, 20


# conventions read from the reviewed code after the own counts were committed
REVIEWED = {"lang": True, "alpha": True, "tilde": True, "bench": True, "atstart": True, "skipempty": True, "pageid": True,
            "firstgap": True}
OWN = {k: False for k in REVIEWED}


def words(text, opts):
    text = text.replace("<~>", "" if opts["tilde"] else ".")
    text = re.sub(r"<!.*?>|<%>|<\$>", "", text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("{", "").replace("}", "")
    if not opts["alpha"]:
        text = re.sub(r"@\d+;", "?", text)
    found = [w for w in re.split(r"[.,\s]+", text) if w]
    return [w for w in found if re.fullmatch("[a-z]+", w)] if opts["alpha"] else found


def cls(word, opts=OWN):
    bench = re.match("c([ktpf])h", word)
    if opts["bench"] and bench:
        return bench.group(1)
    if word.startswith("ch"):
        return "C"
    if word.startswith("sh"):
        return "H"
    return word[0] if word[0] in "qodystkpf" else "X"


def line_pairs(path, opts):
    """List of (page, upper line segments, lower line segments)."""
    out, page, prev, lang = [], None, None, set()
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<([^.>,]+)>", raw)
        if head:
            page, prev = head.group(1), None
            if re.search(r"\$L=[AB]", raw):
                lang.add(page)
            continue
        m = re.match(r"<([^.>]+)\.[^,>]+,(.)P\w?>\s*(.*)", raw)
        if not m or (opts["lang"] and page not in lang):
            continue
        if opts["pageid"] and not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        text = m.group(3)
        segs = [words(s, opts) for s in text.split("<->")]
        if opts["skipempty"] and not any(segs):
            continue
        if "<%>" in text or (opts["atstart"] and m.group(2) == "@"):
            prev = None
        if prev is not None:
            out.append((page, prev, segs))
        prev = None if "<$>" in text else segs
    return out


def split(segs, opts):
    """(last word before the first gap, first word after it), or None."""
    if not opts["firstgap"]:
        return (segs[0][-1], segs[1][0]) if len(segs) > 1 and segs[0] and segs[1] else None
    before = None
    for i, s in enumerate(segs):
        if before and i and s:
            return before, s[0]
        if s:
            before = s[-1]
    return None


def units(pairs, opts):
    post, last, pages = [], [], set()
    for page, a, b in pairs:
        sa, sb = split(a, opts), split(b, opts)
        if sa and sb:
            pages.add(page)
            post.append((page, cls(sa[1], opts), cls(sb[1], opts)))
            last.append((page, cls(sa[1], opts), cls(sb[0], opts)))
    openers = []
    for page, a, b in pairs:
        wa, wb = [w for s in a for w in s], [w for s in b for w in s]
        if page in pages and wa and wb:
            openers.append((page, cls(wa[0], opts), cls(wb[0], opts)))
    return {"post": post, "openers": openers, "last": last}


def by_page(rows):
    d = {}
    for page, a, b in rows:
        up, low = d.setdefault(page, ([], []))
        up.append(a)
        low.append(b)
    return list(d.values())


SET = set(SEVEN)


def total(up, low):
    return sum((a, b) in SET for a, b in zip(up, low))


def expected(up, low, keys):
    cu, cl = Counter(up), Counter(low)
    return sum(cu[a] * cl[b] for a, b in keys) / len(up)


def percentile(xs, q):
    xs = sorted(xs)
    h = (len(xs) - 1) * q / 100
    i = int(h)
    j = min(i + 1, len(xs) - 1)
    return xs[i] + (h - i) * (xs[j] - xs[i])


def null_draws(pages, rng):
    work = [(up, list(low)) for up, low in pages]
    out = []
    for _ in range(DRAWS):
        t = 0
        for up, low in work:
            rng.shuffle(low)
            for a, b in zip(up, low):
                if (a, b) in SET:
                    t += 1
        out.append(t)
    return out


def interval(pages, rng):
    oe = [(total(u, l), expected(u, l, SEVEN)) for u, l in pages]
    out = []
    for _ in range(BOOT):
        pick = rng.choices(oe, k=len(oe))
        out.append(sum(o for o, _ in pick) / sum(e for _, e in pick))
    return percentile(out, 2.5), percentile(out, 97.5)


def mean_sd(xs):
    m = sum(xs) / len(xs)
    return [m, math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))]


def score(rows, name):
    pages = by_page(rows)
    obs = sum(total(u, l) for u, l in pages)
    exp = sum(expected(u, l, SEVEN) for u, l in pages)
    res = {"pairs": len(rows), "pages": len(pages), "O": obs, "E": exp, "OE": obs / exp}
    ps, los, his, sds, cuts, means = [], [], [], [], [], []
    for r in range(REPS):
        draws = null_draws(pages, random.Random(f"{name}-null-{r}"))
        ps.append((1 + sum(d >= obs for d in draws)) / (DRAWS + 1))
        means.append(sum(draws) / DRAWS)
        sds.append(mean_sd(draws)[1])
        cuts.append(next(t for t in range(len(rows) + 2)
                         if (1 + sum(d >= t for d in draws)) / (DRAWS + 1) < .05))
        lo, hi = interval(pages, random.Random(f"{name}-boot-{r}"))
        los.append(lo)
        his.append(hi)
    res.update(p=mean_sd(ps), lo=mean_sd(los), hi=mean_sd(his), sd=mean_sd(sds),
               cut=mean_sd(cuts), nullmean=mean_sd(means))
    per = {}
    for k in SEVEN:
        per[">".join(k)] = [sum((a, b) == k for _, a, b in rows),
                            sum(expected(u, l, [k]) for u, l in pages)]
    same = {}
    for c in CLASSES:
        same[c] = [sum(a == c == b for _, a, b in rows),
                   sum(expected(u, l, [(c, c)]) for u, l in pages)]
    res.update(per=per, same=same)
    return res


def plant(pages, target, rng):
    work = [(up, list(low)) for up, low in pages]
    for _, low in work:
        rng.shuffle(low)
    t = sum(total(u, l) for u, l in work)
    while t < target:
        moves = []
        for up, low in work:
            for i in range(len(low)):
                for j in range(i + 1, len(low)):
                    gain = (((up[i], low[j]) in SET) + ((up[j], low[i]) in SET)
                            - ((up[i], low[i]) in SET) - ((up[j], low[j]) in SET))
                    if gain > 0 and t + gain <= target:
                        moves.append((low, i, j, gain))
        if not moves:
            break
        low, i, j, gain = rng.choice(moves)
        low[i], low[j] = low[j], low[i]
        t += gain
    return t


def gate(rows, name, planter):
    pages = by_page(rows)
    exp = sum(expected(u, l, SEVEN) for u, l in pages)
    target = round(1.37 * exp)
    det, false, done = [], [], []
    for r in range(REPS):
        draws = null_draws(pages, random.Random(f"{name}-gatenull-{r}"))
        hist = Counter(draws)

        def p(t):
            return (1 + sum(n for d, n in hist.items() if d >= t)) / (DRAWS + 1)

        rng = random.Random(f"{name}-plant-{r}")
        planted = [planter(pages, target, rng) for _ in range(TRIALS)]
        done.append(sum(t == target for t in planted))
        det.append(sum(p(t) < .05 for t in planted))
        plain = []
        for _ in range(TRIALS):
            work = [(u, list(l)) for u, l in pages]
            for _, low in work:
                rng.shuffle(low)
            plain.append(p(sum(total(u, l) for u, l in work)))
        false.append(sum(x < .05 for x in plain))
    return {"pairs": len(rows), "pages": len(pages), "E": exp, "target": target,
            "completed": mean_sd(done), "detected": mean_sd(det), "false": mean_sd(false)}


def fixture():
    text = "<%>ab,cd.[e:f]g.{c'h}@12;<!x.y>z<~>q<$>"
    assert words(text, OWN) == ["ab", "cd", "eg", "c'h?z", "q"]
    assert words(text, REVIEWED) == ["ab", "cd", "eg"]
    assert [cls(w) for w in ["chol", "shy", "cthy", "qo", "a"]] == ["C", "H", "X", "q", "X"]
    assert cls("cthy", REVIEWED) == "t"
    assert split([[], ["a"], ["b"]], REVIEWED) == ("a", "b") and split([[], ["a"], ["b"]], OWN) is None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--conv", choices=["own", "reviewed"], default="reviewed")
    ap.add_argument("--data", default=str(Path.home() / "Source/voynich-log/dl/ivtff"))
    args = ap.parse_args()
    fixture()
    opts = OWN if args.conv == "own" else REVIEWED
    res = {}
    for name, f in FILES.items():
        u = units(line_pairs(Path(args.data) / f, opts), opts)
        res[name] = {k: score(v, f"{name}-{k}") for k, v in u.items()}
        res[name]["gate"] = gate(u["post"], name, plant)
    Path(args.out).write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")
    for name, r in res.items():
        for k, v in r.items():
            print(name, k, {a: b for a, b in v.items() if a not in ("per", "same")})


if __name__ == "__main__":
    main()
