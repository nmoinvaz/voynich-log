"""T1497 blind pass. Usage: t1497_blind.py DL ARCHIVE"""
import collections, html, random, re, sys
from pathlib import Path

DL, ARC = Path(sys.argv[1]), Path(sys.argv[2])
WORD = re.compile(r"[^\W\d_]+")


def words(s):
    return WORD.findall(s.lower())


def one_off(a, b):
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    s, t = sorted((a, b), key=len)
    i = 0
    while i < len(s) and s[i] == t[i]:
        i += 1
    return s[i:] == t[i + 1:]


def neighbors(vocab):
    """Types at distance 1, found through shared one-deletion keys."""
    keys = collections.defaultdict(list)
    for w in vocab:
        for k in {w, *(w[:i] + w[i + 1:] for i in range(len(w)))}:
            keys[k].append(w)
    out = {w: set() for w in vocab}
    for group in keys.values():
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                if one_off(a, b):
                    out[a].add(b)
                    out[b].add(a)
    return out


def share10(ws, nb):
    last, hit = {}, 0
    for i, w in enumerate(ws):
        if any(i - last.get(v, -99) <= 10 for v in nb[w]):
            hit += 1
        last[w] = i
    return hit / len(ws)


def measure(ws, draws=100):
    n = len(ws)
    c = collections.Counter(ws)
    nb = neighbors(c)
    pairs = n * (n - 1)
    exp_same = sum(k * (k - 1) for k in c.values()) / pairs * (n - 1)
    exp_one = sum(c[a] * sum(c[b] for b in nb[a]) for a in c) / pairs * (n - 1)
    same = sum(a == b for a, b in zip(ws, ws[1:]))
    near = sum(b in nb[a] for a, b in zip(ws, ws[1:]))
    rng, sh, null = random.Random(1), ws[:], []
    for _ in range(draws):
        rng.shuffle(sh)
        null.append(share10(sh, nb))
    mean = sum(null) / draws
    sd = (sum((x - mean) ** 2 for x in null) / (draws - 1)) ** 0.5
    return n, same / exp_same, near / exp_one, 100 * (share10(ws, nb) - mean), 100 * sd / draws ** 0.5


def apicius():
    out = []
    for i in range(1, 6):
        t = (DL / f"apicius/apicius{i}.shtml").read_bytes().decode("cp1252", "replace")
        t = t[t.lower().index("<body"):]
        t = re.sub(r"(?is)<table.*?</table>", " ", t)
        out += words(html.unescape(re.sub(r"<[^>]*>", " ", t)))
    return out


def macer():
    rows = (ARC / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv").read_text("utf-8").splitlines()[1:]
    return [w for r in rows for w in words(r.split("\t")[-1])]


def dioscorides(notes):
    t = (DL / "dioscorides/dioscorides.xml").read_text("utf-8")
    t = t[t.index("<body"):]
    t = re.sub(r"(?s)<!--.*?-->", " ", t)
    if not notes:
        t = re.sub(r"(?s)<note\b[^>]*/>|<note\b[^>]*>.*?</note>|<head\b[^>]*>.*?</head>", " ", t)
    return words(html.unescape(re.sub(r"<[^>]*>", " ", t)))[:30000]


def juratus():
    t = (DL / "magic/juratus.htm").read_text("latin-1")
    t = t[t.lower().index("<body"):]
    t = re.sub(r"(?is)<!--.*?-->|<script.*?</script>|<style.*?</style>", " ", t)
    return words(html.unescape(re.sub(r"<[^>]*>", " ", t)))[:30000]


def bible():
    t = (DL / "bible/Latin.xml").read_text("utf-8")
    seg = re.findall(r"(?s)<seg id=['\"]b\.(\w+)\.(\d+)\.\d+['\"][^>]*>(.*?)</seg>", t)

    def pick(book, chapters):
        return [w for b, c, s in seg if b == book and (not chapters or int(c) in chapters) for w in words(s)]

    return {
        "genealogies": pick("1CH", range(1, 10)),
        "census": pick("NUM", (1, 2, 3, 7, 26)),
        "psalms": pick("PSA", (119, 136)),
        "narrative": [w for _, _, s in seg for w in words(s)][:30000],
    }


def voynich():
    out, lang = {"A": [], "B": []}, None
    for line in (DL / "ivtff/ZL3b-n.txt").read_text("latin-1").splitlines():
        head = re.match(r"<f\w+>\s+<!(.*)>", line)
        if head:
            m = re.search(r"\$L=(\w)", head[1])
            lang = m[1] if m else None
            continue
        m = re.match(r"<f[\w]+\.\w+,.(\w)\w*(?:;\w)?>\s*(.*)", line)
        if not m or m[1] != "P" or lang not in out:
            continue
        t = re.sub(r"<!.*?>|<[%$~]>|<->", ".", m[2])
        t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
        t = re.sub(r"@\d+;", "?", t).replace("{", "").replace("}", "")
        t = re.sub(r"<[^>]*>", "", t)
        out[lang] += [w for w in re.split(r"[.,\s]+", t) if w and re.fullmatch(r"[A-Za-z']+", w)]
    return out


texts = {"apicius": apicius(), "macer": macer(), "dioscorides": dioscorides(False),
         "dioscorides_notes": dioscorides(True), "iuratus": juratus(), **bible(),
         **{f"voynich_{k}": v for k, v in voynich().items()}}
print("text\twords\texact\toneoff\texcess10\tse")
for name, ws in texts.items():
    n, e, o, x, se = measure(ws)
    print(f"{name}\t{n}\t{e:.3f}\t{o:.3f}\t{x:+.2f}\t{se:.3f}", flush=True)
