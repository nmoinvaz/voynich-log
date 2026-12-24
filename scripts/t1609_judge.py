"""T1609: judge T1454 under the reviewed code's conventions, in my own code.

usage: t1609_judge.py ZL3B LATIN_DIR REPO OUT_DIR
"""
import csv
import hashlib
import json
import math
import pathlib
import random
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1609_counts as own

TEXTS = ("voynich", "macer", "gazetteer")
ADOPTED = {"dash": "break", "tilde": "join", "braces": "delete", "comma": "break",
           "unreadable": "drop", "pages": "rv", "loci": "P"}
LOCUS_RE = re.compile(r"^<([^.>]+)\.[^,>]+,.(.)[^>]*>\s*(.*)$")
ROMAN = ((100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "u"),
         (4, "iu"), (1, "i"))
SEEDS = 200


def voynich(path, **change):
    opt = {**ADOPTED, **change}
    pages = {}
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = LOCUS_RE.match(raw)
        if not m:
            continue
        page, kind, text = m.groups()
        if opt["loci"] == "P" and kind != "P":
            continue
        if opt["pages"] == "rv" and not own.FOLIO_RE.match(page):
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        if opt["dash"] == "break":
            text = text.replace("<->", ".")
        if opt["tilde"] == "break":
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = (re.sub(r"\{[^}]*\}", "", text) if opt["braces"] == "delete"
                else text.replace("{", "").replace("}", ""))
        text = text.replace(",", "." if opt["comma"] == "break" else "")
        words = [w for w in re.split(r"[.\s]+", text) if w]
        if opt["unreadable"] == "drop":
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        if words:
            pages.setdefault(page, []).append(words)
    return list(pages.values())


def macer_tsv(latin, fold=True):
    """Lines are verses of the edited text, pages are notices."""
    pages = {}
    with (latin / "vers.tsv").open(encoding="utf-8") as f:
        next(f)
        for raw in f:
            fields = raw.rstrip("\n").split("\t")
            text = fields[-1].lower()
            if fold:
                text = text.replace("v", "u").replace("j", "i")
            words = re.sub(r"[^a-z ]", " ", text).split()
            if words:
                pages.setdefault(fields[0], []).append(words)
    return list(pages.values())


def roman(n):
    out = ""
    for value, sign in ROMAN:
        while n >= value:
            out += sign
            n -= value
    return out or "nulla"


def gazetteer(latin_pages, seed=3):
    rng = random.Random(seed)
    names = sorted({w for page in latin_pages for line in page for w in line if len(w) >= 5})
    lat, lon, tokens = 40.0, 20.0, []
    for _ in range(3000):
        lat = min(65, max(10, lat + rng.gauss(0, 1.5)))
        lon = min(180, max(0, lon + rng.gauss(0, 2.0)))
        tokens.append(rng.choice(names))
        for value in (lat, lon):
            degrees, twelfths = divmod(round(value * 12), 12)
            tokens.append(roman(degrees))
            if twelfths:
                tokens.append(f"f{twelfths}")
    lines = [tokens[i:i + 9] for i in range(0, len(tokens), 9)]
    return [lines[i:i + 12] for i in range(0, len(lines), 12)]


def cut_ratios(streams, **how):
    return own.measure(streams, **how)["cut"]


def fmt(value, digits):
    return f"{value:.{digits}f}"


class Checks:
    def __init__(self, repo):
        self.repo, self.rows = repo, []

    def where(self, path, needle):
        for number, raw in enumerate((self.repo / path).read_text(encoding="utf-8").splitlines(), 1):
            if needle in raw:
                return f"{path}:{number}"
        raise LookupError(f"{needle!r} not in {path}")

    def add(self, name, target, got, path, needle, deciding=False, tolerance="exact as printed"):
        self.rows.append([name, target, got, tolerance, "pass" if target == got else "fail",
                          "yes" if deciding else "no", self.where(path, needle)])


