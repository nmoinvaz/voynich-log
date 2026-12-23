"""Stdlib recount of T582. Usage: t1221_recount.py blind|judged|reps|toggles DL OUT"""
import ctypes, html, json, math, random, re, sys, unicodedata
from collections import Counter
from pathlib import Path

W = 40
UNIT = math.lcm(*range(1, 2 * W + 1))
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# blind-pass conventions: T582's plan, plus my T1165 notes on T575's parse
CONV = dict(word_filter="az", comma_split=True, alt=0, at_starts_para=True,
            across_prev="same_page", body="not_last", a_offset="randrange",
            merge=True, pct="linear", pages="any", empty_lines="keep", tilde="gap",
            latin_tok="space", pool=0, width="global", b_order="layout")

# as read from T582's and T575's scripts after the blind pass was pushed
JUDGED = dict(CONV, pages="rv", empty_lines="drop", tilde="join", latin_tok="letters",
              pool=60000, width="paragraph", b_order="largest_first")


def low_priority():
    if sys.platform == "win32":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)


def voynich(path, conv):
    """pages in file order: (name, lang, section, [paragraph = [line = [words]]])"""
    pages, cur = [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        page_re = r"f\d+[rv]\d?" if conv["pages"] == "rv" else r"f[0-9A-Za-z]+"
        head = re.match(r"<(f[0-9A-Za-z]+)>\s+<!(.*)>", raw)
        if head:
            tags = dict(re.findall(r"\$(\w)=(\w+)", head.group(2)))
            cur = (head.group(1), tags.get("L"), tags.get("I"), [])
            pages.append(cur)
            continue
        m = re.match(r"<(f[0-9A-Za-z]+)\.\w+,(.)(\w)\w*(?:;\w)?>\s*(.*)", raw)
        if not m or m.group(3) != "P" or not re.fullmatch(page_re, m.group(1)) \
                or cur[0] != m.group(1):
            continue
        mark, text = m.group(2), m.group(4)
        text = re.sub(r"<![^>]*>", "", text)
        start = "<%>" in text or (conv["at_starts_para"] and mark == "@") or not cur[3]
        text = text.replace("<->", ".")
        if conv["tilde"] == "gap":
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^\]:]*)((?::[^\]:]*)*)\]",
                      lambda g: (g.group(1) + g.group(2)).split(":")[min(conv["alt"], g.group(2).count(":"))], text)
        text = text.replace("{", "").replace("}", "")
        words = re.split(r"[.,\s]+" if conv["comma_split"] else r"[.\s]+", text.replace("," if not conv["comma_split"] else "\0", ""))
        if conv["word_filter"] == "az":
            words = [w for w in words if re.fullmatch("[a-z]+", w)]
        else:
            words = [w for w in words if w]
        if not words and conv["empty_lines"] == "drop":
            continue
        if start or not cur[3]:
            cur[3].append([])
        cur[3][-1].append(words)
    return pages


def glyphs(w):
    return len(GLYPH.findall(w))


def latin_norm(w, conv):
    w = w.lower().replace("j", "i").replace("v", "u")
    w = re.sub("[^a-z]", "", w)
    if conv["merge"]:
        w = w.translate(str.maketrans("kyz", "cis"))
    return w


def letter_runs(text):
    out, cur = [], []
    for ch in unicodedata.normalize("NFC", html.unescape(text).lower()):
        if unicodedata.category(ch)[0] in "LM":
            cur.append(ch)
        elif cur:
            out.append("".join(cur))
            cur = []
    if cur:
        out.append("".join(cur))
    return out


