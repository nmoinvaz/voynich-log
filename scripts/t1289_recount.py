"""Recount of the display-form swap shares: p, f, cph, cfh in first-line and body-line words."""
import hashlib
import re
import sys
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
GLYPHS = ("p", "f", "cph", "cfh")
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def parse(path):
    """Paragraph lines as (language, is_first, words)."""
    lang, out = None, []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if head:
            m = re.search(r"\$L=(\w)", head.group(1))
            lang = m.group(1) if m else None
            continue
        m = re.match(r"<f\w+\.\w+,.P\w>\s+(.*)", raw)
        if not m:
            continue
        s = m.group(1)
        first = "<%>" in s
        s = s.replace("<->", ".").replace("<~>", ".")
        s = re.sub(r"<[^>]*>", "", s)
        s = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", s).replace("{", "").replace("}", "")
        words = [w for w in re.split(r"[.,\s]+", s) if re.fullmatch(r"[a-z]+", w)]
        out.append((lang, first, words))
    return out


def units(w):
    return UNIT.findall(w)


def count(lines, g):
    """Token counts, written share and swap shares for first-line and body words holding g."""
    body = Counter(w for first, ws in lines if not first for w in ws)
    alphabet = sorted({u for _, ws in lines for w in ws for u in units(w)})
    res = {}
    for name, want in (("first", True), ("body", False)):
        toks = [units(w) for first, ws in lines if first == want for w in ws]
        toks = [u for u in toks if g in u]
        n = len(toks)
        if not n:
            res[name] = (0, 0.0, [])
            continue
        need = 1 if want else 2
        written = sum(body["".join(u)] >= need for u in toks) / n
        shares = [
            (sum(body["".join(x if c == g else c for c in u)] >= 1 for u in toks) / n, x)
            for x in alphabet if x != g
        ]
        shares.sort(key=lambda t: (-t[0], t[1]))
        res[name] = (n, written, shares)
    return res


def call(r):
    n, written, s = r
    if n >= 30 and s[0][0] >= .5 and s[0][0] - s[1][0] >= .15 and s[0][0] - written >= .15:
        return s[0][1]
    return "-"


def report(label, lines, glyphs, keep=("k", "t", "cth", "ckh")):
    for g in glyphs:
        res = count(lines, g)
        for place, (n, written, shares) in res.items():
            if not n:
                continue
            top = " ".join(f"{x}={v:.6f}" for v, x in shares[:4])
            named = " ".join(f"{x}={v:.6f}" for v, x in shares if x in keep)
            rule = call(res[place]) if place == "first" else "n/a"
            print(f"{label}\t{g}\t{place}\tn={n}\twritten={written:.6f}\ttop: {top}\tnamed: {named}\tcall={rule}")


def latin_words():
    xml = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    for seg in re.findall(r"<seg[^>]*>(.*?)</seg>", xml, re.S):
        yield from re.findall(r"[a-z]+", seg.lower())


def planted(lines):
    words = latin_words()
    out = []
    for first, ws in lines:
        got = [next(words) for _ in ws]
        if first:
            got = [w.replace("c", "K") for w in got]
        out.append((first, got))
    return out


def control(label, lines):
    global UNIT
    keep, UNIT = UNIT, re.compile(r"[a-zK]")
    report(label, planted(lines), ("K",), keep=("c", "s", "t"))
    UNIT = keep


def main():
    for tr in ("ZL3b-n", "IT2a-n"):
        path = DL / "ivtff" / f"{tr}.txt"
        print(f"# {tr} sha256={hashlib.sha256(path.read_bytes()).hexdigest()}")
        rows = parse(path)
        for tag, langs in (("A+B", "AB"), ("A", "A"), ("B", "B")):
            lines = [(first, ws) for lang, first, ws in rows if lang and lang in langs]
            report(f"{tr} {tag}", lines, GLYPHS)
            if tag == "A+B":
                control(f"{tr} latin", lines)


if __name__ == "__main__":
    sys.exit(main())