def build_checks(repo, result, variants, readers):
    c = Checks(repo)
    readme, ledger = "results/t1454/README.md", "findings.csv"
    lengths, cut, full = result["lengths"], result["cut"], result["full"]
    c.add("N", "12000", str(result["n"]), readme, "N = 12,000", True)
    for t, target in zip(TEXTS, ("34820", "13967", "14409")):
        c.add(f"stream length {t}", target, str(lengths[t]), readme, "stream lengths", True)
    for t, a, b, row in zip(TEXTS, ("1.4218", "1.1756", "1.5721"), ("1.2232", "1.1842", "1.5708"),
                            ("| Voynich |", "| Macer |", "| Gazetteer |")):
        c.add(f"ratio first 12000 {t}", a, fmt(cut[t]["ratio"], 4), readme, row, True)
        c.add(f"ratio full stream {t}", b, fmt(full[t]["ratio"], 4), readme, row)
    c.add("call on the cut", "fails", result["call_cut"], ledger, "F1534,", True, "exact")
    holds = result["window_shares"]["holds"]
    c.add("windows holding, of 20", "19", str(holds), ledger, "F1534,", True, "exact")
    later = result["window_calls"][1:]
    c.add("F1534: 19 of 20 LATER windows hold", "19 of 20", f"{later.count('holds')} of {len(later)}",
          ledger, "F1534,", True, "exact (row added after the plan)")
    c.add("F1534: cut disagrees with 19 of 20 OTHER windows", "19 of 20",
          f"{sum(x != result['call_cut'] for x in later)} of {len(later)}", ledger, "F1534,",
          False, "exact")
    for name, key in (("Macer", "macer"), ("the gazetteer", "gazetteer")):
        a, b = {"macer": ("0.2462", "0.0390"), "gazetteer": ("0.1503", "0.3475")}[key]
        row = f"| to {name} |"
        c.add(f"distance first 12000 to {key}", a, fmt(result["distance_cut"][key], 4), readme, row)
        c.add(f"distance full stream to {key}", b, fmt(result["distance_full"][key], 4), readme, row)
    gap = result["distance_cut"]["macer"] - result["distance_cut"]["gazetteer"]
    c.add("distance difference", "0.096", fmt(gap, 3), readme, "The difference, .096")
    change = max(abs(full[t]["ratio"] - cut[t]["ratio"]) for t in TEXTS[1:])
    c.add("controls change by at most", "0.009", fmt(change, 3), readme, "two controls change")
    n_windows = len(result["window_calls"])
    for key, target, row in (("holds", "95", "| holds (nearer Macer)"),
                             ("fails", "5", "| fails (nearer the gazetteer)"),
                             ("undecided", "0", "| undecided |")):
        c.add(f"share of windows {key}, %", target,
              fmt(100 * result["window_shares"][key] / n_windows, 0), readme, row)
        c.add(f"share of 8000 combinations {key}, %", target,
              fmt(100 * result["combo_shares"][key] / n_windows ** 3, 0), readme, row)
    for t, low, high, row in zip(TEXTS, ("1.139", "1.136", "1.558"), ("1.422", "1.207", "1.588"),
                                 ("| Voynich | 1.139", "| Macer | 1.136", "| Gazetteer | 1.558")):
        c.add(f"lowest window ratio {t}", low, fmt(min(result["window_ratios"][t]), 3), readme, row)
        c.add(f"highest window ratio {t}", high, fmt(max(result["window_ratios"][t]), 3), readme, row)
    failing = [i for i, x in enumerate(result["window_calls"]) if x != "holds"]
    c.add("only failing window", "[0]", str(failing), readme, "The one failing window", tolerance="exact")
    ratios = result["window_ratios"]["voynich"]
    c.add("window with highest Voynich ratio", "0", str(ratios.index(max(ratios))), readme,
          "The one failing window", tolerance="exact")
    c.add("window 1 Voynich start", "1201", str(result["starts"]["voynich"][1]), readme,
          "Window 1 starts")
    c.add("window 1 Voynich ratio", "1.216", fmt(ratios[1], 3), readme, "Window 1 starts")
    targets = {
        "line left out": ("| That line left out", ("1.4218", "1.1758", "1.5724"), "fails"),
        "line kept whole": ("| That line kept whole", ("1.4218", "1.1756", "1.5725"), "fails"),
        "whole pages only": ("| Whole pages only", ("1.4280", "1.1752", "1.5724"), "fails"),
        "rounded to 2 decimals": ("| Ratios rounded", ("1.42", "1.18", "1.57"), "fails"),
        "absolute log ratio": ("| Distance as absolute", ("1.4218", "1.1756", "1.5721"), "fails"),
    }
    for name, (row, values, call) in targets.items():
        got = variants[name]
        for t, target in zip(TEXTS, values):
            digits = len(target.split(".")[1])
            c.add(f"variant {name}: {t}", target, fmt(got["ratios"][t], digits), readme, row)
        c.add(f"variant {name}: call", call, got["call"], readme, row, tolerance="exact")
    for name, row, target, call in (
            ("braces kept", "letters kept", "1.4131", "fails"),
            ("tilde breaks", "breaks words", "1.4199", "fails"),
            ("unreadable kept", "| Unreadable words kept", "1.4203", "fails"),
            ("all pages", "| All pages", "1.4218", "fails"),
            ("all loci", "| All loci", "1.6889", "fails"),
            ("comma joins", "joins words | 1.2744", "1.2744", "holds")):
        got = readers[name]
        c.add(f"reader {name}: Voynich", target, fmt(got["ratios"]["voynich"], 4), readme, row)
        c.add(f"reader {name}: call", call, got["call"], readme, row, tolerance="exact")
    c.add("F1534: only the Latin file's hash differs by line ends", "0726ba29",
          result["vers_sha256_crlf"][:8], ledger, "F1534,", tolerance="exact")
    return c.rows


def judged(ratios, rounding=False, log=False):
    v, m, g = (round(ratios[t], 2) if rounding else ratios[t] for t in TEXTS)
    if log:
        v, m, g = 0.0, abs(math.log(m / v)), abs(math.log(g / v))
    return {"ratios": ratios, "call": own.call(v, m, g)}


