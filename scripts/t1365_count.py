"""Blind recount of line-final against mid-line word lengths in ZL3b."""
import random
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "dl/ivtff/ZL3b-n.txt"
if not SRC.exists():
    SRC = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|@\d+;|.")
DRAWS, SEED = 2000, 1365


def lines():
    lang = None
    for raw in SRC.read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        page = re.match(r"<f\w+>\s", raw)
        if page:
            m = re.search(r"\$L=(\w)", raw)
            lang = m.group(1) if m else None
            continue
        locus = re.match(r"<[^,>]+,.(\w\w?)[^>]*>\s+(.*)", raw)
        if not locus or not locus.group(1).startswith("P") or lang not in ("A", "B"):
            continue
        text = locus.group(2)
        if "<$>" in text:
            continue
        text = re.sub(r"<!.*?>|<%>", "", text)
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"[{}']", "", text).lower().strip()
        words = [w for w in re.split(r"[.,]", text) if w]
        if words:
            yield lang, words


def collect():
    out = {k: ([], []) for k in "AB"}
    for lang, words in lines():
        final, mid = out[lang]
        if "?" not in words[-1]:
            final.append(GLYPH.findall(words[-1]))
        mid.extend(GLYPH.findall(w) for w in words[1:-1] if "?" not in w)
    return out


def mean(x):
    return sum(x) / len(x)


def quantile(s, p):
    h = (len(s) - 1) * min(max(p, 0), 1)
    i = int(h)
    j = min(i + 1, len(s) - 1)
    return s[i] + (h - i) * (s[j] - s[i])


def bootstrap(final, mid, tag):
    rng = random.Random(f"{SEED}-{tag}")
    s = sorted(1 - mean(rng.choices(final, k=len(final))) / mean(rng.choices(mid, k=len(mid)))
               for _ in range(DRAWS))
    out = []
    for p in (0.025, 0.975):
        e = (p * (1 - p) / DRAWS) ** 0.5
        out.append((quantile(s, p), (quantile(s, p + e) - quantile(s, p - e)) / 2))
    below = sum(v <= -0.0084 for v in s)
    return out, below


def main():
    data = collect()
    for lang, (final, mid) in data.items():
        f, m = [len(w) for w in final], [len(w) for w in mid]
        (lo, hi), below = bootstrap(f, m, lang)
        print(f"{lang} final_n={len(f)} mid_n={len(m)} final_mean={mean(f):.6f} mid_mean={mean(m):.6f}")
        print(f"{lang} shortening={1 - mean(f) / mean(m)!r}")
        print(f"{lang} lo={lo[0]!r} se={lo[1]:.6f} hi={hi[0]!r} se={hi[1]:.6f} draws<=control={below}/{DRAWS}")
    final, mid = data["B"]
    f = [len(w) for w in final if w[-1] not in ("m", "g")]
    m = [len(w) for w in mid if w[-1] not in ("m", "g")]
    print(f"B-nomg final_n={len(f)} mid_n={len(m)} final_mean={mean(f):.6f} mid_mean={mean(m):.6f}")
    print(f"B-nomg shortening={1 - mean(f) / mean(m)!r}")
    cf, cm = Counter(w[-1] for w in final), Counter(w[-1] for w in mid)
    for g in "ymlnrsg":
        print(f"B share {g} final={100 * cf[g] / len(final):.4f} mid={100 * cm[g] / len(mid):.4f}")


if __name__ == "__main__":
    sys.exit(main())
