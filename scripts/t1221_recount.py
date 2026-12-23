"""Stdlib recount of T582. Usage: t1221_recount.py STAGE DL OUT"""
import ctypes, json, math, random, re, sys
from collections import Counter
from pathlib import Path

W = 40
UNIT = math.lcm(*range(1, 2 * W + 1))
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# blind-pass conventions: T582's plan, plus my T1165 notes on T575's parse
CONV = dict(word_filter="az", comma_split=True, alt=0, at_starts_para=True,
            across_prev="same_page", body="not_last", a_offset="randrange",
            merge=True, pct="linear")


def low_priority():
    if sys.platform == "win32":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)


def voynich(path, conv):
    """pages in file order: (name, lang, section, [paragraph = [line = [words]]])"""
    pages, cur = [], None
    for raw in path.read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f[0-9A-Za-z]+)>\s+<!(.*)>", raw)
        if head:
            tags = dict(re.findall(r"\$(\w)=(\w+)", head.group(2)))
            cur = (head.group(1), tags.get("L"), tags.get("I"), [])
            pages.append(cur)
            continue
        m = re.match(r"<(f[0-9A-Za-z]+)\.\w+,(.)(\w)\w*(?:;\w)?>\s*(.*)", raw)
        if not m or m.group(3) != "P":
            continue
        mark, text = m.group(2), m.group(4)
        text = re.sub(r"<![^>]*>", "", text)
        start = "<%>" in text or (conv["at_starts_para"] and mark == "@") or not cur[3]
        text = text.replace("<->", ".").replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^\]:]*)((?::[^\]:]*)*)\]",
                      lambda g: (g.group(1) + g.group(2)).split(":")[min(conv["alt"], g.group(2).count(":"))], text)
        text = text.replace("{", "").replace("}", "")
        words = re.split(r"[.,\s]+" if conv["comma_split"] else r"[.\s]+", text.replace("," if not conv["comma_split"] else "\0", ""))
        if conv["word_filter"] == "az":
            words = [w for w in words if re.fullmatch("[a-z]+", w)]
        else:
            words = [w for w in words if w]
        if start:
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


def latin(path, conv):
    """(all words, [chapter word lists])"""
    import xml.etree.ElementTree as ET
    chapters = []
    for div in ET.parse(path).getroot().iter():
        if div.tag.split("}")[-1] == "div" and div.get("type") == "chapter":
            words = []
            for seg in div.iter():
                if seg.tag.split("}")[-1] == "seg" and seg.text:
                    words += [x for x in (latin_norm(t, conv) for t in seg.text.split()) if x]
            chapters.append(words)
    return [w for c in chapters for w in c], chapters


def b_pages(pages, lang="B"):
    return [p for p in pages if p[1] == lang and p[3]]


def width_of(pages, words, conv):
    body, lens = [], []
    for p in b_pages(pages):
        for para in p[3]:
            lines = para[1:-1] if conv["body"] == "inner" else para[:-1] if conv["body"] == "not_last" \
                else para[1:] if conv["body"] == "not_first" else para
            body += [sum(map(glyphs, l)) for l in lines]
            lens += [glyphs(w) for l in para for w in l]
    scale = (sum(map(len, words[:20000])) / 20000) / (sum(lens) / len(lens))
    return sum(body) / len(body) * scale


def wrap(words, width):
    lines, cur, n = [], [], 0
    for w in words:
        if cur and n + len(w) > width:
            lines.append(cur)
            cur, n = [], 0
        cur.append(w)
        n += len(w)
    if cur:
        lines.append(cur)
    return lines


def lay(pages, arm, seed, words, chapters, width, conv):
    bp = b_pages(pages)
    sizes = [sum(map(len, para)) for p in bp for para in p[3]]
    if arm == "a":
        start = 30000 if seed == 0 else random.Random(575 + seed).randrange(len(words) - sum(sizes))
        texts, i = [], start
        for n in sizes:
            texts.append(words[i:i + n])
            i += n
    else:
        rng, used, texts = random.Random(575 + seed), set(), []
        for n in sizes:
            c = rng.choice([k for k, ch in enumerate(chapters) if k not in used and len(ch) >= n])
            used.add(c)
            texts.append(chapters[c][:n])
    it = iter(texts)
    return [(p[0], p[1], p[2], [wrap(next(it), width) for _ in p[3]]) for p in bp]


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


def test(prs, draws=2000, seed=453):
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
    return res


def percentile(xs, q):
    xs = sorted(xs)
    h = (len(xs) - 1) * q / 100
    lo = int(h)
    hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (h - lo) * (xs[hi] - xs[lo])


def summary(rows):
    d = [r["drop"] for r in rows]
    return dict(mean=sum(d) / len(d), p5=percentile(d, 5), median=percentile(d, 50),
                p95=percentile(d, 95), min=min(d), max=max(d),
                n05=sum((1 + r["hit"]) * 20 < r["draws"] + 1 for r in rows),
                n01=sum((1 + r["hit"]) * 100 < r["draws"] + 1 for r in rows))


SECTIONS = ["H", "B", "S", "T", "C", "A", "Z", "P"]


def run(dl, conv, seeds=range(20)):
    pages = voynich(dl / "ivtff" / "ZL3b-n.txt", conv)
    words, chapters = latin(dl / "bible" / "Latin.xml", conv)
    width = width_of(pages, words, conv)
    out = dict(chapters=len(chapters), latin_words=len(words), width=width)
    for lang in "BA":
        bp = b_pages(pages, lang)
        out[lang] = dict(pages=len(bp), paras=sum(len(p[3]) for p in bp),
                         tokens=sum(len(l) for p in bp for q in p[3] for l in q),
                         **test(pairs(bp, conv)))
        out["sec" + lang] = {}
        for s in SECTIONS:
            sp = [p for p in bp if p[2] == s]
            if sp:
                out["sec" + lang][s] = dict(pages=len(sp), **test(pairs(sp, conv)))
    for arm in "ab":
        rows = [test(pairs(lay(pages, arm, s, words, chapters, width, conv), conv)) for s in seeds]
        out["arm_" + arm] = dict(seeds=rows, **summary(rows))
    return out


def brief(out):
    lines = ["chapters %d latin_words %d width %.4f" % (out["chapters"], out["latin_words"], out["width"])]
    for k in "BA":
        lines.append(k + " " + json.dumps(out[k]))
        for s, r in out["sec" + k].items():
            lines.append("  %s %s %s" % (k, s, json.dumps(r)))
    for arm in "ab":
        o = out["arm_" + arm]
        lines.append(arm + " " + json.dumps({k: v for k, v in o.items() if k != "seeds"}))
        lines.append("  seed0 " + json.dumps(o["seeds"][0]))
    return "\n".join(lines) + "\n"


def main():
    low_priority()
    stage, dl, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    if stage == "blind":
        text = brief(run(dl, CONV))
        (out / "blind.txt").write_text(text, newline="\n")
        print(text)


if __name__ == "__main__":
    main()
