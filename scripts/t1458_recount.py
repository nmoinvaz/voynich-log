"""T1458: independent recount of T418b. Usage: t1458_recount.py DL_DIR OUT_CSV"""
import csv
import math
import random
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path

N_VOY = 10000
N_CTL = 2000
POURS = 20
Q_PLANT = 0.14
MIN_PAGES = 10
ZL = "ZL3b-n.txt"
IT = "IT2a-n.txt"

PAGE = re.compile(r"^<(f\w+)>\s*<!(.*)>")
LOCUS = re.compile(r"^<(f\w+)\.[^,>]+,.([A-Z])\w*>\s*(.*)$")


def clean_words(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    text = re.sub(r"@\d+;", "", text)
    words = (re.sub(r"[^a-z]", "", w.lower()) for w in re.split(r"[.,\s]+", text))
    return [w for w in words if w]


def load_pages(path):
    header, paras, open_para = {}, {}, {}
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#"):
            continue
        m = PAGE.match(line)
        if m:
            header[m[1]] = dict(re.findall(r"\$(\w)=(\w)", m[2]))
            continue
        m = LOCUS.match(line)
        if not m or m[2] != "P":
            continue
        page, text = m[1], m[3]
        plist = paras.setdefault(page, [])
        if "<%>" in text or not open_para.get(page):
            plist.append([])
            open_para[page] = True
        plist[-1].append(clean_words(text))
        if "<$>" in text:
            open_para[page] = False
    pages = []
    for page, plist in paras.items():
        h = header.get(page, {})
        good = [p for p in plist if len(p) >= 2]
        if len(good) >= 2 and "L" in h:
            pages.append({"page": page, "sec": h.get("I", "?"), "lang": h["L"], "paras": good})
    return pages


def share(words):
    letters = "".join(words)
    return (letters.count("p") + letters.count("f")) / len(letters) if letters else 0.0


def page_values(head_lines):
    s = [share(w) for w in head_lines]
    total = sum(s)
    k = len(s)
    return {"head": s[0], "later": (total - s[0]) / (k - 1), "d": s[0] - (total - s[0]) / (k - 1),
            "choices": [x - (total - x) / (k - 1) for x in s]}


def mean(xs):
    return sum(xs) / len(xs)


def excess_p(vals, n, rng):
    obs = sum(v["d"] for v in vals) - 1e-12
    hits = 0
    choices = [v["choices"] for v in vals]
    rnd = rng.random
    for _ in range(n):
        if sum(c[int(rnd() * len(c))] for c in choices) >= obs:
            hits += 1
    return (1 + hits) / (n + 1)


def bootstrap_ci(ds, n, rng):
    k = len(ds)
    boots = sorted(mean(rng.choices(ds, k=k)) for _ in range(n))
    out = []
    for q in (0.025, 0.975):
        rank = q * n
        half = math.sqrt(n * q * (1 - q))
        lo = boots[max(0, int(round(rank - half)))]
        hi = boots[min(n - 1, int(round(rank + half)))]
        out.append((boots[min(n - 1, int(rank))], (hi - lo) / 2))
    return out


def q_stat(groups):
    everything = [d for g in groups for d in g]
    grand = mean(everything)
    return sum(len(g) * (mean(g) - grand) ** 2 for g in groups)


def heterogeneity(groups, n, rng):
    obs = q_stat(groups)
    flat = [d for g in groups for d in g]
    sizes = [len(g) for g in groups]
    grand = mean(flat)
    hits = 0
    for _ in range(n):
        rng.shuffle(flat)
        start, q = 0, 0.0
        for size in sizes:
            q += size * (sum(flat[start:start + size]) / size - grand) ** 2
            start += size
        if q >= obs - 1e-15:
            hits += 1
    return obs, (1 + hits) / (n + 1)


def by_section(pages, vals, lang):
    secs = {}
    for page, v in zip(pages, vals):
        if page["lang"] == lang:
            secs.setdefault(page["sec"], []).append(v)
    return dict(sorted(secs.items()))


def voynich(dl, rows):
    for name, fname in (("ZL", ZL), ("IT2a", IT)):
        pages = load_pages(dl / "ivtff" / fname)
        vals = [page_values([p[0] for p in pg["paras"]]) for pg in pages]
        rows.append((name, "heads", "all", sum(len(p["paras"]) for p in pages), ""))
        for lang in "AB":
            secs = by_section(pages, vals, lang)
            for sec, vs in secs.items():
                key = f"{lang} {sec}"
                rng = random.Random(f"t1458 {name} {key}")
                ds = [v["d"] for v in vs]
                rows.append((name, key, "pages", len(vs), ""))
                rows.append((name, key, "head", mean([v["head"] for v in vs]), ""))
                rows.append((name, key, "later", mean([v["later"] for v in vs]), ""))
                rows.append((name, key, "D", mean(ds), ""))
                (lo, lose), (hi, hise) = bootstrap_ci(ds, N_VOY, rng)
                rows.append((name, key, "ci_lo", lo, lose))
                rows.append((name, key, "ci_hi", hi, hise))
                p = excess_p(vs, N_VOY, rng)
                rows.append((name, key, "excess_p", p, math.sqrt(p * (1 - p) / N_VOY)))
            groups = [[v["d"] for v in vs] for vs in secs.values() if len(vs) >= MIN_PAGES]
            q, p = heterogeneity(groups, N_VOY, random.Random(f"t1458 {name} {lang} het"))
            rows.append((name, lang, "Q", q, ""))
            rows.append((name, lang, "het_p", p, math.sqrt(p * (1 - p) / N_VOY)))


def latin_words(path):
    words = []
    for el in ET.parse(path).getroot().iter():
        if el.tag.rsplit("}", 1)[-1] == "seg" and el.text:
            text = unicodedata.normalize("NFD", el.text.lower())
            text = "".join(c for c in text if not unicodedata.combining(c))
            words += re.findall(r"[a-z]+", text)
    return words


def pour(pages, words, at):
    out = []
    for pg in pages:
        paras = []
        for para in pg["paras"]:
            lines = []
            for line in para:
                lines.append([words[i % len(words)] for i in range(at, at + len(line))])
                at += len(line)
            paras.append(lines)
        out.append(paras)
    return out, at


def controls(dl, rows):
    pages = load_pages(dl / "ivtff" / ZL)
    words = latin_words(dl / "bible" / "Latin.xml")
    pf = [w for w in words if "p" in w or "f" in w]
    count = dict.fromkeys(("none het A", "none het B", "none recipe", "uniform recipe",
                           "uniform het A", "uniform het B", "herbal het B"), 0)
    added = {"uniform": [], "herbal": []}
    rng = random.Random("t1458 controls")
    at = 0
    for _ in range(POURS):
        text, at = pour(pages, words, at)
        base_d = None
        for plant, tag in (("none", "none"), ("uniform", "uniform"), ("herbal", "herbal")):
            vals = []
            for pg, paras in zip(pages, text):
                heads = [p[0] for p in paras]
                if plant == "uniform" or (plant == "herbal" and pg["sec"] == "H"):
                    heads[0] = [rng.choice(pf) if rng.random() < Q_PLANT else w for w in heads[0]]
                vals.append(page_values(heads))
            sec = {lang: by_section(pages, vals, lang) for lang in "AB"}
            tested = {lang: {s: v for s, v in sec[lang].items() if len(v) >= MIN_PAGES}
                      for lang in "AB"}
            b_d = mean([v["d"] for vs in tested["B"].values() for v in vs])
            if base_d is None:
                base_d = b_d
            else:
                added[plant].append(b_d - base_d)
            for lang in "AB":
                key = f"{tag} het {lang}"
                if key in count:
                    groups = [[v["d"] for v in vs] for vs in tested[lang].values()]
                    count[key] += heterogeneity(groups, N_CTL, rng)[1] <= 0.05
            if f"{tag} recipe" in count:
                count[f"{tag} recipe"] += excess_p(tested["B"]["S"], N_CTL, rng) <= 0.05
    for key, value in count.items():
        rows.append(("control", key, "count", value, ""))
    for key, values in added.items():
        m = mean(values)
        se = math.sqrt(sum((v - m) ** 2 for v in values) / (len(values) - 1) / len(values))
        rows.append(("control", key, "added_D_B", m, se))


def main():
    dl, out = Path(sys.argv[1]).expanduser(), Path(sys.argv[2])
    rows = []
    voynich(dl, rows)
    print("voynich done", flush=True)
    controls(dl, rows)
    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("text", "key", "stat", "value", "se"))
        for text, key, stat, value, se in rows:
            w.writerow((text, key, stat, f"{value:.6f}" if isinstance(value, float) else value,
                        f"{se:.6f}" if isinstance(se, float) else se))


if __name__ == "__main__":
    main()
