"""T1532 second pass: recount T152 under the reviewed code's conventions and compare.
Usage: t1532_reviewed.py REPO DL OUTDIR"""

import csv
import html
import importlib.util
import math
import random
import re
import sys
import unicodedata
from pathlib import Path

spec = importlib.util.spec_from_file_location("first", Path(__file__).with_name("t1532_recount.py"))
first = importlib.util.module_from_spec(spec)
spec.loader.exec_module(first)

SHIFTS = first.SHIFTS
OWN_DRAWS = 100
CODE_DRAWS = 5
TEXTS = ("Latin", "Latin+1", "Italian-1", "Voynich A", "Voynich B")
ROW_NAMES = {"Latin, true spaces": "Latin", "Latin, spaces moved +1": "Latin+1",
             "Italian, spaces moved -1": "Italian-1", "Voynich A": "Voynich A", "Voynich B": "Voynich B"}
EXPECTED = {"Latin": 0, "Latin+1": -1, "Italian-1": 1}
LOGGED = {"braces": "delete", "tokens": "alpha", "tilde": "join", "loci": "code",
          "unit": "page", "control": "code", "bible": "code"}


def voynich(path, opts):
    lines = {"A": [], "B": []}
    language, last = {}, {"A": None, "B": None}
    header = r"<(f\d+[rv]\d?)>\s.*\$L=([AB])" if opts["loci"] == "code" else r"<(f[0-9A-Za-z]+)>\s.*\$L=([AB])"
    locus = (r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)" if opts["loci"] == "code"
             else r"<(f[0-9A-Za-z]+)\.[^,>]+,.P[^>]*>\s*(.*)")
    for raw in open(path, encoding="utf-8"):
        found = re.match(header, raw)
        if found:
            language[found[1]] = found[2]
            continue
        found = re.match(locus, raw)
        if not found or found[1] not in language:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", found[2]).replace("<->", ".")
        if opts["tilde"] == "split":
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if opts["braces"] == "keep" else "", text).replace(",", ".")
        if opts["tokens"] == "alpha":
            words = [w for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
        else:
            text = re.sub(r"@(\d+);", lambda m: chr(0xE000 + int(m[1])), text)
            words = [w for w in re.split(r"[.\s]+", text) if w]
        if not words:
            continue
        code = language[found[1]]
        if last[code] != found[1]:
            lines[code].append([])
            last[code] = found[1]
        lines[code][-1].append([first.to_glyphs(w) for w in words])
    return lines


def bible(path, opts):
    if opts["control"] != "code":
        size, width, per_page = first.CONTROL_WORDS, first.CONTROL_WIDTH, None
    else:
        size, width, per_page = 40000, 8, 30
    words = []
    for segment in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", path.read_text(encoding="utf-8"), flags=re.S):
        text = html.unescape(segment).lower()
        if opts["bible"] == "code":
            text = unicodedata.normalize("NFC", text)
            words += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text).split()
        else:
            words += re.findall(r"[^\W\d_]+", text)
        if len(words) >= size:
            break
    words = words[:size]
    return [words[i:i + width] for i in range(0, len(words), width)], per_page


def paged(lines, per_page):
    step = per_page or 30
    return [lines[i:i + step] for i in range(0, len(lines), step)]


def shift_pages(pages, s):
    return [[first.shift_line(line, s) for line in page] for page in pages]


def corpora(repo, dl, opts):
    currier = voynich(dl / "ivtff" / "ZL3b-n.txt", opts)
    out = {}
    for name, language, move in (("Latin", "Latin", 0), ("Latin+1", "Latin", 1), ("Italian-1", "Italian", -1)):
        lines, per_page = bible(dl / "bible" / f"{language}.xml", opts)
        if move:
            lines = [first.shift_line(line, move) for line in lines]
        out[name] = paged(lines, per_page)
    out["Voynich A"], out["Voynich B"] = currier["A"], currier["B"]
    return out


def draw_mi(units, seeds):
    draws = []
    for seed in seeds:
        rng = random.Random(seed)
        draws.append(first.mutual_information(first.edge_pairs([rng.sample(u, len(u)) for u in units])))
    return draws


def score(pages, name, s, opts, own=True):
    moved = shift_pages(pages, s)
    if opts["unit"] == "page":
        units = [[w for line in page for w in line] for page in moved]
    else:
        units = [line for page in moved for line in page]
    tokens = [w for u in units for w in u]
    within = first.mutual_information([(w[i], w[i + 1]) for w in tokens for i in range(len(w) - 1)])
    edge = first.mutual_information(first.edge_pairs(units))
    code = draw_mi(units, range(CODE_DRAWS))
    result = {"tokens": len(tokens), "types": len(set(tokens[:first.TYPE_WINDOW])), "within": within,
              "R5": (edge - sum(code) / CODE_DRAWS) / within}
    if own:
        draws = draw_mi(units, [f"{name}|{s}|{k}" for k in range(OWN_DRAWS)])
        mean = sum(draws) / OWN_DRAWS
        result["sd"] = math.sqrt(sum((d - mean) ** 2 for d in draws) / (OWN_DRAWS - 1))
        result["R"] = (edge - mean) / within
    return result


