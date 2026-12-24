"""Blind recount of T434b. Usage: t1737_blind.py IVTFF_DIR ARCHIVE DL [seed]"""
import random, re, statistics, sys, unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path


def load(path):
    pages, para, head = [], None, {}
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\w+)>\s+<!(.*)>", raw)
        if m:
            head = dict(re.findall(r"\$(\w)=(\w)", m.group(2)))
            pages.append({"name": m.group(1), "head": head, "paras": []})
            para = None
            continue
        m = re.match(r"<f\w+\.\w+,[@+*=&~/]P\w?>\s+(.*)", raw.rstrip("\n"))
        if not m:
            continue
        text = m.group(1)
        if "<%>" in text or para is None:
            para = []
            pages[-1]["paras"].append(para)
        end = "<$>" in text
        text = text.replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"@\d+;", "?", text).replace("{", "").replace("}", "")
        words = [re.sub(r"[^a-z?]", "", w) for w in re.split(r"[.,\s]+", text)]
        words = [w for w in words if w]
        if words:
            para.append(words)
        if end:
            para = None
    return pages


def length(line):
    return sum(map(len, line)) + len(line) - 1


def rows(pages, keep=lambda pg, line: True, final=False, target=-1):
    """Per page: (y, start, width, line, paragraph index, k) for each scored line."""
    out = []
    for pg in pages:
        got = []
        for para in pg["paras"]:
            n = len(para)
            for k, line in enumerate(para):
                if (k == n - 1) != final or len(line) < -target or not keep(pg, line):
                    continue
                near = [length(para[j]) for j in (k - 1, k + 1) if 0 <= j < n - 1]
                if not near:
                    continue
                y = len(line[target])
                start = length(line[:target]) + 1 if len(line) > -target else 0
                got.append((y, start, sum(near) / len(near), line))
        if got:
            out.append(got)
    return out


def cross(page):
    n = len(page)
    cols = [[r[i] for r in page] for i in (0, 1, 2)]
    y, a, b = ([v - sum(c) / n for v in c] for c in cols)
    d = lambda u, v: sum(p * q for p, q in zip(u, v))
    return d(a, a), d(a, b), d(b, b), d(a, y), d(b, y)


def solve(s):
    aa, ab, bb, ay, by = s
    det = aa * bb - ab * ab
    return (bb * ay - ab * by) / det, (aa * by - ab * ay) / det


def estimate(data, rng, draws=1000):
    st = [cross(p) for p in data]
    total = [sum(c) for c in zip(*st)]
    boot = []
    for _ in range(draws):
        pick = rng.choices(st, k=len(st))
        boot.append(-solve([sum(c) for c in zip(*pick)])[0])
    boot.sort()
    q = lambda p: boot[min(draws - 1, int(p * draws))]
    last = [len(r[3][-1]) for p in data for r in p]
    other = [len(w) for p in data for r in p for w in r[3][:-1]]
    return {"lines": sum(map(len, data)), "F": -solve(total)[0], "lo": q(0.025), "hi": q(0.975),
            "short": 100 * (statistics.mean(last) / statistics.mean(other) - 1)}


def lookahead(pages, rng, draws=1000):
    data = []
    for pg in pages:
        got = []
        for para in pg["paras"]:
            for k in range(len(para) - 1):
                nxt = para[k + 1]
                if len(nxt) > 1:
                    got.append((length(para[k]), len(nxt[0]), len(nxt[1])))
        if got:
            data.append(got)
    st = [cross(p) for p in data]
    g = lambda s: (lambda b: b[1] - b[0])(solve(s))
    boot = []
    for _ in range(draws):
        boot.append(g([sum(c) for c in zip(*rng.choices(st, k=len(st)))]))
    boot.sort()
    return {"G": g([sum(c) for c in zip(*st)]), "Glo": boot[int(.025 * draws)], "Ghi": boot[int(.975 * draws)]}


