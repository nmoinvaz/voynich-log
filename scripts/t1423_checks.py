"""T1423: T206 under the reviewed code's conventions, the value checks and the unstated steps."""
import csv
import json
import math
import random
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1423_recount as blind_pass  # noqa: E402
from t1423_recount import (DRAWS, SEED, UNIT, Words, bootstrap_se, divergence, name,  # noqa: E402
                           summary)

# True is the reviewed code's convention, False the blind first pass
REVIEWED = dict(at_starts=True, outside_tags=True, skip_wordless=True, numbered_pages=True,
                tilde_joins=True, keep_empty_first=True, null_any_line=True, upper_median=True)


def paragraphs(path, braces, c):
    lang, out, cur, page = {}, [], None, None
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        if raw.startswith("#"):
            continue
        head = re.match(r"<(f\w+)>\s.*\$L=([AB])", raw)
        if head:
            if not c["numbered_pages"] or re.fullmatch(r"f\d+[rv]\d?", head.group(1)):
                lang[head.group(1)] = head.group(2)
            continue
        m = re.match(r"<(f\w+)\.\d+,([@+*=~&])P\w?>\s*(.*)", raw)
        if not m:
            continue
        pg, mark, text = m.groups()
        if pg not in lang:
            continue
        start = "<%>" in text or (c["at_starts"] and mark == "@")
        end = "<$>" in text
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
        if not c["tilde_joins"]:
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "kept" else "", text)
        words = [tuple(UNIT.findall(w)) for w in re.split(r"[.,]", text)
                 if re.fullmatch(r"[a-z]+", w)]
        if start or pg != page:
            cur = None
        if not words and c["skip_wordless"]:
            continue
        if cur is None:
            if not (start or c["outside_tags"]):
                continue
            cur = []
            out.append((lang[pg], cur))
        cur.append(words)
        page = pg
        if end and not c["outside_tags"]:
            cur = None
    return out


def has_pf(word):
    return any("p" in g or "f" in g for g in word)


def blind_with_pf_fix(zl, braces):
    """The blind reading with cph and cfh words removed as the plan says."""
    paras = blind_pass.paragraphs(zl, braces)
    out = []
    for lang in ("A", "B"):
        first, later, n = [], [], 0
        for f, ls in blind_pass.select(paras, lang):
            f = [w for w in f if not has_pf(w)]
            ls = [x for x in ([w for w in line if not has_pf(w)] for line in ls) if x]
            if f and ls:
                n += 1
                first += f
                later += [w for line in ls for w in line]
        js, top, edge = summary(divergence(first, later, Words())[0])
        out.append(f"{lang}: {n} par, JS {js:.5f}, top5 {top:.4f}, edge {edge:.4f}")
    return " ".join(out)


def select(paras, lang, c):
    out = []
    for tag, para in paras:
        if tag != lang or len(para) < 3:
            continue
        lines = [[w for w in line if not has_pf(w)] for line in para]
        later = lines[1:] if c["null_any_line"] else [x for x in lines[1:] if x]
        if c["keep_empty_first"] or (lines[0] and any(later)):
            out.append((lines[0], later))
    return out


