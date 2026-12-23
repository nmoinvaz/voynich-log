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
            pf="keep_marks", seed=1400, draws=500, starts="pct", pageset="all", para="flag",
            min_lines=2, carry=True, pool="kept", null="page", index="floor")


def below_normal():
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)


def load_map():
    return json.loads((ROOT / "artifact" / "data.json").read_text(encoding="utf-8"))["folios"]


def zl_pages(path, braces, comma, starts, pageset):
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
        first = "<%>" in text or (starts == "map" and raw.split(",")[1][0] == "@")
        text = text.replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        text = re.sub(r"\{[^}]*\}", "", text) if braces == "delete" else re.sub(r"[{}]", "", text)
        sep = r"[.,\s]+" if comma == "split" else r"[.\s]+"
        if comma != "split":
            text = text.replace(",", "")
        words = [w for w in re.split(sep, text) if re.fullmatch(r"[a-z]+", w)]
        if words or pageset == "all":
            cur["lines"].append((first, words))
    if pageset == "ab":
        pages = [p for p in pages
                 if p["lang"] in ("A", "B") and re.fullmatch(r"f\d+[rv]\d?", p["f"])]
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
        for p in zl_pages(ivtff / "ZL3b-n.txt", cfg["braces"], cfg["comma"], cfg["starts"],
                          cfg["pageset"]):
            lines = []
            for first, words in p["lines"]:
                kept = [(w, table[(p["lang"], w)]) for w in words if (p["lang"], w) in table]
                missing += len(words) - len(kept)
                lines.append((first, kept))
            pages.append((p["f"], p["lang"], lines))
    return folios, pages, missing


def cut_of(cfg, scores):
    """floor: the floor(0.05 N)-th largest score. int95: sorted(scores)[int(0.95 N)]."""
    s = sorted(scores)
    if cfg["index"] == "int95":
        return s[int(.95 * len(s))]
    return s[len(s) - max(math.floor(len(s) * 0.05), 1)]


def cuts(cfg, folios, pages):
    """Score a token must reach to be odd, per language (None = shared)."""
    if cfg["scope"] == "all":
        return {None: cut_of(cfg, [t[5] for fo in folios for ln in fo["lines"] for t in ln])}
    return {L: cut_of(cfg, [t[5] for fo in folios if fo["lang"] == L
                            for ln in fo["lines"] for t in ln])
            for L in sorted({fo["lang"] for fo in folios}, key=str)}


def is_odd(cfg, cut, lang, score):
    c = cut[None if cfg["scope"] == "all" else lang]
    return score >= c if cfg["odd"] == "ge" else score > c


def paragraphs(cfg, pages):
    """Lines grouped from each start to the next; a page with no start continues the last one."""
    out, last = [], None
    for f, lang, lines in pages:
        for first, words in lines:
            if first or not out or (not cfg["carry"] and f != last):
                out.append([])
            out[-1].append((f, lang, words))
            last = f
    return [p for p in out if len(p) >= cfg["min_lines"]]


def regroup(cfg, pages, paras):
    """Pages again, with the first line of each kept paragraph flagged."""
    firsts = {id(p[0][2]) for p in paras}
    kept = {id(words) for p in paras for _, _, words in p}
    out = []
    for f, lang, lines in pages:
        ls = [(id(words) in firsts, words) for _, words in lines
              if cfg["pool"] == "all" or id(words) in kept]
        if ls:
            out.append((f, lang, ls))
    return out


def odd_counts(cfg, cut, lang, words, nopf):
    if cfg["drop_first"]:
        words = words[1:]
    if nopf:
        words = [(w, s) for w, s in words if "p" not in w and "f" not in w]
    return sum(is_odd(cfg, cut, lang, s) for _, s in words), len(words)


