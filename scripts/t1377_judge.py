"""T217 recount under the reviewed code's conventions; writes results/t1377/checks.csv."""
import csv
import math
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1377_recount as core  # noqa: E402
from t1377_recount import DL, DRAWS, latin_words  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "results/t1377"
GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
TEXTS = ("Latin", "A", "B")
# tokens, cells, excess, p, share: results/t217_218.md lines 5, 7, 8
LOGGED = {"Latin": (4591, 107, "0.1056", "0.002", "100"),
          "A": (4359, 143, "0.0272", "0.002", "26"),
          "B": (12113, 291, "0.0185", "0.002", "18")}
F215 = {"Latin": ("0.106", "0.002", None), "A": ("0.027", "0.002", "26"),
        "B": ("0.019", "0.002", "18")}


def voynich(keep_braces):
    """Per language: pages -> paragraphs -> lines -> words (glyph tuples)."""
    out = {"A": [], "B": []}
    lang, last = {}, {}
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not locus:
            continue
        page, mark, text = locus.groups()
        start = "<%>" in text or mark == "@"
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if keep_braces else "", text).replace(",", ".")
        words = [tuple(GLYPH.findall(w)) for w in text.split(".") if re.fullmatch("[a-z]+", w)]
        L = lang.get(page)
        if not words or L not in out:
            continue
        if last.get(L) != page:
            out[L].append([])
            last[L] = page
        if start or not out[L][-1]:
            out[L][-1].append([])
        out[L][-1][-1].append(words)
    return out


def flat(T):
    return [line for page in T for para in page for line in para]


def mean_len(words):
    return sum(map(len, words)) / len(words)


def latin(layout):
    words = [tuple(w) for w in latin_words(DL / "bible/Latin.xml")[:70000]]
    # the reviewed loader stops at the verse that passes 60000 words; far fewer are used here
    scale = mean_len(words[:20000]) / mean_len([w for line in flat(layout) for w in line])
    out, at = [], 0
    for page in layout:
        need = sum(len(line) for para in page for line in para)
        assert at + need <= 60000
        paras = []
        for para in page:
            body = para[:-1] if len(para) > 1 else para
            width = sum(sum(map(len, line)) for line in body) / len(body)
            count = sum(map(len, para))
            lines, cur, used = [], [], 0
            for w in words[at:at + count]:
                if cur and used + len(w) > width * scale:
                    lines.append(cur)
                    cur, used = [], 0
                cur.append(w)
                used += len(w)
            lines.append(cur)
            paras.append(lines)
            at += count
        out.append(paras)
    return out


def cells_reviewed(lines, order):
    cells = defaultdict(list)
    for line in lines:
        for prev, word in zip(line, line[1:]):
            if len(word) >= 2:
                cells[word[1:], prev[-1]].append((word[0], prev))
    keys = sorted(cells) if order else list(cells)
    return [cells[k] for k in keys
            if len(cells[k]) >= 10 and len({f for f, _ in cells[k]}) >= 2]


def judged(lines):
    core.cells_of = lambda ls: cells_reviewed(ls, True)
    return core.measure(lines)


def replay(lines):
    """Same seed and draw order as the reviewed code; a diagnostic that decides nothing."""
    cells = cells_reviewed(lines, False)
    total = sum(map(len, cells))

    def mi(pairs):
        n = len(pairs)
        a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
        return sum(c / n * math.log2(c * n / (a[x] * b[y]))
                   for (x, y), c in Counter(pairs).items())

    def score(cs):
        return sum(len(c) / total * mi(c) for c in cs)

    real = score(cells)
    rng = random.Random(4)
    null = [score([list(zip([p for _, p in c], rng.sample([f for f, _ in c], len(c))))
                   for c in cells]) for _ in range(DRAWS)]
    hits = sum(x >= real for x in null)
    return real - sum(null) / DRAWS, (1 + hits) / (DRAWS + 1)


MODEL3 = [("report Model 3 tokens", "6618"), ("report Model 3 cells", "223"),
          ("report Model 3 excess", "0.0055"), ("report Model 3 p", "0.174"),
          ("report Model 3 share %", "5"), ("F215 Model 3 excess", "0.006"),
          ("F215 Model 3 share %", "5"), ("F215 Model 3 p", "0.17")]


def where(name):
    source, text = name.split()[:2]
    if source == "call":
        return "tasks.csv:218"
    if source == "F215":
        return "findings.csv:216"
    line = {"Latin": 5, "Model": 6, "A": 7, "B": 8}[text]
    return f"results/t217_218.md:{line}"


