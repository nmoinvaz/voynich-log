#!/usr/bin/env python3
"""T082 and T083 under the reviewed code's conventions, with checks against the reports."""
import csv
import importlib.util
import json
import math
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results" / "t1409"
spec = importlib.util.spec_from_file_location("blind", HERE / "t1409_recount.py")
blind = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind)

N = 2500


def paragraph_lines(braces="delete", paragraphs=True, only_az=True, folios=True, tilde="join"):
    """(page, language, words) per locus, as vx.lines reads it unless an option is changed."""
    lang, out = {}, []
    for line in blind.DATA.read_text(encoding="utf-8").splitlines():
        page = r"f\d+[rv]\d?" if folios else r"f\w+"
        head = re.match(rf"<({page})>\s.*\$L=([AB])", line)
        if head:
            lang[head[1]] = head[2]
            continue
        kind = r"[@+*=~&]?P\w?" if paragraphs else r"[^>]*"
        locus = re.match(rf"<({page})\.\d+,{kind}>\s*(.*)", line)
        if not locus:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[2]).replace("<->", ".")
        if tilde == "break":
            text = text.replace("<~>", ".")
        if braces == "keep":
            text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text))
        else:
            text = re.sub(r"<[^>]*>|\{[^}]*\}", "", text)
        words = text.replace(",", ".").split(".")
        if only_az:
            words = [w for w in words if re.fullmatch("[a-z]+", w)]
        else:
            words = [re.sub(r"@\d+;", "*", w) for w in words if w and "?" not in w]
        if words:
            out.append((locus[1], lang.get(locus[1]), words))
    return out


def overlap(a, b):
    ca, cb = Counter(a), Counter(b)
    return 100 * sum(min(c / len(a), cb[w] / len(b)) for w, c in ca.items())


def herbal(lines, pictures=None):
    """Herbal A and B tokens, by folio range, or by the $I=H header when pictures is given."""
    a, b = [], []
    for page, lang, words in lines:
        folio = re.match(r"f(\d+)", page)
        if pictures is not None:
            in_a = in_b = pictures.get(page) == "H"
        else:
            in_a = folio is not None and int(folio[1]) <= 25
            in_b = folio is not None and 26 <= int(folio[1]) <= 57
        if in_a and lang == "A":
            a += words
        if in_b and lang == "B":
            b += words
    return a, b


def t082(lines, pictures=None):
    a, b = herbal(lines, pictures)
    half = len(a) // 2
    return {
        "tokens_a": len(a),
        "tokens_b": len(b),
        "overlap_halves": overlap(a[:N], a[-N:]),
        "overlap_ab": overlap(a[:N], b[:N]),
        "shared_tokens_between_halves": max(0, 2 * N - len(a)),
        "disjoint_size": half,
        "disjoint_halves": overlap(a[:half], a[-half:]),
        "ab_at_disjoint_size": overlap(a[:half], b[:half]),
    }