def main(zl, latin, repo, out):
    zl, latin, repo, out = map(pathlib.Path, (zl, latin, repo, out))
    macer = macer_tsv(latin)
    streams = {"voynich": voynich(zl), "macer": macer, "gazetteer": gazetteer(macer)}
    result = own.measure(streams)
    result["inputs"] = {p.name: own.sha256(p)
                        for p in (zl, latin / "corpus.json", latin / "vers.tsv")}
    result["vers_sha256_crlf"] = hashlib.sha256(
        (latin / "vers.tsv").read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")).hexdigest()

    ratios = {t: result["cut"][t]["ratio"] for t in TEXTS}
    at_cut = lambda **how: {t: r["ratio"] for t, r in cut_ratios(streams, **how).items()}
    whole_pages = {}
    for t, pages in streams.items():
        kept, used = [], 0
        for page in pages:
            used += sum(map(len, page))
            if used > result["n"]:
                break
            kept.append(page)
        whole_pages[t] = own.overlap(kept)["ratio"]
    variants = {
        "line left out": judged(at_cut(partial="drop")),
        "line kept whole": judged(at_cut(partial="keep")),
        "whole pages only": judged(whole_pages),
        "rounded to 2 decimals": judged(ratios, rounding=True),
        "absolute log ratio": judged(ratios, log=True),
    }
    changes = {"braces kept": {"braces": "keep"}, "tilde breaks": {"tilde": "break"},
               "unreadable kept": {"unreadable": "keep"}, "all pages": {"pages": "all"},
               "all loci": {"loci": "all"}, "comma joins": {"comma": "join"}}
    readers = {}
    for name, change in changes.items():
        other = {**streams, "voynich": voynich(zl, **change)}
        readers[name] = judged({t: r["ratio"] for t, r in cut_ratios(other).items()})

    reverted = {
        "<-> breaks words": ("<-> deleted, words join", {**streams, "voynich": voynich(zl, dash="join")}),
        "Macer u/v and i/j folded": ("letters as in the source",
                                     {**streams, "macer": macer_tsv(latin, fold=False)}),
        "Macer from the vers.tsv text column": ("corpus.json word slices, unfolded",
                                                {**streams, "macer": own.macer(latin)}),
        "gazetteer generator of coords.py (seed 3)": (
            "stand-in generator", {**streams, "gazetteer": own.stand_in_gazetteer()}),
    }
    unstated = []
    for step, (before, other) in reverted.items():
        r = own.measure(other)
        unstated.append([step, before,
                         *(f"{r['lengths'][t]}" for t in TEXTS),
                         *(fmt(r["cut"][t]["ratio"], 4) for t in TEXTS), r["call_cut"],
                         r["window_shares"]["holds"]])
    calls = []
    for i in range(own.WINDOWS):
        start = {t: round(i * (result["lengths"][t] - result["n"]) / (own.WINDOWS - 1))
                 for t in TEXTS}
        calls.append(judged({t: own.overlap(own.window(p, start[t], result["n"]))["ratio"]
                             for t, p in streams.items()})["call"])
    unstated.append(["window starts floored", "floored as well; this row rounds them instead",
                     *(result["lengths"][t] for t in TEXTS), *(fmt(ratios[t], 4) for t in TEXTS),
                     result["call_cut"], calls.count("holds")])

    seeds = []
    for seed in range(SEEDS):
        r = own.overlap(own.window(gazetteer(macer, seed), 0, result["n"]))["ratio"]
        seeds.append({"seed": seed, "ratio": r,
                      "call": own.call(ratios["voynich"], ratios["macer"], r)})
    values = [s["ratio"] for s in seeds]
    result["gazetteer_seeds"] = {
        "count": SEEDS, "min": min(values), "max": max(values), "mean": sum(values) / SEEDS,
        "calls": {k: sum(s["call"] == k for s in seeds) for k in ("holds", "fails", "undecided")}}
    result["variants"], result["readers"] = variants, readers

    rows = build_checks(repo, result, variants, readers)
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    with (out / "checks.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T1454", "recount", "tolerance", "pass", "deciding", "where"])
        w.writerows(rows)
    with (out / "unstated.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["adopted_from_code", "before_reading_it", "len_voynich", "len_macer",
                    "len_gazetteer", "cut_voynich", "cut_macer", "cut_gazetteer", "call",
                    "windows_holding"])
        w.writerows([["(all adopted)", "", *(result["lengths"][t] for t in TEXTS),
                      *(fmt(ratios[t], 4) for t in TEXTS), result["call_cut"],
                      result["window_shares"]["holds"]], *unstated])

    print("lengths", result["lengths"], "N", result["n"])
    print("cut", {t: round(ratios[t], 4) for t in TEXTS}, result["call_cut"])
    print("windows", result["window_shares"], "combos", result["combo_shares"])
    print("gazetteer seeds", result["gazetteer_seeds"])
    print("checks", len(rows), "failed", [r[0] for r in rows if r[4] == "fail"])


if __name__ == "__main__":
    main(*sys.argv[1:])