def test(cfg, pages, cut, nopf):
    if nopf and cfg["pf"] == "recompute":
        rest = cut_of(cfg, [s for _, _, ls in pages for _, ws in ls for w, s in ws
                            if not set("pf") & set(w)])
        cut = {k: rest for k in cut}
    paras = None
    if cfg["para"] == "map":
        paras = paragraphs(cfg, pages)
        pages = regroup(cfg, pages, paras)
    counts = [([first for first, _ in lines],
               [odd_counts(cfg, cut, lang, words, nopf) for _, words in lines])
              for _, lang, lines in pages]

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
    if cfg["null"] == "paragraph":
        per_para = [[odd_counts(cfg, cut, lang, words, nopf) for _, lang, words in p]
                    for p in paras]
    for _ in range(cfg["draws"]):
        if cfg["null"] == "paragraph":
            picked = [p[rng.randrange(len(p))] for p in per_para]
            a, b = sum(x for x, _ in picked), sum(n for _, n in picked)
        else:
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
    firsts = (paragraphs(cfg, pages) if cfg["para"] == "map"
              else [1 for _, _, ls in pages for first, _ in ls if first])
    return dict(cfg=cfg, pages=len(pages), lines=sum(len(ls) for _, _, ls in pages),
                paragraphs=len(firsts), words_without_score=missing,
                map_tokens=len(tokens), map_odd=sum(is_odd(cfg, cut, L, s) for L, s in tokens),
                cut={str(k): v for k, v in cut.items()},
                t190=test(cfg, pages, cut, False), t195=test(cfg, pages, cut, True))


# conventions of the reviewed scripts, with the null as T190's task row states it
JUDGED = dict(starts="map", pageset="ab", para="map", index="int95")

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
    "judged": JUDGED,
    "code_as_run": dict(JUDGED, lines="data", null="paragraph", seed=3),
    "code_null_seed_1400": dict(JUDGED, null="paragraph"),
    "judged_data_lines": dict(JUDGED, lines="data"),
    "judged_cut_floor": dict(JUDGED, index="floor"),
    "judged_seed_2": dict(JUDGED, seed=2),
    "judged_seed_3": dict(JUDGED, seed=3),
    "judged_draws_10000": dict(JUDGED, draws=10000),
    "judged_pool_all_lines": dict(JUDGED, pool="all"),
    "judged_one_line_paragraphs_kept": dict(JUDGED, min_lines=1),
    "judged_no_carry_over_pages": dict(JUDGED, carry=False),
    "judged_starts_pct_only": dict(JUDGED, starts="pct"),
    "judged_odd_per_language": dict(JUDGED, scope="lang"),
    "judged_odd_strict": dict(JUDGED, odd="gt"),
    "judged_braces_deleted": dict(JUDGED, braces="delete"),
    "judged_comma_joins": dict(JUDGED, comma="join"),
    "judged_pf_cut_recomputed": dict(JUDGED, pf="recompute"),
}


def rebuild_check(ivtff):
    """Lines of the ZL3b rebuild that differ from the map's, under the judged conventions."""
    cfg = {**BASE, **JUDGED}
    mine = build(cfg, ivtff)[1]
    theirs = build({**cfg, "lines": "data"}, ivtff)[1]
    a = {f: [(first, [w for w, _ in ws]) for first, ws in ls] for f, _, ls in mine}
    b = {f: [(first, [w for w, _ in ws]) for first, ws in ls] for f, _, ls in theirs}
    bad = [f"{f}:{i + 1}" for f in sorted(set(a) | set(b))
           for i in range(max(len(a.get(f, [])), len(b.get(f, []))))
           if a.get(f, [])[i:i + 1] != b.get(f, [])[i:i + 1]]
    return dict(zl_lines=sum(map(len, a.values())), map_lines=sum(map(len, b.values())),
                differing=bad)


def main():
    below_normal()
    ivtff, out = Path(sys.argv[1]), Path(sys.argv[2])
    res = {name: run({**BASE, **change}, ivtff) for name, change in VARIANTS.items()}
    res["rebuild"] = rebuild_check(ivtff)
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
    print("rebuild", res["rebuild"]["zl_lines"], res["rebuild"]["map_lines"],
          len(res["rebuild"]["differing"]), res["rebuild"]["differing"][:10])


if __name__ == "__main__":
    main()