def latin(path, conv):
    """(word pool, [chapter word lists], first 60,000 words agree with a whole-file read)"""
    text = path.read_text(encoding="utf-8")
    marks = list(re.finditer(r"<div id='[^']+' type='chapter'>", text))
    seg = r"<seg(?:\s[^>]*)?>(.*?)</seg>"
    tok = letter_runs if conv["latin_tok"] == "letters" else str.split
    raw = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        raw.append([w for g in re.findall(seg, text[m.end():end], flags=re.S) for w in tok(g)])
    flat = [w for c in raw for w in c]
    whole = [w for g in re.findall(seg, text, flags=re.S) for w in letter_runs(g)]
    ok = flat[:60000] == whole[:60000]

    def clean(ws):
        return [x for x in (latin_norm(w, conv) for w in ws) if x]

    chapters = [clean(c) for c in raw]
    pool = clean(flat[:conv["pool"]]) if conv["pool"] else clean(flat)
    return pool, chapters, ok


def b_pages(pages, lang="B"):
    return [p for p in pages if p[1] == lang and p[3]]


def widths(pages, words, conv):
    """[per page [(tokens, line width in Latin letters)]] of B's paragraphs"""
    bp = b_pages(pages)
    lens = [glyphs(w) for p in bp for para in p[3] for l in para for w in l]
    scale = (sum(map(len, words[:20000])) / len(words[:20000])) / (sum(lens) / len(lens))

    def mean(lines):
        return sum(glyphs(w) for l in lines for w in l) / len(lines)

    if conv["width"] == "paragraph":
        return [[(sum(map(len, q)), mean(q[:-1] if len(q) > 1 else q) * scale) for q in p[3]] for p in bp]
    body = [l for p in bp for q in p[3] for l in q[:-1]]
    width = mean(body) * scale
    return [[(sum(map(len, q)), width) for q in p[3]] for p in bp]


def wrap(words, width):
    lines, cur, n = [], [], 0
    for w in words:
        if cur and n + len(w) > width:
            lines.append(cur)
            cur, n = [], 0
        cur.append(w)
        n += len(w)
    lines.append(cur)
    return lines


def lay(pages, arm, seed, words, chapters, skel, conv):
    paras = [(i, j, n) for i, sk in enumerate(skel) for j, (n, _) in enumerate(sk)]
    need = sum(n for _, _, n in paras)
    texts = {}
    if arm == "a":
        start = 30000 if seed == 0 else random.Random(575 + seed).randrange(0, len(words) - need + 1)
        for i, j, n in paras:
            texts[i, j] = words[start:start + n]
            start += n
    else:
        rng, used = random.Random(575 + seed), set()
        if conv["b_order"] == "largest_first":
            paras = sorted(paras, key=lambda x: (-x[2], x[0], x[1]))
        for i, j, n in paras:
            c = rng.choice([k for k, ch in enumerate(chapters) if k not in used and len(ch) >= n])
            used.add(c)
            texts[i, j] = chapters[c][:n]
    return [(p[0], p[1], p[2], [wrap(texts[i, j], w) for j, (_, w) in enumerate(skel[i])])
            for i, p in enumerate(b_pages(pages))]


def jac(a, b):
    a, b = set(a), set(b)
    i = len(a & b)
    u = len(a) + len(b) - i
    return i * UNIT // u


def pairs(pages, conv):
    """[(page, is_across, jaccard * UNIT, detail)]"""
    out, prev_global = [], None
    for name, _, _, paras in pages:
        prev = prev_global if conv["across_prev"] == "any_page" else None
        for k, para in enumerate(paras):
            body = para[1:]
            if len(para) >= 3:
                flat = [w for l in body for w in l]
                if prev is not None and len(prev) >= 3:
                    left = [w for l in prev[1:] for w in l][-W:]
                    if len(left) == W and len(flat) >= W:
                        out.append((name, True, jac(left, flat[:W]), (k, 0)))
                for a in range(1, len(para) - 2):
                    left = [w for l in para[1:a + 1] for w in l][-W:]
                    right = [w for l in para[a + 2:] for w in l][:W]
                    if len(left) == W and len(right) == W:
                        out.append((name, False, jac(left, right), (k, a)))
            prev = para
        prev_global = prev
    return out


