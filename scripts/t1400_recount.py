"""T1400: recount of T190 and T195. Usage: t1400_recount.py IVTFF_DIR OUT_JSON"""
import hashlib
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BASE = dict(lines="zl", odd="ge", scope="all", drop_first=True, braces="keep", comma="split",
            pf="keep_marks", seed=1400, draws=500)


def below_normal():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def load_map():
    return json.loads((ROOT / "artifact" / "data.json").read_text(encoding="utf-8"))["folios"]


def zl_pages(path, braces, comma):
    pages, cur = [], None
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        head = re.match(r"<(f[^.,>]+)>\s*(.*)", raw)
        if head:
            lang = re.search(r"\$L=(\w)", head.group(2))
            cur = dict(f=head.group(1), lang=lang.group(1) if lang else None, lines=[])
            pages.append(cur)
            continue
        locus = re.match(r"<(f[^.>]+)\.[^,>]+,.(.)[^>]*>\s*(.*)", raw)
        if not locus or locus.group(2) != "P":
            continue
        assert locus.group(1) == cur["f"], raw
        text = locus.group(3)
        first = "<%>" in text
        text = text.replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if braces == "delete" else re.sub(r"[{}]", "", text)
        sep = r"[.,\s]+" if comma == "split" else r"[.\s]+"
        if comma != "split":
            text = text.replace(",", "")
        words = [w for w in re.split(sep, text) if re.fullmatch(r"[a-z]+", w)]
        cur["lines"].append((first, words, f"{path.name}:{raw.split('>')[0]}>"))
    return [p for p in pages if p["lines"]]


def build(cfg, ivtff):
    """Return pages of (first_flag, [(word, score)]) and the count of words with no score."""
    folios = load_map()
    table = {}
    for fo in folios:
        for line in fo["lines"]:
            for tok in line:
                assert table.setdefault((fo["lang"], tok[0]), tok[5]) == tok[5], tok
    missing = 0
    pages = []
    if cfg["lines"] == "data":
        for fo in folios:
            pages.append((fo["f"], fo["lang"],
                          [(ln[0][1] == "P", [(t[0], t[5]) for t in ln]) for ln in fo["lines"]]))
    else:
        for p in zl_pages(ivtff / "ZL3b-n.txt", cfg["braces"], cfg["comma"]):
            lines = []
            for first, words, _ in p["lines"]:
                kept = [(w, table[(p["lang"], w)]) for w in words if (p["lang"], w) in table]
                missing += len(words) - len(kept)
                lines.append((first, kept))
            pages.append((p["f"], p["lang"], lines))
    return folios, pages, missing


def cuts(cfg, folios, pages):
    """Score a token must reach to be odd, per language (None = shared)."""
    def cut(scores):
        s = sorted(scores, reverse=True)
        return s[max(math.floor(len(s) * 0.05), 1) - 1], len(s)

    if cfg["scope"] == "all":
        c = cut([t[5] for fo in folios for ln in fo["lines"] for t in ln])
        return {None: c}
    return {L: cut([t[5] for fo in folios if fo["lang"] == L for ln in fo["lines"] for t in ln])
            for L in sorted({fo["lang"] for fo in folios}, key=str)}


def is_odd(cfg, cut, lang, score):
    c = cut[None if cfg["scope"] == "all" else lang][0]
    return score >= c if cfg["odd"] == "ge" else score > c


def test(cfg, pages, cut, nopf):
    if nopf and cfg["pf"] == "recompute":
        rest = sorted((s for _, _, ls in pages for _, ws in ls for w, s in ws
                       if not set("pf") & set(w)), reverse=True)
        cut = {k: (rest[math.floor(len(rest) * 0.05) - 1], len(rest)) for k in cut}
    counts = []
    for _, lang, lines in pages:
        flags, per = [], []
        for first, words in lines:
            if cfg["drop_first"]:
                words = words[1:]
            if nopf:
                words = [(w, s) for w, s in words if "p" not in w and "f" not in w]
            flags.append(first)
            per.append((sum(is_odd(cfg, cut, lang, s) for _, s in words), len(words)))
        counts.append((flags, per))

    def pooled(labels):
        a = b = 0
        for flags, (_, per) in zip(labels, counts):
            for f, (x, n) in zip(flags, per):
                if f:
                    a += x
                    b += n
        return a, b

    obs_a, obs_b = pooled([f for f, _ in counts])
    rng = random.Random(cfg["seed"])
    shares, hits = [], 0
    for _ in range(cfg["draws"]):
        labels = []
        for flags, _ in counts:
            lab = flags[:]
            rng.shuffle(lab)
            labels.append(lab)
        a, b = pooled(labels)
        shares.append(a / b)
        hits += a * obs_b >= obs_a * b
    mean = math.fsum(shares) / len(shares)
    sd = math.sqrt(math.fsum((x - mean) ** 2 for x in shares) / (len(shares) - 1))
    other_a = sum(x for f, per in counts for l, (x, _) in zip(f, per) if not l)
    other_b = sum(n for f, per in counts for l, (_, n) in zip(f, per) if not l)
    return dict(odd_first=obs_a, words_first=obs_b, share_first=obs_a / obs_b,
                odd_other=other_a, words_other=other_b, share_other=other_a / other_b,
                null_mean=mean, null_sd=sd, hits=hits, draws=cfg["draws"],
                p=(1 + hits) / (1 + cfg["draws"]))


def run(cfg, ivtff):
    folios, pages, missing = build(cfg, ivtff)
    cut = cuts(cfg, folios, pages)
    tokens = [(fo["lang"], t[5]) for fo in folios for ln in fo["lines"] for t in ln]
    firsts = [(f, ws) for f, _, ls in pages for first, ws in ls if first]
    return dict(cfg=cfg, pages=len(pages), lines=sum(len(ls) for _, _, ls in pages),
                paragraphs=len(firsts), words_without_score=missing,
                map_tokens=len(tokens), map_odd=sum(is_odd(cfg, cut, L, s) for L, s in tokens),
                cut={str(k): v[0] for k, v in cut.items()},
                t190=test(cfg, pages, cut, False), t195=test(cfg, pages, cut, True))


VARIANTS = {
    "primary": {},
    "data_lines": dict(lines="data"),
    "odd_strict": dict(odd="gt"),
    "odd_per_language": dict(scope="lang"),
    "first_word_kept": dict(drop_first=False),
    "braces_deleted": dict(braces="delete"),
    "comma_joins": dict(comma="join"),
    "pf_cut_recomputed": dict(pf="recompute"),
    "seed_2": dict(seed=2),
    "draws_10000": dict(draws=10000),
}


def main():
    below_normal()
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    res = {name: run({**BASE, **change}, ivtff) for name, change in VARIANTS.items()}
    res["inputs"] = {
        "ZL3b-n.txt": hashlib.sha256((ivtff / "ZL3b-n.txt").read_bytes()).hexdigest(),
        "data.json": hashlib.sha256((ROOT / "artifact" / "data.json").read_bytes()
                                    .replace(b"\r\n", b"\n")).hexdigest(),
    }
    out.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    for name in VARIANTS:
        r = res[name]
        print(name, "para", r["paragraphs"], "cut", r["cut"], "miss", r["words_without_score"],
              "|", " | ".join(
                  "{} {}/{}={:.4%} null {:.4%} hits {}/{} p {:.4f}".format(
                      k, r[k]["odd_first"], r[k]["words_first"], r[k]["share_first"],
                      r[k]["null_mean"], r[k]["hits"], r[k]["draws"], r[k]["p"])
                  for k in ("t190", "t195")))


if __name__ == "__main__":
    main()