def run(repo, dl, opts, own=True):
    texts = corpora(repo, dl, opts)
    return {(n, s): score(texts[n], n, s, opts, own) for n in TEXTS for s in SHIFTS}


def best(res, name, key):
    return min(SHIFTS, key=lambda s: res[name, s][key])


def call(res, key):
    recovered = all(best(res, n, k) == want for n, want in EXPECTED.items() for k in ("types", key))
    if not recovered:
        return "abstain"
    off = any(res[v, s]["types"] < res[v, 0]["types"] and res[v, s][key] < res[v, 0][key]
              for v in ("Voynich A", "Voynich B") for s in (-1, 1))
    return "off by one" if off else "refuted"


def targets(repo):
    cells = {}
    for number, line in enumerate((repo / "results" / "t152.md").read_text(encoding="utf-8").splitlines(), 1):
        parts = [p.strip() for p in line.strip("|").split("|")]
        if parts[0] in ROW_NAMES:
            cells[ROW_NAMES[parts[0]]] = (number, parts[1:])
    for number, line in enumerate((repo / "findings.csv").read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith("F147,"):
            return cells, number, line
    raise SystemExit("F147 not found")


def checks(repo, res):
    cells, fline, finding = targets(repo)
    rows = []

    def add(name, target, value, tolerance, ok, deciding, where):
        rows.append([name, target, value, tolerance, "yes" if ok else "no", "yes" if deciding else "no", where])

    def exact(name, target, value, deciding, where):
        add(name, target, value, "exact", target == value, deciding, where)

    def drawn(name, target, key, deciding, where):
        r = res[key]
        tol = 4 * math.sqrt(r["sd"] ** 2 / CODE_DRAWS + r["sd"] ** 2 / OWN_DRAWS) / r["within"] + 0.005
        add(name, f"{target:.2f}", f"{r['R']:.4f}", f"{tol:.4f}", abs(target - r["R"]) <= tol, deciding, where)

    where = f"findings.csv:{fline}"
    types = re.search(r"types at -1/0/\+1: A ([\d,]+)/([\d,]+)/([\d,]+), B ([\d,]+)/([\d,]+)/([\d,]+);", finding)
    ratios = re.search(r"R: A ([\d.]+)/([\d.]+)/([\d.]+), B ([\d.]+)/([\d.]+)/([\d.]+);", finding)
    offsets = re.search(r"controls recovered ([+-]?\d), ([+-]?\d), ([+-]?\d) \(Latin R ([\d.]+) at", finding)
    keys = [(v, s) for v in ("Voynich A", "Voynich B") for s in (-1, 0, 1)]
    for i, (v, s) in enumerate(keys):
        exact(f"F147 types {v} {s:+d}", int(types[i + 1].replace(",", "")), res[v, s]["types"], True, where)
    for i, (v, s) in enumerate(keys):
        drawn(f"F147 R {v} {s:+d}", float(ratios[i + 1]), (v, s), True, where)
    for i, name in enumerate(EXPECTED):
        for key in ("types", "R"):
            exact(f"F147 offset recovered by {name} on {key}", int(offsets[i + 1]), best(res, name, key), True, where)
    drawn("F147 Latin R at the true offset", float(offsets[4]), ("Latin", 0), True, where)
    exact("call", "refuted", call(res, "R"), True, where)
    low = min(res[v, s]["types"] / res[v, 0]["types"] for v in ("Voynich A", "Voynich B") for s in (-1, 1))
    add("F147 40% more distinct words (smallest of A, B at -1, +1)", "1.40", f"{low:.4f}", "at least", low >= 1.40,
        True, where)
    clean = max(res[v, 0]["R"] for v in ("Voynich A", "Voynich B"))
    joined = min(res[v, s]["R"] for v in ("Voynich A", "Voynich B") for s in (-1, 1))
    add("F147 clean breaks (largest R at 0)", "0.2", f"{clean:.4f}", "below", clean < 0.2, True, where)
    add("F147 within-word joins (smallest R at -1, +1)", "0.8", f"{joined:.4f}", "above", joined > 0.8, True, where)

    for name in TEXTS:
        number, parts = cells[name]
        where = f"results/t152.md:{number}"
        for i, s in enumerate(SHIFTS):
            exact(f"report types {name} {s:+d}", int(parts[i].replace(",", "")), res[name, s]["types"], False, where)
        for i, s in enumerate(SHIFTS):
            drawn(f"report R {name} {s:+d}", float(parts[5 + i]), (name, s), False, where)
        for i, key in enumerate(("types", "R")):
            exact(f"report best by {key} {name}", int(parts[10 + i]), best(res, name, key), False, where)
        if name in EXPECTED:
            exact(f"report expected {name}", int(parts[12]), EXPECTED[name], False, where)
    return rows


UNSTATED = (
    ("braces", "keep", "letters inside {...} are deleted (vx.lines as logged; changed by T155)",
     "scripts/vx.py:37 before T155", "letters kept"),
    ("tokens", "all", "a word with any character outside a-z is dropped (? @nnn; apostrophe)",
     "scripts/vx.py:38", "every word kept"),
    ("tilde", "split", "<~> is removed and joins the words on both sides", "scripts/vx.py:37", "<~> is a space"),
    ("loci", "first", "pages named f<number><r|v> only (no fRos); locus position @+*=~& only",
     "scripts/vx.py:30,33", "every page with $L and every P locus"),
    ("unit", "line", "edge pairs and shuffle run over a page, across line breaks", "scripts/mx.py:204-205",
     "pairs and shuffle within a line"),
    ("control", "first", "first 40000 Bible words, lines of 8 words, pages of 30 lines",
     "scripts/t152_shift.py:24-28", "35000 words and lines of 9"),
    ("bible", "first", "words are runs of Unicode letters and marks after NFC", "scripts/slot_types.py:34-42",
     "runs of letters"),
)


def summary(res, key):
    parts = []
    for v in ("Voynich A", "Voynich B"):
        parts.append(f"{v[-1]} types " + "/".join(str(res[v, s]["types"]) for s in (-1, 0, 1))
                     + " R " + "/".join(f"{res[v, s][key]:.2f}" for s in (-1, 0, 1)))
    for name in EXPECTED:
        parts.append(f"{name} types " + "/".join(str(res[name, s]["types"]) for s in (-1, 0, 1)))
    return "; ".join(parts) + f"; call {call(res, key)}"


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main(repo, dl, out):
    logged = run(repo, dl, LOGGED)
    kept = run(repo, dl, {**LOGGED, "braces": "keep"})
    rows = []
    for loader, res in (("braces deleted (logged)", logged), ("braces kept (committed)", kept)):
        for (name, s), r in res.items():
            rows.append([loader, name, s, r["tokens"], r["types"], f"{r['within']:.6f}", f"{r['R5']:.6f}",
                         f"{r['R']:.6f}", f"{r['sd']:.6f}"])
    write(out / "reviewed.csv",
          ["loader", "text", "s", "tokens", "types", "within_mi", "R_seeds_0_to_4", "R_100_own_draws", "draw_sd"], rows)
    write(out / "checks.csv", ["name", "T152", "recount", "tolerance", "pass", "deciding", "where"],
          checks(repo, logged))
    write(out / "checks_committed_loader.csv",
          ["name", "T152", "recount", "tolerance", "pass", "deciding", "where"], checks(repo, kept))
    base = summary(logged, "R5")
    steps = [["reviewed convention", "", "", "", "", base]]
    moved = [k for k, r in logged.items() if f"{r['R']:.2f}" != f"{r['R5']:.2f}"]
    steps.append(["shuffle draws", "5 draws, seeds 0 to 4", "scripts/mx.py:202-206", "100 draws",
                  f"R (2 decimals) differs in {len(moved)} of {len(logged)} cells; call {call(logged, 'R')}",
                  summary(logged, "R")])
    steps.append(["transcription file", "voynich_20261028/data/ZL3b-n.txt (not in this checkout)", "scripts/vx.py:29",
                  "dl/ivtff/ZL3b-n.txt", "used dl/ivtff/ZL3b-n.txt in both passes; every Voynich type count matches",
                  ""])
    for option, other, convention, where, mine in UNSTATED:
        res = run(repo, dl, {**LOGGED, option: other}, own=False)
        changed = [f"{n} {s:+d}" for (n, s), r in res.items() if r["types"] != logged[n, s]["types"]]
        moved = [k for k, r in res.items() if f"{r['R5']:.2f}" != f"{logged[k]['R5']:.2f}"]
        effect = (f"types change in {len(changed)} of {len(res)} cells and R (2 decimals) in {len(moved)};"
                  f" call {call(res, 'R5')}")
        steps.append([option, convention, where, mine, effect, summary(res, "R5")])
    write(out / "unstated.csv",
          ["step", "T152 convention", "where", "first-pass choice", "effect of the first-pass choice",
           "values with that one step swapped (-1/0/+1, five-seed R)"], steps)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
