"""T434b recomputed under the reviewed conventions. Usage: t1737_count.py IVTFF_DIR ARCHIVE DL SEED"""
import collections, html, random, re, statistics, sys
from pathlib import Path

FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
NAMES = ("Latin", "Italian", "German", "Naibbe", "Timm")
RULES = ("greedy", "threshold", "fit")
DRAWS = 1000


def load(path):
    head, out = {}, []
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if m:
            head[m[1]] = dict(re.findall(r"\$(\w)=(\w+)", m[2]))
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&/!]?)(P\w?)>\s*(.*)", raw)
        if not m:
            continue
        page, mark, kind, t = m.groups()
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t)
        gap = "<->" in t
        start, end = "<%>" in t or mark == "@", "<$>" in t
        t = re.sub(r"<[^>]*>", "", t.replace("<->", "."))
        t = re.sub(r"\{([^}]*)\}", r"\1", t).replace(",", ".")
        toks = [x for x in t.split(".") if x]
        words = [x for x in toks if re.fullmatch("[a-z]+", x)]
        if words:
            md = head.get(page, {})
            out.append({"page": page, "w": words, "start": start, "end": end, "p0": kind == "P0",
                        "plain": len(words) == len(toks) and not gap and kind == "P0",
                        "L": md.get("L"), "Q": md.get("Q"), "H": md.get("H")})
    return out


def width(ws):
    return sum(map(len, ws)) + len(ws) - 1


def full(line):
    return line["plain"] and not line["end"]


def targets(L):
    out = []
    for i, line in enumerate(L):
        if not full(line) or len(line["w"]) < 3:
            continue
        near = []
        if i > 0 and L[i - 1]["page"] == line["page"] and not line["start"] and full(L[i - 1]):
            near.append(i - 1)
        if i + 1 < len(L) and L[i + 1]["page"] == line["page"] and not L[i + 1]["start"] and full(L[i + 1]):
            near.append(i + 1)
        if near:
            out.append((i, near))
    return out


def rows(words, pages, tg, pos=1):
    """(page, y, x1, x2) for F; pos 1 is the last word, 2 the one before it."""
    out = []
    for i, near in tg:
        ws = words[i]
        if len(ws) < 3 or not all(words[j] for j in near):
            continue
        upto = ws if pos == 1 else ws[:-1]
        z = len(ws[-pos])
        out.append((pages[i], z, width(upto) - z, sum(width(words[j]) for j in near) / len(near)))
    return out


def moments(rs):
    """Per page, within-page demeaned sums of products, flattened (X'X then X'y)."""
    by = collections.defaultdict(list)
    for r in rs:
        by[r[0]].append(r[1:])
    out = []
    for got in by.values():
        if len(got) < 2:
            continue
        cols = [[v - sum(c) / len(c) for v in c] for c in zip(*got)]
        y, xs = cols[0], cols[1:]
        dot = lambda a, b: sum(p * q for p, q in zip(a, b))
        out.append([dot(a, b) for a in xs for b in xs] + [dot(a, y) for a in xs])
    return out


