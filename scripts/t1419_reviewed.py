"""T1419 after the blind pass: T066's conventions, the effect of each step, and the checks.

Usage: t1419_reviewed.py OUTDIR
"""
import re
import sys
from collections import Counter
from pathlib import Path

import importlib.util

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("t1419_recount", HERE / "t1419_recount.py")
blind = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind)

TIMM = Path.home() / "Source/voynich-research/voynich_phase6/data/timm_generated_text.txt"
TOK = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LETTER = re.compile(r"[a-z]")

BLIND = dict(loci="all", tilde="split", words="?*", bad="break", ties="average", cells="all",
             braces="keep", unit="glyph", pages="every")
REVIEWED = dict(loci="paragraph", tilde="remove", words="a-z", bad="bridge", ties="ordinal",
                cells="observed", braces="delete", unit="glyph", pages="numbered")


def voynich(o):
    lang, out = None, {"A": [], "B": []}
    for raw in blind.DATA.read_text(encoding="latin-1").splitlines():
        if raw.startswith("#"):
            continue
        if re.match(r"<f\w+>\s", raw):
            found = re.search(r"\$L=(\w)", raw)
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f\w+\.\d+,.(\w)\w?>\s+(.*)", raw)
        if o["pages"] == "numbered" and not re.match(r"<f\d+[rv]\d?\.", raw):
            continue
        if not locus or lang not in out or (o["loci"] == "paragraph" and locus[1] != "P"):
            continue
        text = locus[2].replace("<->", ".")
        if o["tilde"] == "split":
            text = text.replace("<~>", ".")
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if o["braces"] == "delete":
            text = re.sub(r"<[^>]*>|\{[^}]*\}", "", text)
        else:
            text = re.sub(r"<[^>]*>|[{}]", "", text)
        if o["words"] == "?*":
            text = text.replace("'", "")
        words = []
        for w in re.split(r"[.,\s]+", text):
            if not w:
                continue
            good = re.fullmatch(r"[a-z]+", w) if o["words"] == "a-z" else "?" not in w and "*" not in w
            if good:
                words.append(w)
            elif o["bad"] == "break":
                words.append(None)
        out[lang].append(words)
    return out


def measure(lines, o):
    if o["unit"] == "glyph":
        unit = TOK if o["words"] == "a-z" else blind.GLYPH
    else:
        unit = LETTER if o["words"] == "a-z" else blind.EVA
    across, within = Counter(), Counter()
    for line in lines:
        words = [unit.findall(w) if w else None for w in line]
        for a, b in zip(words, words[1:]):
            if a and b:
                across[a[-1], b[0]] += 1
        for w in words:
            if w:
                within.update(zip(w, w[1:]))
    al, af, wl, wf = Counter(), Counter(), Counter(), Counter()
    for table, first, second in ((across, al, af), (within, wl, wf)):
        for (x, y), n in table.items():
            first[x] += n
            second[y] += n
    an, wn = sum(across.values()), sum(within.values())
    pairs = list(across) if o["cells"] == "observed" else [(x, y) for x in al for y in af]
    xs, ys = [], []
    for x, y in pairs:
        expected = al[x] * af[y] / an
        if expected < 20 or not wl[x] or not wf[y]:
            continue
        xs.append(across[x, y] / expected)
        ys.append(within[x, y] / (wl[x] * wf[y] / wn))
    if o["ties"] == "average":
        ra, rb = blind.ranks(xs), blind.ranks(ys)
    else:
        ra, rb = ordinal(xs), ordinal(ys)
    zeros = sum(v == 0 for v in ys)
    return len(xs), blind.pearson(ra, rb), zeros


def ordinal(values):
    result = [0] * len(values)
    for k, i in enumerate(sorted(range(len(values)), key=values.__getitem__)):
        result[i] = k
    return result


def timm(o):
    words = ["".join(TOK.findall(w)) for line in TIMM.read_text(encoding="utf-8").splitlines()
             if not line.startswith("#") for w in line.split()]
    words = [w for w in words if w]
    return [words[i:i + 8] for i in range(0, len(words), 8)]


def run(**change):
    o = {**REVIEWED, **change}
    lines = voynich(o)
    return {lang: measure(lines[lang], o) for lang in "AB"}


def table(path, header, rows):
    path.write_text("\n".join([header] + [",".join(map(str, r)) for r in rows]) + "\n")


def main(out):
    out = Path(out)
    logged = run()
    committed = run(braces="keep")
    other_unit = run(unit="eva")
    other_unit_committed = run(unit="eva", braces="keep")
    timm_cells, timm_rho, _ = measure(timm(REVIEWED), REVIEWED)

    variants = [("reviewed_logged_loader", logged), ("reviewed_committed_loader", committed),
                ("reviewed_eva_units_logged_loader", other_unit),
                ("reviewed_eva_units_committed_loader", other_unit_committed)]
    for key, value in BLIND.items():
        if value != REVIEWED[key] and key != "unit":
            variants.append((f"reviewed_but_{key}={value}", run(**{key: value})))
    variants.append(("blind_first_pass", run(**BLIND)))
    for key, value in REVIEWED.items():
        if value != BLIND[key]:
            variants.append((f"blind_but_{key}={value}", run(**{**BLIND, key: value})))
    table(out / "variants.csv", "variant,A_cells,A_rho,A_zero_within,B_cells,B_rho,B_zero_within",
          [(name, r["A"][0], f"{r['A'][1]:+.4f}", r["A"][2], r["B"][0], f"{r['B'][1]:+.4f}",
            r["B"][2]) for name, r in variants])

    checks = []

    def check(name, target, value, committed_value, tolerance, deciding):
        checks.append((name, target, value, committed_value, tolerance, deciding,
                       "pass" if str(target) == str(value) else "fail"))

    for lang, cells, rho in (("A", 73, "+0.46"), ("B", 72, "+0.62")):
        lc, lr, _ = logged[lang]
        cc, cr, _ = committed[lang]
        check(f"{lang} cells (t066.md)", cells, lc, cc, "exact", "yes")
        check(f"{lang} rho (t066.md table and F062)", rho, f"{lr:+.2f}", f"{cr:+.2f}", "2 decimals",
              "yes")
        check(f"{lang} rho (t066.md summary line)", rho, f"{lr:+.2f}", f"{cr:+.2f}", "2 decimals",
              "yes")
        check(f"{lang} exceeds every language by 0.2", True, lr >= 0.09 + 0.2, cr >= 0.09 + 0.2,
              "exact", "yes")
    check("Timm cells (t066.md)", 65, timm_cells, timm_cells, "exact", "no")
    check("Timm rho (t066.md and F062)", "+0.12", f"{timm_rho:+.2f}", f"{timm_rho:+.2f}",
          "2 decimals", "no")
    table(out / "checks.csv", "name,T066,recount,committed_loader,tolerance,deciding,pass", checks)


if __name__ == "__main__":
    main(sys.argv[1])
