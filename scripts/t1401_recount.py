"""Blind recount of the one-edit neighbor shares. Usage: t1401_recount.py DL_DIR OUT_CSV"""
import collections
import csv
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

N = 10000


def voynich(path, lang, keep_braces):
    out, cur = [], None
    for line in open(path, encoding="utf-8", errors="replace"):
        head = re.match(r"<(f\w+)>\s", line)
        if head:
            m = re.search(r"\$L=(\w)", line)
            cur = m.group(1) if m else None
            continue
        m = re.match(r"<f\w+\.\d+[^>]*>\s*(.*)", line)
        if not m or cur != lang:
            continue
        t = re.sub(r"<![^>]*>", "", m.group(1))
        t = re.sub(r"<[^>]*>", " ", t)
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"[{}]", "", t) if keep_braces else re.sub(r"\{[^}]*\}", "", t)
        out += [w for w in re.split(r"[.,\s]+", t) if re.fullmatch(r"[a-z]+", w)]
    return out


def glyphs(word):
    return tuple(re.findall(r"cth|ckh|cph|cfh|ch|sh|.", word))


def words(text):
    text = unicodedata.normalize("NFC", text.lower())
    out, cur = [], []
    for c in text + " ":
        if unicodedata.category(c)[0] in "LM":
            cur.append(c)
        elif cur:
            out.append("".join(cur))
            cur = []
    return out


def bible(path):
    segs = ET.parse(path).getroot().iter("seg")
    return words(" ".join("".join(s.itertext()) for s in segs))


def local(tag):
    return tag.rsplit("}", 1)[-1]


def body_text(el, out):
    if local(el.tag) != "note":
        out.append(el.text or "")
        for child in el:
            body_text(child, out)
            out.append(child.tail or "")


def greek(path):
    root = ET.parse(path).getroot()
    out = []
    for el in root.iter():
        if local(el.tag) == "body":
            body_text(el, out)
    # no separator: an element boundary may fall inside a word
    return words("".join(out))


def share(tokens, unit):
    counts = collections.Counter(unit(w) for w in tokens[:N])
    types = set(counts)
    holes = collections.Counter(
        (i, t[:i], t[i + 1:]) for t in types for i in range(len(t)))
    near = set()
    for t in types:
        for i in range(len(t)):
            if holes[(i, t[:i], t[i + 1:])] > 1:
                near.add(t)
            shorter = t[:i] + t[i + 1:]
            if shorter in types:
                near.add(t)
                near.add(shorter)
    common = [t for t in types if counts[t] >= 2]
    return len(common), sum(t in near for t in common), len(types), min(len(tokens), N)


def main(dl, out):
    zl = f"{dl}/ivtff/ZL3b-n.txt"
    rows = []
    for loader, keep in (("kept", True), ("deleted", False)):
        for lang in "AB":
            rows.append((f"Voynich {lang}", loader, share(voynich(zl, lang, keep), glyphs)))
    rows.append(("Latin", "-", share(bible(f"{dl}/bible/Latin.xml"), tuple)))
    rows.append(("Italian", "-", share(bible(f"{dl}/bible/Italian.xml"), tuple)))
    rows.append(("Greek", "-", share(greek(f"{dl}/dioscorides/dioscorides.xml"), tuple)))
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["text", "loader", "tokens", "types_all", "types_2plus", "with_neighbor", "percent"])
        for name, loader, (n2, hit, nall, ntok) in rows:
            w.writerow([name, loader, ntok, nall, n2, hit, f"{100 * hit / n2:.4f}"])


if __name__ == "__main__":
    main(*sys.argv[1:])