def float_hits(prs, draws, seed):
    """the same draws compared the reviewed code's way: floats, 1 - Jaccard, a 1e-12 slack"""
    vals = [1 - v / UNIT for _, _, v, _ in prs]
    groups = {}
    for i, x in enumerate(prs):
        groups.setdefault(x[0], []).append(i)
    mixed = [([vals[i] for i in g], sum(prs[i][1] for i in g)) for g in groups.values()]
    fixed = sum(sum(v) for v, c in mixed if c == len(v))
    mixed = [(v, c) for v, c in mixed if 0 < c < len(v)]
    obs = sum(d for d, x in zip(vals, prs) if x[1])
    rng = random.Random(seed)
    return sum(fixed + sum(sum(rng.sample(v, c)) for v, c in mixed) >= obs - 1e-12 for _ in range(draws))


def test(prs, draws=2000, seed=453, floats=False):
    """counts, mean Jaccards, drop, p (labels shuffled within page, one-sided)"""
    na = sum(1 for x in prs if x[1])
    nw = len(prs) - na
    res = dict(across=na, within=nw)
    if not na or not nw:
        return res
    sa = sum(x[2] for x in prs if x[1])
    total = sum(x[2] for x in prs)
    res.update(j_across=sa / na / UNIT, j_within=(total - sa) / nw / UNIT)
    res["drop"] = res["j_within"] - res["j_across"]
    if draws:
        by = {}
        for name, across, v, _ in prs:
            by.setdefault(name, []).append((across, v))
        fixed, mixed = 0, []
        for items in by.values():
            k = sum(a for a, _ in items)
            if 0 < k < len(items):
                mixed.append(([v for _, v in items], k))
            else:
                fixed += sum(v for a, v in items if a)
        rng = random.Random(seed)
        hit = 0
        for _ in range(draws):
            s = fixed + sum(sum(rng.sample(vals, k)) for vals, k in mixed)
            hit += s <= sa  # drop falls as the across sum rises
        res.update(hit=hit, draws=draws, p=(1 + hit) / (draws + 1))
        if floats:
            res["float_hit"] = float_hits(prs, draws, seed)
    return res


def percentile(xs, q, how="linear"):
    xs = sorted(xs)
    if how == "nearest":
        return xs[max(0, math.ceil(q / 100 * len(xs)) - 1)]
    h = (len(xs) - 1) * q / 100
    lo = int(h)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (h - lo) * (xs[hi] - xs[lo])


def summary(rows, how="linear"):
    d = [r["drop"] for r in rows]
    return dict(mean=sum(d) / len(d), p5=percentile(d, 5, how), median=percentile(d, 50, how),
                p95=percentile(d, 95, how), min=min(d), max=max(d),
                n05=sum((1 + r["hit"]) * 20 < r["draws"] + 1 for r in rows),
                n01=sum((1 + r["hit"]) * 100 < r["draws"] + 1 for r in rows))


SECTIONS = ["H", "B", "S", "T", "C", "A", "Z", "P"]


def load(dl, conv):
    pages = voynich(dl / "ivtff" / "ZL3b-n.txt", conv)
    words, chapters, ok = latin(dl / "bible" / "Latin.xml", conv)
    return pages, words, chapters, widths(pages, words, conv), ok


def voynich_part(pages, conv, draws=2000, seed=453, floats=False):
    out = {}
    for lang in "BA":
        bp = b_pages(pages, lang)
        out[lang] = dict(pages=len(bp), paras=sum(len(p[3]) for p in bp),
                         tokens=sum(len(l) for p in bp for q in p[3] for l in q),
                         **test(pairs(bp, conv), draws, seed, floats))
        out["sec" + lang] = {}
        for s in SECTIONS:
            sp = [p for p in bp if p[2] == s]
            if sp:
                out["sec" + lang][s] = dict(pages=len(sp), **test(pairs(sp, conv), draws, seed, floats))
    return out


