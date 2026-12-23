"""T191 recount under the reviewed code's conventions for unstated steps, one switch per step."""
import csv
import importlib.util
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results" / "t1366"
SPEC = importlib.util.spec_from_file_location("blind", HERE / "t1366_recount.py")
blind = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(blind)

STEPS = {
    "bounds": "a paragraph starts at <%>, an @ locus or a new page and needs no <$>",
    "pages": "only page ids like f1r or f67r2 are read, so fRos is skipped",
    "letters": "words not wholly a-z (with ? @nnn; ' or capitals) are dropped before the "
               "line-first word; a line left empty is not a line",
    "tilde": "<~> does not break a word",
    "seed": "null drawn with seed 5",
}


def words(text, on):
    text = re.sub(r"<%>|<\$>", "", text).replace("<->", ".")
    if "tilde" not in on:
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = re.sub(r"[{} \t]", "", text)
    if "letters" not in on:
        text = text.replace("'", "")
    found = [w for w in re.split(r"[.,]", text) if w]
    if "letters" in on:
        found = [w for w in found if re.fullmatch(r"[a-z]+", w)]
    return found


def paragraphs(on):
    paras = {"A": [], "B": []}
    page_id = r"f\d+[rv]\d?" if "pages" in on else r"f\w+"
    lang, open_para, last_page = {}, {"A": None, "B": None}, {}
    closed = []
    with open(blind.PATH, encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.rstrip("\n")
            head = re.match(rf"<({page_id})>\s+<!(.*)>", raw)
            if head:
                found = re.search(r"\$L=([AB])", head[2])
                lang[head[1]] = found[1] if found else None
                continue
            locus = re.match(rf"<({page_id})\.\d+[^,]*,(.)P\w?[^>]*>\s*(.*)", raw)
            if not locus or lang.get(locus[1]) is None:
                continue
            page, mark, text = locus[1], locus[2], locus[3]
            language = lang[page]
            line = words(text, on)
            if "bounds" in on:
                if "letters" in on and not line:
                    continue
                if "<%>" in text or mark == "@" or last_page.get(language) != page:
                    open_para[language] = []
                    closed.append((language, open_para[language]))
                open_para[language].append(line)
                last_page[language] = page
                continue
            if "<%>" in text:
                open_para[language] = []
                last_page[language] = page
            if open_para[language] is None or last_page[language] != page:
                continue
            if line or "letters" not in on:
                open_para[language].append(line)
            if "<$>" in text:
                closed.append((language, open_para[language]))
                open_para[language] = None
    for language, para in closed:
        if len(para) >= 4:
            paras[language].append(para)
    return paras


def count(on, seed=None, draws=1000):
    paras = paragraphs(on)
    seed = seed if seed is not None else (5 if "seed" in on else 1366)
    out = {}
    for language in "AB":
        rows = [[blind.sums(line) for line in para[1:]] for para in paras[language]]
        line2, later = blind.measure(rows, [0] * len(rows))
        rng = random.Random(seed)
        hits = 0
        for _ in range(draws):
            a, b = blind.measure(rows, [rng.randrange(len(row)) for row in rows])
            hits += a - b >= line2 - later
        out[language] = {"paragraphs": len(rows), "line2": line2, "later": later,
                         "difference": line2 - later, "p": (hits + 1) / (draws + 1)}
    return out


def tolerance(target, own, decimals, draws=1000):
    half = 0.5 * 10 ** -decimals
    edge = (0, 1, 1 / (draws + 1))
    if own in edge or target in edge:
        pbar = (target * draws + own * draws + 1) / (2 * draws + 2)
        se = (pbar * (1 - pbar) / draws) ** 0.5
    else:
        se = (own * (1 - own) / draws) ** 0.5
    return 4 * (2 * se * se) ** 0.5 + half


# name, key, language, T191 text, source
TARGETS = [
    (f"{language} {name}", key, language, text, source)
    for language, line, f193_p in (("A", "results/t184_192.md:61", "0.69"),
                                   ("B", "results/t184_192.md:62", "0.77"))
    for name, key, text, source in (
        ("paragraphs", "paragraphs", "207" if language == "A" else "285", line),
        ("line 2 mean", "line2", "4.02" if language == "A" else "4.45", line),
        ("lines 3+ mean", "later", "4.02" if language == "A" else "4.46", line),
        ("difference", "difference", "-0.00" if language == "A" else "-0.01", line),
        ("p", "p", "0.689" if language == "A" else "0.772", line),
        ("F193 line 2 mean", "line2", "4.02" if language == "A" else "4.45", "findings.csv:194"),
        ("F193 lines 3+ mean", "later", "4.02" if language == "A" else "4.46", "findings.csv:194"),
        ("F193 p", "p", f193_p, "findings.csv:194"),
    )
]


def check(values, key, language, text):
    own = values[language][key]
    if key == "paragraphs":
        return str(own), "exact", own == int(text)
    decimals = len(text.split(".")[1])
    if key == "p":
        allowed = tolerance(float(text), own, decimals)
        return f"{own:.3f}", f"{allowed:.4f}", abs(own - float(text)) <= allowed
    return f"{own:.{decimals}f}", f"equal at {decimals} dp", round(own, decimals) == float(text)


def write(name, header, rows):
    with open(OUT / name, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    blind_values = count(set(), seed=1366)
    judged = count(set(STEPS))
    rows = []
    for name, key, language, text, source in TARGETS:
        own, allowed, ok = check(judged, key, language, text)
        first, _, first_ok = check(blind_values, key, language, text)
        rows.append([name, text, own, allowed, "yes" if ok else "no", first,
                     "yes" if first_ok else "no", source])
    for language in "AB":
        for label, values in (("judged", judged), ("blind", blind_values)):
            values[language]["call"] = ("gradient" if values[language]["difference"] >= 0.1
                                        and values[language]["p"] < 0.01 else "no gradient")
        rows.append([f"{language} call", "no gradient", judged[language]["call"], "same call",
                     "yes" if judged[language]["call"] == "no gradient" else "no",
                     blind_values[language]["call"],
                     "yes" if blind_values[language]["call"] == "no gradient" else "no",
                     "findings.csv:194"])
    write("checks.csv", ["name", "T191", "recount", "tolerance", "pass", "blind", "blind_pass",
                         "source"], rows)

    def brief(values):
        return "; ".join(f"{g} n {v['paragraphs']} {v['line2']:.4f}/{v['later']:.4f} "
                         f"d {v['difference']:+.4f} p {v['p']:.3f}" for g, v in values.items())

    unstated = [[step, text, brief(count({step})), brief(count(set(STEPS) - {step}))]
                for step, text in STEPS.items()]
    write("unstated.csv", ["step", "reviewed_convention", "blind_plus_this_step",
                           "judged_minus_this_step"], unstated)
    own_seed = count(set(STEPS), seed=1366)
    print("blind:", brief(blind_values))
    print("judged:", brief(judged))
    print("judged, own seed:", brief(own_seed))
    print("failing rows:", [r[0] for r in rows if r[4] == "no"])


main()
