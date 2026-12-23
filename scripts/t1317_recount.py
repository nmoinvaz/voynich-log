"""T1317: independent recount of T410's word pairs across drawing gaps."""
import argparse, csv, math, os, random, re, sys
from collections import Counter

TEXTS = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
BLIND = {
    "pages": "lang",      # lang: any page with $L A or B; rv: f<n>r/v pages only
    "comma": "split",     # split or join
    "tilde": "space",     # <~> is a plain space, a gap, or removed (drop)
    "unread": "drop",     # drop the pair, or bridge over the unreadable word
    "vocab": "subset",    # subset, or all (every paragraph line in the file)
    "space_group": "page",
    "gap_group": "rlast",  # rlast, page_rlast, page, pool, lang
    "sd": "pop",          # pop or sample
    "join": "string",     # string, or glyph (ch, sh, cth, ckh, cph, cfh are single units)
    "blank": "split",     # a space inside the text splits words, or stays in the word (keep)
}
ADOPTED = dict(BLIND, pages="rv", tilde="drop", unread="bridge", join="glyph",
               gap_group="lang", blank="keep")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CODE = {"cth": "1", "ckh": "2", "cph": "3", "cfh": "4", "ch": "5", "sh": "6"}

def low_priority():
    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = wintypes.HANDLE
        k.SetPriorityClass.argtypes = [wintypes.HANDLE, wintypes.DWORD]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)

def clean(body, conv):
    body = re.sub(r"<!.*?>", "", body)
    body = body.replace("<->", " | ")
    body = body.replace("<~>", {"gap": " | ", "space": " ", "drop": ""}[conv["tilde"]])
    body = re.sub(r"<[^>]*>", "", body)
    body = re.sub(r"\[([^\]:]*):[^\]]*\]", r"\1", body)
    body = body.replace("{", "").replace("}", "")
    if conv["comma"] == "join":
        body = body.replace(",", "")
    if conv["blank"] == "split":
        return [t for t in re.split(r"[.,\s]+", body) if t]
    body = body.replace(" | ", ".|.")
    return [t for t in re.split(r"[.,]+", body) if t]

def parse(path, conv):
    """Paragraph lines as (page, lang, file line, locus, words, gap_before)."""
    lang, out = {}, []
    with open(path, encoding="utf-8", errors="strict") as fh:
        for no, raw in enumerate(fh, 1):
            head = re.match(r"<(f[^.>]+)>\s*<!(.*)>", raw)
            if head:
                m = re.search(r"\$L=(\w)", head.group(2))
                lang[head.group(1)] = m.group(1) if m else None
                continue
            m = re.match(r"<((f[^.>]+)\.[^,>]+),.(.)[^>]*>\s*(.*)", raw.rstrip("\n"))
            if not m or m.group(3) != "P":
                continue
            locus, page, body = m.group(1), m.group(2), m.group(4)
            if conv["pages"] == "rv" and not re.fullmatch(r"f\d+[rv]\d?", page):
                continue
            words, gaps, gap = [], [], False
            for tok in clean(body, conv):
                if tok == "|":
                    gap = True
                    continue
                words.append(tok)
                gaps.append(gap and len(words) > 1)
                gap = False
            out.append((page, lang.get(page), no, locus, words, gaps))
    return out

def readable(w):
    return re.fullmatch(r"[a-z]+", w) is not None

def encode(w, conv):
    """One character per unit, so that joining strings joins unit sequences."""
    if conv["join"] == "string":
        return w
    return "".join(CODE.get(g, g) for g in GLYPH.findall(w))

def build(lines, subset, conv):
    """Vocabulary and pairs (kind, left, right, page, lang, right_last, file line)."""
    words, pairs = Counter(), []
    for page, lang, no, _locus, ws, gaps in lines:
        inside = lang is not None and lang in subset
        if inside or conv["vocab"] == "all":
            words.update(encode(w, conv) for w in ws if readable(w))
        if not inside:
            continue
        keep, gap = [], False
        for i, w in enumerate(ws):
            gap = gap or gaps[i]
            if readable(w):
                keep.append((encode(w, conv), gap, i))
                gap = False
        for (a, _, i), (b, g, j) in zip(keep, keep[1:]):
            if conv["unread"] == "drop" and j != i + 1:
                continue
            pairs.append(("gap" if g else "space", a, b, page, lang, j == len(ws) - 1, no))
    return {w for w, c in words.items() if c >= 2}, pairs

def group_key(how, pair):
    _, _, _, page, lang, last, _ = pair
    return {"page": page, "rlast": last, "page_rlast": (page, last),
            "pool": 0, "lang": lang}[how]