def run(dl, conv, floats=False):
    pages, words, chapters, skel, ok = load(dl, conv)
    out = dict(chapters=len(chapters), latin_words=len(words), parse_ok=ok,
               **voynich_part(pages, conv, floats=floats))
    for arm in "ab":
        rows = [test(pairs(lay(pages, arm, s, words, chapters, skel, conv), conv), floats=floats)
                for s in range(20)]
        out["arm_" + arm] = dict(seeds=rows, **summary(rows, conv["pct"]))
    e = out["B"]["drop"]
    inside = {a: out["arm_" + a]["p5"] <= e <= out["arm_" + a]["p95"] for a in "ab"}
    out.update(inside=inside, ctrl_a=out["arm_a"]["n05"] <= 2, ctrl_b=out["arm_b"]["n05"] >= 10)
    out["verdict"] = "control-failed" if not (out["ctrl_a"] and out["ctrl_b"]) else \
        "topic-like" if inside["b"] and not inside["a"] else \
        "running-like" if inside["a"] and not inside["b"] else "undecided"
    return out


def brief(out):
    lines = ["chapters %d latin_words %d parse_ok %s" % (out["chapters"], out["latin_words"], out["parse_ok"])]
    for k in "BA":
        lines.append(k + " " + json.dumps(out[k]))
        for s, r in out["sec" + k].items():
            lines.append("  %s %s %s" % (k, s, json.dumps(r)))
    for arm in "ab":
        o = out["arm_" + arm]
        lines.append(arm + " " + json.dumps({k: v for k, v in o.items() if k != "seeds"}))
        lines.append("  seed0 " + json.dumps(o["seeds"][0]))
    lines.append(json.dumps({k: out[k] for k in ("inside", "ctrl_a", "ctrl_b", "verdict")}))
    return "\n".join(lines) + "\n"


def reps(dl, conv):
    """40 fresh sets of 20 seeds per arm, own shuffle seeds, and a 200,000-draw p under seed 1221"""
    pages, words, chapters, skel, _ = load(dl, conv)
    out = dict(long=voynich_part(pages, conv, draws=200000, seed=1221))
    for arm in "ab":
        sets = []
        for r in range(40):
            rows = [test(pairs(lay(pages, arm, s, words, chapters, skel, conv), conv), seed=100000 + s)
                    for s in range(1000 + 20 * r, 1020 + 20 * r)]
            sets.append(summary(rows, conv["pct"]))
        out["arm_" + arm] = sets
    return out


TOGGLES = [("pages", "any"), ("empty_lines", "keep"), ("tilde", "gap"), ("word_filter", "all"),
           ("comma_split", False), ("alt", 1), ("at_starts_para", False), ("across_prev", "any_page"),
           ("latin_tok", "space"), ("merge", False), ("pool", 0), ("width", "global"),
           ("b_order", "layout"), ("pct", "nearest")]


def toggles(dl):
    rows = []
    for key, value in [("none", None)] + TOGGLES:
        conv = dict(JUDGED) if key == "none" else dict(JUDGED, **{key: value})
        o = run(dl, conv)
        rows.append(dict(step=key, value=value, b_across=o["B"]["across"], b_within=o["B"]["within"],
                         b_drop=o["B"]["drop"], b_p=o["B"]["p"], a_drop=o["A"]["drop"],
                         a0="%d/%d" % (o["arm_a"]["seeds"][0]["across"], o["arm_a"]["seeds"][0]["within"]),
                         b0="%d/%d" % (o["arm_b"]["seeds"][0]["across"], o["arm_b"]["seeds"][0]["within"]),
                         **{arm + "_" + k: o["arm_" + arm][k] for arm in "ab" for k in ("mean", "p5", "p95", "n05")},
                         verdict=o["verdict"]))
        print(key, flush=True)
    return rows


def main():
    low_priority()
    stage, dl, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    if stage in ("blind", "judged"):
        o = run(dl, CONV if stage == "blind" else JUDGED, floats=stage == "judged")
        (out / (stage + ".txt")).write_text(brief(o), newline="\n")
        if stage == "judged":
            (out / "judged.json").write_text(json.dumps(o, indent=1) + "\n", newline="\n")
        print(brief(o))
    else:
        o = reps(dl, JUDGED) if stage == "reps" else toggles(dl)
        (out / (stage + ".json")).write_text(json.dumps(o, indent=1) + "\n", newline="\n")


if __name__ == "__main__":
    main()