def solve(s, k):
    m = [s[k * i:k * i + k] + [s[k * k + i]] for i in range(k)]
    for c in range(k):
        p = max(range(c, k), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(k):
            if r != c:
                f = m[r][c] / m[c][c]
                m[r] = [a - f * b for a, b in zip(m[r], m[c])]
    return [m[i][k] / m[i][i] for i in range(k)]


def boot(rs, k, stat, rng):
    ms = moments(rs)
    total = lambda pick: [sum(c) for c in zip(*pick)]
    bs = sorted(stat(solve(total(rng.choices(ms, k=len(ms))), k)) for _ in range(DRAWS))
    return stat(solve(total(ms), k)), bs[int(.025 * DRAWS)], bs[int(.975 * DRAWS) - 1]


def put(out, key, rs, rng):
    out[f"{key}|n"] = len(rs)
    out[f"{key}|F"], out[f"{key}|lo"], out[f"{key}|hi"] = boot(rs, 2, lambda b: -b[0], rng)


def shortening(words, idx):
    got = [words[i] for i in idx if len(words[i]) >= 3]
    return 100 * (statistics.mean(len(w[-1]) for w in got) / statistics.mean(len(x) for w in got for x in w[1:-1]) - 1)


def pairs(L):
    return [i for i, (a, b) in enumerate(zip(L, L[1:]))
            if a["page"] == b["page"] and not a["end"] and not b["start"] and a["plain"] and b["plain"]
            and len(a["w"]) >= 2 and len(b["w"]) >= 2]


def lookahead(out, key, words, pages, idx, rng):
    rs = [(pages[i], width(words[i]), len(words[i + 1][0]) + 1, len(words[i + 1][1]) + 1,
           width(words[i + 1]), len(words[i][-1]) + 1)
          for i in idx if len(words[i]) >= 2 and len(words[i + 1]) >= 2]
    out[f"{key}|G"], out[f"{key}|Glo"], out[f"{key}|Ghi"] = boot(rs, 4, lambda b: b[1] - b[0], rng)


def sources(arch, dl):
    out = {}
    for name in NAMES[:3]:
        raw = (dl / "bible" / f"{name}.xml").read_text(encoding="utf-8")
        out[name] = [w for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, re.S)
                     for w in re.findall(r"[^\W\d_]+", html.unescape(seg).lower())]
    nb = arch / "voynich_20261028/controls/generated/naibbe_ciphertext.txt"
    tm = arch / "voynich_phase6/data/timm_generated_text.txt"
    for name, p in (("Naibbe", nb), ("Timm", tm)):
        out[name] = [w for l in open(p) if not l.startswith("#") for w in l.split() if w.isalpha()]
    timm = [[w for w in l.split() if w.isalpha()] for l in open(tm) if not l.startswith("#")]
    return out, timm


def pour(L, stream, rng, rule, noise=1.0, spellings=5):
    mv = statistics.mean(len(w) for l in L for w in l["w"])
    ms = statistics.mean(map(len, stream[:20000]))
    scale = (ms + 1) / (mv + 1)
    by = collections.defaultdict(list)
    for w, c in collections.Counter(stream).items():
        by[w[0]].append((w, c))
    pool = {k: ([w for w, _ in v], [c for _, c in v]) for k, v in by.items()}
    out, j = [], 0
    for line in L:
        room = (width(line["w"]) + rng.uniform(0, noise * (mv + 1))) * scale
        limit = rng.uniform(0, 2 * (ms + 1))
        got, used = [], -1
        while True:
            w = stream[j % len(stream)]
            if got and rule == "threshold" and room - used < limit:
                break
            if got and rule != "threshold" and used + 1 + len(w) > room:
                if rule == "fit":
                    words, counts = pool[w[0]]
                    ok = [x for x in rng.choices(words, counts, k=spellings) if len(x) <= room - used - 1]
                    if ok:
                        x = max(ok, key=len)
                        got.append(x)
                        used += 1 + len(x)
                        j += 1
                        continue
                break
            got.append(w)
            used += 1 + len(w)
            j += 1
        out.append(got)
    return out


def own_lines(lines, pages):
    tg = []
    for i, ws in enumerate(lines):
        if len(ws) < 3:
            continue
        near = [j for j in (i - 1, i + 1) if 0 <= j < len(lines) and pages[j] == pages[i] and lines[j]]
        if near:
            tg.append((i, near))
    return tg


def gibberish(dl):
    lines, pages = [], []
    for f in sorted((dl / "gaskell/gib").glob("*.txt")):
        pg = 0
        for raw in open(f, encoding="utf-8", errors="replace"):
            if re.match(r"\s*_{3,}", raw):
                pg += 1
                continue
            ws = re.findall(r"[^\W\d_]+", raw.lower())
            lines.append(ws)
            pages.append((f.stem, pg) if ws else (f.stem, pg, len(lines)))
    return lines, pages


