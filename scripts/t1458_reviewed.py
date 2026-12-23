"""T1458 under T418b's reading, with own code and seeds.
Usage: t1458_reviewed.py DL_DIR REPORT_MD OUT_CSV CHECKS_CSV"""
import csv
import html
import math
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1458_recount import IT, ZL, by_section, excess_p, heterogeneity, mean  # noqa: E402

N_HET, N_EXC, N_CI = 10000, 5000, 2000
POURS, TARGET = 20, 0.017
TESTED = {"A": ("H", "P"), "B": ("H", "B", "S")}
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
PF = {"p", "f", "cph", "cfh"}
FOLDS = {"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}
BARS = {"none het A": ("<=", 3), "none het B": ("<=", 3), "none recipe": ("<=", 3),
        "uniform recipe": (">=", 10), "uniform het A": ("<=", 3), "uniform het B": ("<=", 3),
        "herbal het B": (">=", 10)}


def load_lines(path):
    lang, out = {}, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            lang[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        start, end = "<%>" in text or m[2] == "@", "<$>" in text
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        words = [GLYPH.findall(w) for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append({"lang": lang[m[1]], "page": m[1], "words": words, "start": start, "end": end})
    return out


def sections(path):
    out = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if m:
            out[m[1]] = dict(re.findall(r"\$(\w)=(\w+)", m[2])).get("I", "?")
    return out


def paragraphs(lines):
    paras, cur = [], []
    for i, line in enumerate(lines):
        if cur and (line["start"] or lines[cur[-1]]["page"] != line["page"]):
            paras.append(cur)
            cur = []
        cur.append(i)
        if line["end"]:
            paras.append(cur)
            cur = []
    if cur:
        paras.append(cur)
    return paras


def head_indices(lines):
    """page -> indices of the head lines, kept when the first paragraph and one more have 2+ lines."""
    first, long = {}, {}
    for para in paragraphs(lines):
        page = lines[para[0]]["page"]
        first.setdefault(page, para)
        if len(para) >= 2:
            long.setdefault(page, []).append(para[0])
    return {p: h for p, h in long.items() if len(h) >= 2 and len(first[p]) >= 2}


def share(words):
    n = sum(map(len, words))
    return sum(g in PF for w in words for g in w) / n if n else 0.0


def page_values(lines, lang, sec, replaced=None):
    idx = [i for i, line in enumerate(lines) if line["lang"] == lang]
    sub = [lines[i] for i in idx]
    pages, vals = [], []
    for page, heads in head_indices(sub).items():
        s = [share(replaced.get(idx[h], sub[h]["words"]) if replaced else sub[h]["words"]) for h in heads]
        total, k = sum(s), len(s)
        vals.append({"head": s[0], "later": s[1:], "d": s[0] - (total - s[0]) / (k - 1),
                     "choices": [x - (total - x) / (k - 1) for x in s]})
        pages.append({"page": page, "sec": sec.get(page, "?"), "lang": lang})
    return pages, vals


def voynich(dl, sec, rows):
    for name, fname in (("ZL", ZL), ("IT2a", IT)):
        lines = load_lines(dl / "ivtff" / fname)
        for lang in "AB":
            pages, vals = page_values(lines, lang, sec)
            secs = by_section(pages, vals, lang)
            for s, vs in secs.items():
                key = f"{lang} {s}"
                rng = random.Random(f"t1458 reviewed {name} {key}")
                ds = [v["d"] for v in vs]
                rows.append((name, key, "pages", len(vs), ""))
                rows.append((name, key, "head", mean([v["head"] for v in vs]), ""))
                rows.append((name, key, "later", mean([x for v in vs for x in v["later"]]), ""))
                rows.append((name, key, "D", mean(ds), ""))
                boots = sorted(mean(rng.choices(ds, k=len(ds))) for _ in range(N_CI))
                for stat, q, pick in (("ci_lo", 0.025, 50), ("ci_hi", 0.975, 1949)):
                    half = math.sqrt(N_CI * q * (1 - q))
                    se = (boots[min(N_CI - 1, round(pick + half))] - boots[max(0, round(pick - half))]) / 2
                    rows.append((name, key, stat, boots[pick], se))
                p = excess_p(vs, N_EXC, rng)
                rows.append((name, key, "excess_p", p, math.sqrt(p * (1 - p) / N_EXC)))
            groups = [[v["d"] for v in secs[s]] for s in TESTED[lang]]
            q, p = heterogeneity(groups, N_HET, random.Random(f"t1458 reviewed {name} {lang} het"))
            rows.append((name, lang, "Q", q, ""))
            rows.append((name, lang, "het_p", p, math.sqrt(p * (1 - p) / N_HET)))


def latin_words(path):
    raw = path.read_text(encoding="utf-8")
    out = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        for word in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            text = "".join(c for c in unicodedata.normalize("NFD", word) if unicodedata.category(c) != "Mn")
            text = "".join(FOLDS.get(c, c) for c in text.lower())
            text = "".join(c for c in text if c.isalpha())
            text = text.replace("w", "uu").replace("j", "i").replace("k", "c")
            if text:
                out.append(tuple(text))
    return out


def pour(lines, words, at):
    out = []
    for line in lines:
        n = len(line["words"])
        out.append(dict(line, words=[words[i % len(words)] for i in range(at, at + n)]))
        at += n
    return out


def plant(lines, pool, q, keep, rng):
    out = {}
    seen = set()
    for para in paragraphs(lines):
        page = lines[para[0]]["page"]
        if page in seen:
            continue
        seen.add(page)
        if len(para) >= 2 and keep(page):
            out[para[0]] = [rng.choice(pool) if rng.random() < q else w for w in lines[para[0]]["words"]]
    return out


def mean_b(lines, sec, replaced=None):
    return mean([v["d"] for v in page_values(lines, "B", sec, replaced)[1]])


def controls(dl, sec, rows):
    zl = load_lines(dl / "ivtff" / ZL)
    words = latin_words(dl / "bible" / "Latin.xml")
    pool = sorted({w for w in words if "p" in w or "f" in w})
    step = len(words) // POURS
    pours = [pour(zl, words, k * step) for k in range(POURS)]
    base = [mean_b(x, sec) for x in pours]
    for i in range(1, 26):
        q = 0.02 * i
        uniform = [plant(x, pool, q, lambda page: True, random.Random(f"t1458 uniform {k}"))
                   for k, x in enumerate(pours)]
        added = [mean_b(x, sec, pl) - b for x, pl, b in zip(pours, uniform, base)]
        if mean(added) >= TARGET:
            break
    else:
        raise SystemExit("no plant rate reaches the target")
    herbal = [plant(x, pool, q, lambda page: sec.get(page) == "H", random.Random(f"t1458 herbal {k}"))
              for k, x in enumerate(pours)]
    rng = random.Random("t1458 reviewed controls")
    count = dict.fromkeys(BARS, 0)
    for k, lines in enumerate(pours):
        for tag, rep in (("none", None), ("uniform", uniform[k]), ("herbal", herbal[k])):
            for lang in "AB":
                key = f"{tag} het {lang}"
                if key not in count and f"{tag} recipe" not in count:
                    continue
                pages, vals = page_values(lines, lang, sec, rep)
                secs = by_section(pages, vals, lang)
                if key in count:
                    groups = [[v["d"] for v in secs[s]] for s in TESTED[lang]]
                    count[key] += heterogeneity(groups, N_HET, rng)[1] <= 0.05
                if lang == "B" and f"{tag} recipe" in count:
                    count[f"{tag} recipe"] += excess_p(secs["S"], N_EXC, rng) <= 0.05
        print("pour", k, flush=True)
    for key, value in count.items():
        rows.append(("control", key, "count", value, ""))
    rows.append(("control", "uniform", "q", q, ""))
    m = mean(added)
    se = math.sqrt(sum((v - m) ** 2 for v in added) / (len(added) - 1) / len(added))
    rows.append(("control", "uniform", "added_D_B", m, se))


def targets(report):
    """(text, key, stat) -> (printed value, line number) from the report's tables."""
    out = {}
    count_keys = {"No plant: heterogeneity": ("none het A", "none het B"),
                  "No plant: recipe": ("none recipe",),
                  "Uniform plant: recipe": ("uniform recipe",),
                  "Uniform plant: heterogeneity": ("uniform het A", "uniform het B"),
                  "Herbal-only plant": ("herbal het B",)}
    for no, line in enumerate(report.read_text().splitlines(), 1):
        cells = [c.strip() for c in line.strip("|").split("|")]
        m = re.search(r"at q ([\d.]+) \(mean added D \+([\d.]+) in B", line)
        if m:
            out["control", "uniform", "q"] = (m[1], no)
            out["control", "uniform", "added_D_B"] = (m[2], no)
        for prefix, keys in count_keys.items():
            if line.startswith("| " + prefix):
                for key, value in zip(keys, cells[1].split("/")):
                    out["control", key, "count"] = (value.strip(), no)
        if not cells[0].startswith("Voynich "):
            continue
        name, lang = cells[0].split()[1], cells[1]
        if len(cells) == 8:
            key = f"{lang} {cells[2].split()[0]}"
            head, later = cells[4].split("/")
            lo, hi = cells[6].split(" to ")
            for stat, value in (("pages", cells[3]), ("head", head), ("later", later), ("D", cells[5]),
                                ("ci_lo", lo), ("ci_hi", hi), ("excess_p", cells[7])):
                out[name, key, stat] = (value.strip(), no)
        else:
            out[name, lang, "Q"] = (cells[2], no)
            out[name, lang, "het_p"] = (cells[3], no)
    return out


def half_digit(text):
    return 0.5 * 10 ** -len(text.partition(".")[2])


def pooled_se(hits_t, hits_o, n_t, n_o):
    pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2)
    return math.sqrt(pbar * (1 - pbar) / n_t), math.sqrt(pbar * (1 - pbar) / n_o)


def judge(stat, text, value, se, printed):
    """Return (tolerance, pass)."""
    target, half = float(printed), half_digit(printed)
    if stat in ("pages", "head", "later", "D", "Q", "q"):
        return f"{half:g} (exact)", abs(value - target) <= half + 1e-9
    if stat == "count":
        if value in (0, 20) or target in (0, 20):
            a, b = pooled_se(target, value, 20, 20)
        else:
            a, b = (math.sqrt(x / 20 * (1 - x / 20) / 20) for x in (target, value))
        tol = 4 * 20 * math.hypot(a, b) + half
    elif stat in ("excess_p", "het_p"):
        n = N_HET if stat == "het_p" else N_EXC
        floor = 1 / (n + 1)
        edge = any(x <= floor + half or x >= 1 for x in (target, value))
        if edge:
            a, b = pooled_se(*(min(n, max(0, round(x * (n + 1) - 1))) for x in (target, value)), n, n)
        else:
            a, b = math.sqrt(target * (1 - target) / n), se
        tol = 4 * math.hypot(a, b) + half
    else:
        tol = 4 * math.sqrt(2) * se + half
    return f"{tol:.6f}", abs(value - target) <= tol + 1e-12


F449 = [("ZL", "A H", "D", "+.026"), ("IT2a", "A H", "D", "+.025"), ("ZL", "A H", "excess_p", ".0002"),
        ("IT2a", "A H", "excess_p", ".0002"), ("ZL", "A P", "D", "+.007"), ("IT2a", "A P", "D", "+.008"),
        ("ZL", "B H", "D", "+.015"), ("IT2a", "B H", "D", "+.018"), ("ZL", "B B", "D", "+.015"),
        ("ZL", "B S", "D", "+.003"), ("IT2a", "B S", "D", "+.005"), ("ZL", "B S", "excess_p", ".34"),
        ("IT2a", "B S", "excess_p", ".22"), ("ZL", "A", "het_p", ".18"), ("IT2a", "A", "het_p", ".19"),
        ("ZL", "B", "het_p", ".44"), ("IT2a", "B", "het_p", ".49"),
        ("control", "herbal het B", "count", "10")]
UNTESTED = {"A S", "A T", "B C", "B T"}


def outcomes(got):
    ok = {k: (got["control", k, "count"][0] <= n if op == "<=" else got["control", k, "count"][0] >= n)
          for k, (op, n) in BARS.items()}
    out = [(f"bar {k}", "pass", "pass" if v else "fail") for k, v in ok.items()]
    ctl = all(ok.values())
    out.append(("controls", "pass", "pass" if ctl else "fail"))
    for lang in "AB":
        a, b = got["ZL", lang, "het_p"][0], got["IT2a", lang, "het_p"][0]
        v = ("control-failed" if not ctl else "differ" if a <= .01 and b <= .01
             else "same" if a > .05 and b > .05 else "undecided")
        out.append((f"call heterogeneity {lang}", "same", v))
    a, b = got["ZL", "B S", "excess_p"][0], got["IT2a", "B S", "excess_p"][0]
    v = "control-failed" if not ctl else "present" if a <= .01 and b <= .01 else "not shown"
    out.append(("call recipes", "not shown", v))
    return out


def fmt(x):
    return f"{x:.6f}" if isinstance(x, float) else x


def main():
    dl, report = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    sec = sections(dl / "ivtff" / ZL)
    rows = []
    voynich(dl, sec, rows)
    controls(dl, sec, rows)
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("text", "key", "stat", "value", "se"))
        w.writerows((a, b, c, fmt(v), fmt(se)) for a, b, c, v, se in rows)
    got = {(a, b, c): (v, se) for a, b, c, v, se in rows}
    want = targets(report)
    checks = []
    for key, (printed, no) in want.items():
        value, se = got[key]
        tol, ok = judge(key[2], printed, value, se, printed)
        checks.append((" ".join(key), printed, fmt(value), tol, "yes" if ok else "NO",
                       "no" if key[1] in UNTESTED else "yes", f"results/t418b/t418b.md:{no}"))
    ledger = report.parents[2] / "findings.csv"
    line = next(i for i, x in enumerate(ledger.read_text().splitlines(), 1) if x.startswith("F449,"))
    for text, key, stat, printed in F449:
        value, se = got[text, key, stat]
        tol, ok = judge(stat, printed, value, se, printed)
        checks.append((f"F449 {text} {key} {stat}", printed, fmt(value), tol, "yes" if ok else "NO", "yes",
                       f"findings.csv:{line}"))
    for name, target, own in outcomes(got):
        checks.append((name, target, own, "exact", "yes" if target == own else "NO", "yes",
                       "results/t418b/t418b.md"))
    with open(sys.argv[4], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("name", "T418", "recount", "tolerance", "pass", "deciding", "source"))
        w.writerows(checks)
    fails = [c for c in checks if c[4] == "NO"]
    print(f"{len(checks)} checks, {len(fails)} failing")
    for c in fails:
        print(*c, sep=" | ")


if __name__ == "__main__":
    main()