def em(xs):
    xs = sorted(xs)
    mu = [statistics.mean(xs[: len(xs) // 2]), statistics.mean(xs[len(xs) // 2 :])]
    sd = [statistics.pstdev(xs)] * 2
    weight = 0.5
    for _ in range(500):
        first = []
        for x in xs:
            p = [math.exp(-((x - mu[k]) ** 2) / (2 * sd[k] ** 2)) / sd[k] for k in (0, 1)]
            one, two = weight * p[0], (1 - weight) * p[1]
            first.append(one / (one + two + 1e-300))
        resp = [first, [1 - r for r in first]]
        total = [sum(first), len(xs) - sum(first)]
        weight = total[0] / len(xs)
        for k in (0, 1):
            mu[k] = sum(r * x for r, x in zip(resp[k], xs)) / total[k]
            var = sum(r * (x - mu[k]) ** 2 for r, x in zip(resp[k], xs)) / total[k]
            sd[k] = max(1e-3, math.sqrt(var))
    d = math.sqrt(2) * abs(mu[0] - mu[1]) / math.hypot(*sd)
    return {"mean": mu, "sd": sd, "weight": [weight, 1 - weight], "D": d}


def float_score(words):
    n = len(words)
    dy = sum(w.endswith("dy") for w in words)
    chsh = sum(w.startswith(("ch", "sh")) and ("or" in w or "ol" in w) for w in words)
    return dy / n - chsh / n


def t083(lines):
    words, lang = {}, {}
    for page, language, ws in lines:
        words.setdefault(page, []).extend(ws)
        lang[page] = language or "U"
    scores = {p: float_score(w) for p, w in words.items() if len(w) >= 50}
    fit = em(list(scores.values()))
    hist, exact = {}, {}
    for page, v in scores.items():
        for table, i in (
            (hist, math.floor(v / 0.05)),
            (exact, math.floor(blind.bscore(words[page]) * 20)),
        ):
            table.setdefault(i, {"A": 0, "B": 0, "U": 0})[lang[page]] += 1
    return {
        "pages": len(scores),
        "fit": fit,
        "hist": {f"{i * 0.05:+.2f}": hist[i] for i in sorted(hist)},
        "pages_on_a_bin_edge": {
            p: {"score": str(blind.bscore(words[p])), "float": v, "language": lang[p]}
            for p, v in scores.items()
            if math.floor(v / 0.05) != math.floor(blind.bscore(words[p]) * 20)
        },
        "hist_moved_by_exact_binning": sum(
            abs(hist.get(i, {}).get(k, 0) - exact.get(i, {}).get(k, 0))
            for i in set(hist) | set(exact)
            for k in "ABU"
        )
        // 2,
    }


def logged_histogram():
    rows = {}
    for number, line in enumerate((HERE.parent / "results" / "t083.md").read_text().splitlines(), 1):
        row = re.match(r"\| ([-+]\d\.\d\d) to \S+ \| (\d+) \| (\d+) \| (\d+) \|", line)
        if row:
            rows[row[1]] = (number, dict(zip("ABU", map(int, row.groups()[1:]))))
    return rows


def checks(result):
    a, b = result["t082"], result["t083"]
    fit = b["fit"]
    rows = []

    def add(name, logged, value, digits, where):
        shown = f"{value:.{digits}f}"
        ok = float(shown) == float(logged)
        rule = "exact" if digits == 0 else f"same at {digits} decimals"
        rows.append([name, logged, shown, rule, "yes" if ok else "no", where])

    def call(name, logged, value, where):
        rows.append([name, logged, value, "exact", "yes" if logged == value else "no", where])

    add("herbal A tokens", "4094", a["tokens_a"], 0, "results/t082.md:1")
    add("herbal B tokens", "2808", a["tokens_b"], 0, "results/t082.md:1")
    add("A halves overlap %", "66.8", a["overlap_halves"], 1, "results/t082.md:4")
    add("A/B overlap %", "29.0", a["overlap_ab"], 1, "results/t082.md:5")
    call("A/B below smallest Latin pair 26.9", False, a["overlap_ab"] < 26.9, "results/t082.md:7")
    add("pages of 50+ words", "193", b["pages"], 0, "results/t083.md:1")
    for k, which in enumerate(("low", "high")):
        for key, logged, digits in (
            ("mean", ("-0.042", "0.199"), 3),
            ("sd", ("0.070", "0.105"), 3),
            ("weight", ("0.51", "0.49"), 2),
        ):
            add(f"{which} component {key}", logged[k], fit[key][k], digits, "results/t083.md:1")
    add("Ashman's D", "2.70", fit["D"], 2, "results/t083.md:1")
    call("D above 2", True, fit["D"] > 2, "results/t083.md:1")
    table = logged_histogram()
    for label in sorted(set(table) | set(b["hist"]), key=float):
        number, logged = table.get(label, (0, dict.fromkeys("ABU", 0)))
        mine = b["hist"].get(label, dict.fromkeys("ABU", 0))
        for k in "ABU":
            where = f"results/t083.md:{number}" if number else "results/t083.md"
            add(f"bin {label} {k} pages", str(logged[k]), mine[k], 0, where)
    add("F090 low mean", "-0.04", fit["mean"][0], 2, "findings.csv:91")
    add("F090 high mean", "0.20", fit["mean"][1], 2, "findings.csv:91")
    band = [b["hist"].get(k, {}) for k in ("+0.05", "+0.10")]
    add("F090 A pages in 0.05-0.15", "11", sum(r.get("A", 0) for r in band), 0, "findings.csv:91")
    add("F090 B pages in 0.05-0.15", "20", sum(r.get("B", 0) for r in band), 0, "findings.csv:91")
    outside = sum(bool(r["A"] and r["B"]) for k, r in b["hist"].items() if k not in ("+0.05", "+0.10"))
    add("F090 mixed bins outside the band", "0", outside, 0, "findings.csv:91")
    return rows


def summary(t82, t83):
    fit = t83["fit"]
    return {
        "tokens_a": t82["tokens_a"],
        "tokens_b": t82["tokens_b"],
        "halves": round(t82["overlap_halves"], 1),
        "ab": round(t82["overlap_ab"], 1),
        "pages": t83["pages"],
        "means": [round(v, 3) for v in fit["mean"]],
        "D": round(fit["D"], 2),
    }


def one_step_changed():
    """The logged numbers with one unstated step set as the plan or a plain reading would."""
    pictures = {folio: i for folio, i, _, _ in blind.load(**blind.PRIMARY)}
    changes = {
        "none": {},
        "brace letters kept": {"braces": "keep"},
        "all locus types": {"paragraphs": False},
        "words with @ codes kept": {"only_az": False},
        "page names beyond fNNr/v": {"folios": False},
        "<~> breaks a word": {"tilde": "break"},
    }
    out = {}
    for name, change in changes.items():
        lines = paragraph_lines(**change)
        out[name] = summary(t082(lines), t083(lines))
    lines = paragraph_lines()
    out["herbal by $I=H"] = summary(t082(lines, pictures), t083(lines))
    t83 = t083(lines)
    words = {}
    for page, _, ws in lines:
        words.setdefault(page, []).extend(ws)
    scores = [float_score(w) for w in words.values() if len(w) >= 50]
    mean, sd = statistics.mean(scores), statistics.pstdev(scores)
    xs = sorted(scores)
    starts = [(xs[0], xs[-1]), (xs[len(xs) // 4], xs[3 * len(xs) // 4]), (mean - sd, mean + sd)]
    out["plan's three EM starts, D"] = [round(blind.em(scores, s)["D"], 2) for s in starts]
    exact = {"A": 0, "B": 0, "U": 0}
    for page, lang, _ in {p: (p, l, None) for p, l, _ in lines}.values():
        if len(words[page]) >= 50 and 1 <= blind.bscore(words[page]) * 20 < 3:
            exact[lang or "U"] += 1
    out["exact bins, pages in 0.05-0.15"] = exact
    out["float bins, pages in 0.05-0.15"] = {
        k: sum(t83["hist"].get(label, {}).get(k, 0) for label in ("+0.05", "+0.10")) for k in "ABU"
    }
    a, b = herbal(lines)
    other = [w for p, l, ws in lines if pictures.get(p) != "H" and herbal([(p, l, ws)]) != ([], []) for w in ws]
    out["folio ranges"] = {
        "tokens_in_range_not_herbal": len(other),
        "herbal_a_tokens_by_header": len(herbal(lines, pictures)[0]),
        "herbal_b_tokens_by_header": len(herbal(lines, pictures)[1]),
        "herbal_a_tokens_by_range": len(a),
        "herbal_b_tokens_by_range": len(b),
    }
    return out


def main():
    results = {}
    for name, braces in (("committed_reader", "keep"), ("logged_reader", "delete")):
        lines = paragraph_lines(braces=braces)
        results[name] = {"t082": t082(lines), "t083": t083(lines)}
        rows = checks(results[name])
        path = OUT / ("checks.csv" if name == "logged_reader" else "checks_committed_reader.csv")
        with path.open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["name", "logged", "recount", "tolerance", "pass", "source"])
            w.writerows(rows)
        results[name]["failed"] = [r[:3] for r in rows if r[4] == "no"]
        results[name]["checks"] = len(rows)
    results["one_step_changed"] = one_step_changed()
    json.dump(results, sys.stdout, indent=1)
    print()


if __name__ == "__main__":
    main()