def grouped(pairs, how):
    groups = {}
    for p in pairs:
        g = groups.setdefault(group_key(how, p), ([], []))
        g[0].append(p[1])
        g[1].append(p[2])
    return list(groups.values())

def exact_null(groups, vocab):
    """Exact mean and variance of the joined count under within-group permutation."""
    mean, var, hit = 0.0, 0.0, {}
    for lefts, rights in groups:
        n = len(lefts)
        lc, rc = Counter(lefts), Counter(rights)
        rows, cols, total = Counter(), Counter(), 0
        for a, na in lc.items():
            for b, nb in rc.items():
                ok = hit.get((a, b))
                if ok is None:
                    ok = hit[(a, b)] = (a + b) in vocab
                if ok:
                    rows[a] += nb
                    cols[b] += na
                    total += na * nb
        mean += total / n
        if n > 1:
            sr = sum(lc[a] * r * r for a, r in rows.items())
            sc = sum(rc[b] * c * c for b, c in cols.items())
            var += (total - sr / n - sc / n + total * total / (n * n)) / (n - 1)
    return mean, var

def draw(groups, vocab, draws, seed):
    rng = random.Random(seed)
    work = [(l, list(r)) for l, r in groups]
    out = []
    for _ in range(draws):
        hits = 0
        for lefts, rights in work:
            rng.shuffle(rights)
            for a, b in zip(lefts, rights):
                if a + b in vocab:
                    hits += 1
        out.append(hits)
    return out

def summarize(obs, hits, n, sd_kind):
    """Null mean, excess, z and the jackknife SE of the last two."""
    b = len(hits)
    s1, s2 = sum(hits), sum(h * h for h in hits)
    ddof = 1 if sd_kind == "sample" else 0

    def zof(t1, t2, m):
        mean = t1 / m
        v = (t2 - m * mean * mean) / (m - ddof)
        return (obs - mean) / math.sqrt(v) if v > 0 else 0.0

    loo = [zof(s1 - h, s2 - h * h, b - 1) for h in hits]
    bar = sum(loo) / b
    se_z = math.sqrt((b - 1) / b * sum((x - bar) ** 2 for x in loo))
    mean = s1 / b
    se_ex = math.sqrt(sum((h - mean) ** 2 for h in hits) / (b - 1) / b) / n
    return mean / n, (obs - mean) / n, zof(s1, s2, b), se_ex, se_z

def rows(dl, conv, draws=1000, seed=1, only=None):
    out = []
    for text, fname in TEXTS.items():
        lines = parse(os.path.join(dl, fname), conv)
        for subset in ("AB", "A", "B"):
            if only and (text, subset) not in only:
                continue
            vocab, pairs = build(lines, subset, conv)
            for kind in ("gap", "space"):
                kp = [p for p in pairs if p[0] == kind]
                groups = grouped(kp, conv[kind + "_group"])
                obs = sum((p[1] + p[2]) in vocab for p in kp)
                n = len(kp)
                em, ev = exact_null(groups, vocab)
                row = {"text": text, "subset": subset, "kind": kind, "pairs": n,
                       "joined_n": obs, "joined": obs / n, "exact_null": em / n,
                       "exact_excess": (obs - em) / n,
                       "exact_z": (obs - em) / math.sqrt(ev) if ev > 0 else 0.0}
                if draws:
                    hits = draw(groups, vocab, draws, f"t1317:{text}:{subset}:{kind}:{seed}")
                    keys = ("null", "excess", "z", "se_excess", "se_z")
                    row.update(zip(keys, summarize(obs, hits, n, conv["sd"])))
                out.append(row)
    return out

def write_csv(path, data):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        for r in data:
            w.writerow({k: f"{v:.6f}" if isinstance(v, float) else v for k, v in r.items()})

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dl")
    ap.add_argument("out")
    ap.add_argument("--set", action="append", default=[], metavar="K=V")
    ap.add_argument("--blind", action="store_true", help="the readings fixed in plan.md")
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    low_priority()
    conv = dict(BLIND if args.blind else ADOPTED)
    for kv in args.set:
        k, v = kv.split("=")
        assert k in conv, k
        conv[k] = v
    data = rows(args.dl, conv, args.draws, args.seed)
    assert all(r["pairs"] for r in data)
    write_csv(args.out, data)
    for r in data:
        print(" ".join(f"{k}={v:.5f}" if isinstance(v, float) else f"{k}={v}" for k, v in r.items()))

if __name__ == "__main__":
    main()