def analyze(paras, lang, c, draws=DRAWS):
    chosen = select(paras, lang, c)
    get = Words()
    first = [w for f, _ in chosen for w in f]
    later = [w for _, ls in chosen for line in ls for w in line]
    terms, rates = divergence(first, later, get)
    js, top, edge = summary(terms)
    ranked = sorted(terms, key=lambda g: (-terms[g], name(g)))[:10]
    res = {"paragraphs": len(chosen), "js": js, "top5": top, "edge": edge,
           "top10": [{"pair": name(g), "share": terms[g] / js, "first": rates[g][0],
                      "later": rates[g][1]} for g in ranked]}
    if not draws:
        return res
    rng = random.Random(SEED)
    tops, edges = [], []
    for _ in range(draws):
        nf, nl = [], []
        for _, ls in chosen:
            i = rng.randrange(len(ls))
            for j, line in enumerate(ls):
                (nf if i == j else nl).extend(line)
        _, t, e = summary(divergence(nf, nl, get)[0])
        tops.append(t)
        edges.append(e)

    def median(v):
        s = sorted(v)
        return s[len(s) // 2] if c["upper_median"] else (s[(len(s) - 1) // 2] + s[len(s) // 2]) / 2

    res.update(null_top5_median=median(tops), null_top5_p95=sorted(tops)[int(0.95 * draws)],
               null_edge_median=median(edges), null_top5_se=bootstrap_se(tops),
               null_edge_se=bootstrap_se(edges))
    if top >= 0.5 and top >= res["null_top5_p95"]:
        res["verdict"] = "concentrated"
    elif top <= res["null_top5_median"]:
        res["verdict"] = "spread"
    else:
        res["verdict"] = "undecided"
    return res


def targets(report):
    """Every value of the results/t206.md table and top-10 lists, as printed."""
    out = {}
    for line in report.splitlines():
        row = re.match(r"\| ([AB]) \| (.*) \|$", line)
        if row:
            lang = row.group(1)
            js, top, null, edge, null_edge, verdict = [x.strip() for x in row.group(2).split("|")]
            med, p95 = null.split(" / ")
            out.update({f"{lang} JS": js, f"{lang} top-5 share": top,
                        f"{lang} null top-5 median": med, f"{lang} null top-5 95th": p95,
                        f"{lang} edge-pair share": edge, f"{lang} null edge median": null_edge,
                        f"{lang} verdict": verdict})
        lst = re.match(r"- ([AB]) top 10 pairs", line)
        if lst:
            items = re.findall(r"`([^`]+)` (\d+%) \(([\d.]+) vs ([\d.]+)\)", line)
            for i, (pair, share, first, later) in enumerate(items, 1):
                key = f"{lst.group(1)} pair {i}"
                out.update({f"{key} name": pair, f"{key} share": share,
                            f"{key} first rate": first, f"{key} later rate": later})
    return out


def shown(res, key):
    lang, rest = key.split(" ", 1)
    r = res[lang]
    pair = re.match(r"pair (\d+) (.*)", rest)
    if pair:
        row, what = r["top10"][int(pair.group(1)) - 1], pair.group(2)
        if what == "name":
            return row["pair"], None
        if what == "share":
            return f"{row['share']:.0%}", row["share"]
        v = row[what.split()[0]]
        return f"{v:.3f}", v
    if rest == "verdict":
        return r["verdict"], None
    field = {"JS": "js", "top-5 share": "top5", "edge-pair share": "edge",
             "null top-5 median": "null_top5_median", "null top-5 95th": "null_top5_p95",
             "null edge median": "null_edge_median"}[rest]
    return f"{r[field]:.{4 if rest == 'JS' else 2}f}", r[field]


def tolerance(res, key):
    lang, rest = key.split(" ", 1)
    if not rest.startswith("null"):
        return None
    field, i = {"null top-5 median": ("null_top5_se", 0), "null top-5 95th": ("null_top5_se", 1),
                "null edge median": ("null_edge_se", 0)}[rest]
    return 4 * math.sqrt(2) * res[lang][field][i] + 0.005


def check(res, kept_res, deleted_res, target, extra):
    rows = []

    def add(key, want, got, tol, deciding, ok, other):
        rows.append([key, want, got, tol, "yes" if deciding else "no",
                     "yes" if ok else "no", other])

    for key, want in target.items():
        got, value = shown(res, key)
        tol = tolerance(res, key)
        if tol is None:
            ok, t = got == want, "exact"
        else:
            ok, t = abs(value - float(want)) <= tol, f"{tol:.4f}"
            got = f"{value:.4f}"
        add(f"T206 {key}", want, got, t, True, ok, shown(deleted_res, key)[0])
    a, d = res["A"], deleted_res["A"]
    for key, want, field in (("A ^sh first-line percent", "3.6", "first"),
                             ("A ^sh later percent", "1.5", "later")):
        got = f"{100 * a['top10'][0][field]:.1f}"
        add(f"F357 {key}", want, got, "exact", True, got == want,
            f"{100 * d['top10'][0][field]:.1f}")
    for key, want, path in extra:
        got, _ = shown(res, path)
        tol = tolerance(res, path)
        if tol is None:
            ok, t = got == want, "exact"
        else:
            value = shown(res, path)[1]
            ok, t, got = abs(value - float(want)) <= tol, f"{tol:.4f}", f"{value:.4f}"
        add(f"F357 {key}", want, got, t, True, ok, shown(deleted_res, path)[0])

    def calls(r):
        ok = next(x for x in r["A"]["top10"] if x["pair"] == "ok")
        return (
            ("lead A pair is word-initial sh", r["A"]["top10"][0]["pair"] == "^sh"),
            ("fewer ok in A first lines", ok["first"] < ok["later"]),
            ("neither top-5 share reaches .50", max(r["A"]["top5"], r["B"]["top5"]) < 0.5),
            ("verdict undecided in A and B",
             r["A"]["verdict"] == r["B"]["verdict"] == "undecided"),
        )

    for (key, ok), (_, other) in zip(calls(res), calls(deleted_res)):
        add(f"F357 {key}", "true", str(ok).lower(), "exact", True, ok, str(other).lower())
    for lang, want in (("A", 232), ("B", 417)):
        got = res[lang]["paragraphs"]
        add(f"T204 {lang} paragraphs", str(want), str(got), "exact", False, got == want,
            str(deleted_res[lang]["paragraphs"]))
    return rows


STEPS = {
    "at_starts": "every P locus marked @ also starts a paragraph, not only <%>",
    "outside_tags": "a paragraph runs to the next start or page change; <$> does not close it",
    "skip_wordless": "a line with no plain a-z word is dropped before the line count and loses its start mark",
    "numbered_pages": "only pages named f<number><r|v> are read (fRos is left out)",
    "tilde_joins": "<~> is deleted, joining the text on both sides, not a word break",
    "keep_empty_first": "a paragraph whose first line or later lines are emptied by p/f removal stays in",
    "null_any_line": "the null may draw a later line emptied by p/f removal",
    "upper_median": "the top-5 null median is the upper middle draw, sorted[500]",
}


def brief(r):
    text = " ".join(f"{lang}: {x['paragraphs']} par, JS {x['js']:.5f}, top5 {x['top5']:.4f}, "
                    f"edge {x['edge']:.4f}" for lang, x in r.items())
    if "null_top5_median" in r["A"]:
        text += "; null " + " ".join(
            f"{lang} {x['null_top5_median']:.4f}/{x['null_top5_p95']:.4f}/"
            f"{x['null_edge_median']:.4f}" for lang, x in r.items())
    return text


def main():
    zl, report, outdir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    outdir.mkdir(parents=True, exist_ok=True)

    def run(braces, c, draws=DRAWS):
        paras = paragraphs(zl, braces, c)
        return {lang: analyze(paras, lang, c, draws) for lang in ("A", "B")}

    kept, deleted = run("kept", REVIEWED), run("deleted", REVIEWED)
    for label, res in (("kept", kept), ("deleted", deleted)):
        (outdir / f"reviewed_{label}.json").write_text(json.dumps(res, indent=1) + "\n")
        print(label, brief(res))
        print(label, "blind reading, pf fixed:", blind_with_pf_fix(zl, label))
    target = targets(report.read_text(encoding="utf-8"))
    extra = [(f"{key}", want, key) for key, want in (
        ("A JS", "0.0285"), ("A top-5 share", "0.33"), ("A null top-5 median", "0.12"),
        ("A null top-5 95th", "0.16"), ("A edge-pair share", "0.25"),
        ("A null edge median", "0.14"), ("B JS", "0.0198"), ("B top-5 share", "0.19"),
        ("B null top-5 median", "0.14"), ("B null top-5 95th", "0.18"),
        ("B edge-pair share", "0.25"), ("B null edge median", "0.16"))]
    rows = check(kept, kept, deleted, target, extra)
    with open(outdir / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T206", "recount", "tolerance", "deciding", "pass",
                    "braces_deleted"])
        w.writerows(rows)
    failed = [r for r in rows if r[5] == "no"]
    print("deciding", sum(r[4] == "yes" for r in rows), "rows", len(rows), "failed", len(failed))
    for r in failed:
        print("  FAIL", r)
    with open(outdir / "unstated.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_convention", "blind_reading", "effect_if_blind_reading"])
        blind = {
            "at_starts": "paragraphs start at <%> only", "outside_tags": "<%> to <$>",
            "skip_wordless": "every locus line counts", "numbered_pages": "all pages with $L",
            "tilde_joins": "word break", "keep_empty_first": "such paragraphs left out",
            "null_any_line": "only non-empty later lines", "upper_median": "mean of the two middle draws",
        }
        nulls = ("null_any_line", "upper_median", "keep_empty_first")
        for key, text in STEPS.items():
            alt = run("kept", {**REVIEWED, key: False}, DRAWS if key in nulls else 0)
            w.writerow([key, text, blind[key], brief(alt)])
            print(key, brief(alt))
        w.writerow(["braces", "{...} letters kept (reader as committed)", "both run",
                    "deleted: " + brief(deleted)])
        w.writerow(["log_base", "divergence in bits", "same", "none"])
        w.writerow(["later_rate", "the printed later rate is the length-reweighted one", "same",
                    "none"])


if __name__ == "__main__":
    main()
