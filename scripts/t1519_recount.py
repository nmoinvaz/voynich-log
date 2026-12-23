"""Recount of T174: near-identical words at the same place on the line above."""
import argparse
import os
import random
import re
import statistics
import xml.etree.ElementTree as ET


def clean(text, braces):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[^>]*>", ".", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"\{[^}]*\}", "", text) if braces == "delete" else re.sub(r"[{}]", "", text)
    text = re.sub(r"@\d+;|'", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if w and "?" not in w]


def voynich(path, braces):
    pages = {"A": [], "B": []}
    cur = None
    for line in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\w+)>\s", line)
        if head:
            lang = re.search(r"\$L=(\w)", line)
            cur = []
            if lang and lang[1] in pages:
                pages[lang[1]].append(cur)
            continue
        locus = re.match(r"<f\w+\.\w+,.(\w)\w*(?:;\w)?>\s+(.*)", line)
        if locus and cur is not None and locus[1] == "P":
            words = clean(locus[2], braces)
            if words:
                cur.append(words)
    return pages


def chunk(seq, n):
    return [seq[i:i + n] for i in range(0, len(seq), n)]


def timm(path, per_page):
    lines = [l.split() for l in open(path, encoding="utf-8") if not l.startswith("#")]
    return chunk([l for l in lines if l], per_page)


def latin(path, total, width, per_page):
    words = []
    for seg in ET.parse(path).getroot().iter("seg"):
        words += re.findall(r"[a-z]+", (seg.text or "").lower())
        if len(words) >= total:
            break
    return chunk(chunk(words[:total], width), per_page)


def plant(pages, seed, rate=0.2):
    rng = random.Random(seed)
    letters = "abcdefghijklmnopqrstuvwxyz"
    out = []
    for page in pages:
        new = []
        for i, line in enumerate(page):
            line = list(line)
            if i:
                above = new[-1]
                for j in range(len(line)):
                    if rng.random() < rate:
                        w = above[min(j, len(above) - 1)]
                        k = rng.randrange(len(w))
                        c = rng.choice([x for x in letters if x != w[k]])
                        line[j] = w[:k] + c + w[k + 1:]
            new.append(line)
        out.append(new)
    return out


CACHE = {}


def near(a, b):
    key = (a, b)
    if key not in CACHE:
        x, y = (a, b) if len(a) <= len(b) else (b, a)
        if len(y) - len(x) > 1:
            CACHE[key] = False
        else:
            i = 0
            while i < len(x) and x[i] == y[i]:
                i += 1
            CACHE[key] = x[i + (len(x) == len(y)):] == y[i + 1:]
    return CACHE[key]


def count(pages):
    hits = total = 0
    for page in pages:
        for above, line in zip(page, page[1:]):
            for j, w in enumerate(line):
                total += 1
                hits += any(near(w, v) for v in above[max(j - 1, 0):j + 2])
    return hits, total


def test(pages, draws, seed):
    hits, total = count(pages)
    rng = random.Random(seed)
    shuffled = []
    for _ in range(draws):
        mixed = [[rng.sample(line, len(line)) for line in page] for page in pages]
        shuffled.append(count(mixed)[0] / total)
    obs = hits / total
    mean = statistics.fmean(shuffled)
    return {"hits": hits, "words": total, "obs": obs, "shuf": mean,
            "sd": statistics.stdev(shuffled), "ratio": obs / mean,
            "ge": sum(s >= obs for s in shuffled)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("timm")
    ap.add_argument("--dl", default=os.path.expanduser("~/Source/voynich-log/dl"))
    ap.add_argument("--draws", type=int, default=50)
    ap.add_argument("--seed", type=int, default=1519)
    ap.add_argument("--timm-page", type=int, default=29)
    args = ap.parse_args()
    zl = os.path.join(args.dl, "ivtff", "ZL3b-n.txt")
    lat = latin(os.path.join(args.dl, "bible", "Latin.xml"), 30000, 10, 25)
    texts = []
    for braces in ("keep", "delete"):
        v = voynich(zl, braces)
        texts += [(f"A braces-{braces}", v["A"]), (f"B braces-{braces}", v["B"])]
    texts += [("Timm", timm(args.timm, args.timm_page)), ("Latin", lat),
              ("Latin planted", plant(lat, args.seed))]
    print("text,words,hits,obs,shuffled,sd,ratio,p")
    for name, pages in texts:
        r = test(pages, args.draws, args.seed)
        print(f"{name},{r['words']},{r['hits']},{100 * r['obs']:.4f},{100 * r['shuf']:.4f},"
              f"{100 * r['sd']:.4f},{r['ratio']:.4f},{(1 + r['ge']) / (args.draws + 1):.4f}")


if __name__ == "__main__":
    main()