def run(ivt, arch, dl, seed):
    out = {}
    rng = lambda *tag: random.Random("|".join(map(str, (seed, *tag))))
    src, timm = sources(arch, dl)
    for ed, f in FILES.items():
        L = load(ivt / f)
        words, pages = [l["w"] for l in L], [l["page"] for l in L]
        tg, idx = targets(L), pairs(L)
        line_ids = [i for i, _ in tg]
        out[f"{ed}|targets"] = len(tg)
        out[f"{ed}|pairs"] = len(idx)
        for name in NAMES:
            for rule in RULES:
                k = f"{ed}|{name}|{rule}"
                pw = pour(L, src[name], rng(k, "pour"), rule)
                put(out, k, rows(pw, pages, tg), rng(k, "F"))
                out[f"{k}|short"] = shortening(pw, line_ids)
                lookahead(out, k, pw, pages, idx, rng(k, "G"))
        for key, pick in (("mean", statistics.mean), ("median", statistics.median)):
            names = NAMES[3:] if key == "mean" else NAMES
            for rule in RULES:
                out[f"{ed}|{key}|{rule}"] = pick([out[f"{ed}|{n}|{rule}|F"] for n in names])
            out[f"{ed}|{key}|bar"] = (out[f"{ed}|{key}|threshold"] + out[f"{ed}|{key}|fit"]) / 2
        out[f"{ed}|gate"] = int(min(out[f"{ed}|{n}|fit|lo"] for n in NAMES[3:])
                                > max(out[f"{ed}|{n}|threshold|hi"] for n in NAMES[3:]))
        out[f"{ed}|gate1"] = int(min(out[f"{ed}|{n}|fit|lo"] for n in NAMES)
                                 > max(out[f"{ed}|{n}|threshold|F"] for n in NAMES))
        subsets = {"all": lambda l: True, "A": lambda l: l["L"] == "A", "B": lambda l: l["L"] == "B",
                   "quire T": lambda l: l["Q"] == "T",
                   **{f"hand{h}": (lambda l, h=h: l["H"] == h) for h in "123"},
                   "hand2 M": lambda l: l["H"] == "2" and l["Q"] == "M",
                   "hand2 other": lambda l: l["H"] == "2" and l["Q"] != "M"}
        for name, keep in subsets.items():
            sub = [(i, n) for i, n in tg if keep(L[i])]
            k = f"{ed}|V|{name}"
            put(out, k, rows(words, pages, sub), rng(k))
            out[f"{k}|short"] = shortening(words, [i for i, _ in sub])
        put(out, f"{ed}|V|nom", rows(words, pages, [(i, n) for i, n in tg if not words[i][-1].endswith("m")]),
            rng(ed, "nom"))
        final = [(i, [i - 1]) for i, l in enumerate(L)
                 if l["end"] and not l["start"] and l["plain"] and len(l["w"]) >= 3 and i > 0
                 and L[i - 1]["page"] == l["page"] and full(L[i - 1])]
        put(out, f"{ed}|V|final", rows(words, pages, final), rng(ed, "final"))
        put(out, f"{ed}|V|penult", rows(words, pages, tg, 2), rng(ed, "penult"))
        for name in ("Naibbe", "Timm", "Latin"):
            for label, rule, spell in (("greedy", "greedy", 5), ("threshold", "threshold", 5), ("fit", "fit", 5),
                                       ("fit K=20", "fit", 20)):
                for noise in (0.0, 0.5, 1.0):
                    k = f"{ed}|b2|{name}|{label}|{noise:.1f}"
                    pw = pour(L, src[name], rng(k, "pour"), rule, noise, spell)
                    put(out, k, rows(pw, pages, tg), rng(k, "F"))
                    put(out, f"{k}|pen", rows(pw, pages, tg, 2), rng(k, "pen"))
    tp = [i // 29 for i in range(len(timm))]
    for name, lines, pages in (("Timm own", timm, tp), ("gibberish", *gibberish(dl))):
        tg = own_lines(lines, pages)
        put(out, f"own|{name}", rows(lines, pages, tg), rng(name))
        out[f"own|{name}|short"] = shortening(lines, [i for i, _ in tg])
    ok = all(out[f"{e}|gate"] for e in FILES)
    above = all(out[f"{e}|V|all|lo"] > out[f"{e}|mean|bar"] for e in FILES)
    below = all(out[f"{e}|V|all|hi"] < out[f"{e}|mean|bar"] for e in FILES)
    out["call"] = "control-failed" if not ok else "supported" if above else "refuted" if below else "undecided"
    return out


if __name__ == "__main__":
    ivt, arch, dl = map(Path, sys.argv[1:4])
    for k, v in run(ivt, arch, dl, int(sys.argv[4])).items():
        print(k, f"{v:.6f}" if isinstance(v, float) else v, sep="\t")