def half(printed):
    return 0.5 * 10 ** -len(printed.partition(".")[2])


def p_tol(logged_p, own_hits, printed):
    target_hits = round(float(logged_p) * (DRAWS + 1)) - 1
    pbar = (target_hits + own_hits + 1) / (2 * DRAWS + 2)
    return 4 * math.sqrt(2 * pbar * (1 - pbar) / DRAWS) + half(printed)


def rows(res):
    lx = res["Latin"]
    out = []
    for name in TEXTS:
        r = res[name]
        tok, cells, excess, p, share = LOGGED[name]
        own_share = 100 * r["excess"] / lx["excess"]
        se_share = abs(own_share) * math.hypot(r["se"] / r["excess"], lx["se"] / lx["excess"])
        if name == "Latin":
            se_share = 0.0
        out.append((f"report {name} tokens", tok, r["tokens"], 0, abs(r["tokens"] - tok) == 0))
        out.append((f"report {name} cells", cells, r["cells"], 0, abs(r["cells"] - cells) == 0))
        for source, e, pv, sh in (("report", excess, p, share), ("F215", *F215[name])):
            tol = 4 * math.sqrt(2) * r["se"] + half(e)
            out.append((f"{source} {name} excess", e, f"{r['excess']:.6f}", f"{tol:.6f}",
                        abs(r["excess"] - float(e)) <= tol))
            tol = p_tol(pv, r["hits"], pv)
            out.append((f"{source} {name} p", pv, f"{r['p']:.6f}", f"{tol:.6f}",
                        abs(r["p"] - float(pv)) <= tol))
            if sh is not None:
                tol = 4 * math.sqrt(2) * se_share + 0.5
                out.append((f"{source} {name} share %", sh, f"{own_share:.3f}", f"{tol:.3f}",
                            abs(own_share - float(sh)) <= tol))
    a, b = (100 * res[n]["excess"] / lx["excess"] for n in ("A", "B"))
    out.append(("call Latin excess > 0 and p < 0.01", "yes",
                "yes" if lx["excess"] > 0 and lx["p"] < 0.01 else "no", 0,
                lx["excess"] > 0 and lx["p"] < 0.01))
    out.append(("call B share <= 25 (junction-like)", "yes", f"{b:.3f}", 0, b <= 25))
    out.append(("call A share > 25 and < 75 (over the bar)", "yes", f"{a:.3f}", 0, 25 < a < 75))
    return out


def main():
    results = {}
    for label, keep in (("committed", True), ("braces-deleted", False)):
        v = voynich(keep)
        texts = {"Latin": flat(latin(v["B"])), "A": flat(v["A"]), "B": flat(v["B"])}
        results[label] = {n: judged(t) for n, t in texts.items()}
        for n in TEXTS:
            r = results[label][n]
            ex, p = replay(texts[n])
            print(f"{label} {n}: tokens={r['tokens']} cells={r['cells']} mi={r['mi']:.6f} "
                  f"null={r['null']:.6f} excess={r['excess']:+.6f} se={r['se']:.6f} "
                  f"hits={r['hits']} share={100 * r['excess'] / results[label]['Latin']['excess']:.3f}"
                  f" | seed-4 replay excess={ex:+.6f} p={p:.6f}", flush=True)
    checked = {label: rows(res) for label, res in results.items()}
    passes = {label: sum(row[4] for row in rs) for label, rs in checked.items()}
    judge = "committed" if passes["committed"] >= passes["braces-deleted"] else "braces-deleted"
    other = next(k for k in checked if k != judge)
    with open(OUT / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "where", "T217", "recount", "tolerance", "deciding", "pass",
                    f"recount_{other}", f"pass_{other}"])
        for row, alt in zip(checked[judge], checked[other]):
            w.writerow([row[0], where(row[0]), *row[1:4], "yes", "yes" if row[4] else "no",
                        alt[2], "yes" if alt[4] else "no"])
        for name, value in MODEL3:
            w.writerow([name, where(name), value, "", "", "no", "not run", "", ""])
    for label, rs in checked.items():
        print(f"{label}: {passes[label]}/{len(rs)} pass; failing: "
              f"{[row[0] for row in rs if not row[4]]}")
    print(f"judged reading: {judge}")


if __name__ == "__main__":
    main()