def sources(arch, dl):
    out = {}
    for name in ("Latin", "Italian", "German"):
        words = []
        for seg in ET.parse(dl / "bible" / f"{name}.xml").iter():
            if seg.tag.endswith("seg") and seg.text:
                words += re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", seg.text).lower())
                if len(words) > 60000:
                    break
        out[name] = words
    out["Naibbe"] = (arch / "voynich_20261028/controls/generated/naibbe_ciphertext.txt").read_text().split()
    out["Timm"] = [w for l in open(arch / "voynich_phase6/data/timm_generated_text.txt")
                   if not l.startswith("#") for w in l.split()]
    return out


def pour(pages, words, rule, rng, look=5):
    mean = statistics.mean(map(len, words))
    stream, i, n, out = list(words), 0, len(words), []
    for pg in pages:
        new = {"name": pg["name"], "head": pg["head"], "paras": []}
        for para in pg["paras"]:
            np = []
            for line in para:
                width = length(line) + rng.uniform(0, mean + 1)
                got, used = [stream[i % n]], len(stream[i % n])
                i += 1
                while True:
                    w = stream[i % n]
                    if rule == "threshold":
                        if used >= width:
                            break
                    elif used + 1 + len(w) > width:
                        break
                    got.append(w)
                    used += 1 + len(w)
                    i += 1
                if rule == "fit" and len(got) > 1:
                    # swap the closer for whichever nearby word best fills the room
                    last = got.pop()
                    i -= 1
                    room = width - length(got) - 1
                    cand = [(len(stream[(i + j) % n]), j) for j in range(look)]
                    ok = [c for c in cand if c[0] <= room]
                    j = max(ok, key=lambda c: (c[0], -c[1]))[1] if ok else 0
                    a, b = i % n, (i + j) % n
                    stream[a], stream[b] = stream[b], stream[a]
                    got.append(stream[a])
                    i += 1
                np.append(got)
            new["paras"].append(np)
        out.append(new)
    return out


if __name__ == "__main__":
    ivt, arch, dl = map(Path, sys.argv[1:4])
    seed = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    src = sources(arch, dl)
    for ed, f in (("ZL", "ZL3b-n"), ("IT2a", "IT2a-n")):
        pages = load(ivt / f"{f}.txt")
        rng = random.Random(seed)
        res = {}
        for name, words in src.items():
            for rule in ("greedy", "threshold", "fit"):
                p = pour(pages, words, rule, rng)
                e = res[name, rule] = estimate(rows(p), rng)
                g = lookahead(p, rng)
                print(ed, name, rule, e["lines"], f"{e['F']:+.4f} {e['lo']:+.4f} {e['hi']:+.4f} {e['short']:+.2f} {g['G']:+.4f} {g['Glo']:+.4f} {g['Ghi']:+.4f}")
        nt = ("Naibbe", "Timm")
        mean = {r: statistics.mean(res[n, r]["F"] for n in nt) for r in ("greedy", "threshold", "fit")}
        bar = (mean["threshold"] + mean["fit"]) / 2
        gate = min(res[n, "fit"]["lo"] for n in nt) > max(res[n, "threshold"]["hi"] for n in nt)
        print(ed, "means", " ".join(f"{k} {v:+.4f}" for k, v in mean.items()), f"bar {bar:+.4f} gate {gate}")
        hands = {f"hand{h}": (lambda pg, l, h=h: pg["head"].get("H") == h) for h in "123"}
        subsets = {"all": {}, "A": {"keep": lambda pg, l: pg["head"].get("L") == "A"},
                   "B": {"keep": lambda pg, l: pg["head"].get("L") == "B"},
                   "quireT": {"keep": lambda pg, l: pg["head"].get("Q") == "T"},
                   **{k: {"keep": v} for k, v in hands.items()},
                   "no_m": {"keep": lambda pg, l: not l[-1].endswith("m")},
                   "para_final": {"final": True}, "penult": {"target": -2}}
        for name, kw in subsets.items():
            e = estimate(rows(pages, **kw), rng)
            print(ed, "V", name, e["lines"], f"{e['F']:+.4f} {e['lo']:+.4f} {e['hi']:+.4f} {e['short']:+.2f}")
        g = lookahead(pages, rng)
        print(ed, "V G", f"{g['G']:+.4f} {g['Glo']:+.4f} {g['Ghi']:+.4f}")
