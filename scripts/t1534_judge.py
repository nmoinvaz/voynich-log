"""Judge T042's logged numbers under its own unstated conventions, rebuilt here.

Usage: t1534_judge.py DL OUT
"""
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1534_recount as blind  # noqa: E402

c8, REPO, LANGS = blind.c8, blind.REPO, blind.LANGS
VOWELS = {"Latin": "aeiouy", "Italian": "aeiouàèéìòùí", "German": "aeiouäöüy"}
ONSETS = {a + b for a in "bcdfgkpt" for b in "lr"} | set("qu ch th ph gn sc sch st sp pf tz gl".split())
WORDS = 40_000


def split(word, vowel):
    nuclei = [i for i, c in enumerate(word) if vowel(c)]
    cuts, prev = [0], None
    for i in nuclei:
        if prev is not None and i > prev + 1:
            cons = "".join(word[prev + 1:i])
            k = len(cons)
            if k > 1:
                k = 3 if len(cons) >= 3 and cons[-3:] in ONSETS else 2 if cons[-2:] in ONSETS else 1
            cuts.append(i - k)
        prev = i
    cuts.append(len(word))
    return [word[a:b] for a, b in zip(cuts, cuts[1:])]


def units(lang, vowels="reviewed", clusters="reviewed", amount="reviewed"):
    words = c8.st.bible(lang)
    if amount == "reviewed":
        words = words[:WORDS]
    vowel = VOWELS[lang].__contains__ if vowels == "reviewed" else blind.is_vowel
    if clusters == "reviewed":
        return [s for w in words for s in split(w, vowel)]
    saved, blind.is_vowel = blind.is_vowel, vowel
    try:
        return [s for w in words for s in blind.syllables(w)]
    finally:
        blind.is_vowel = saved


def cells(m, ok):
    return {k: c8.fmt(k, m[k]) + ("" if k in ok else " ✗") for k in c8.LO} | {"Agrees": f"{len(ok)}/8"}


def line_of(path, start):
    for n, line in enumerate((REPO / path).read_text().splitlines(), 1):
        if line.startswith(start):
            return f"{path}:{n}"
    raise ValueError(f"{path}: no line starts with {start!r}")


def logged_table():
    rows, head = {}, None
    for line in (REPO / "results/t042.md").read_text().splitlines():
        if not line.startswith("|") or line.startswith("|---"):
            continue
        parts = [p.strip().strip("*") for p in line.strip("|").split("|")]
        if head is None:
            head = parts[1:]
        else:
            rows[parts[0]] = dict(zip(head, parts[1:]))
    return rows


def main(dl, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    c8.setup(REPO, dl)
    res = {}
    for lang in LANGS:
        u = units(lang)
        m, ok = c8.score(u)
        res[f"{lang}, one syllable per unit"] = {"units": len(u), "measures": m, "agrees": ok}
    for name, m in [("Voynich A", c8.VOY["A"]), ("Voynich B", c8.VOY["B"]),
                    ("Vietnamese (reference)", c8.REF["Vietnamese"]),
                    ("Timm generator (control)", c8.REF["Timm generator"])]:
        res[name] = {"measures": m, "agrees": c8.agrees(m)}
    (out / "recount.json").write_text(json.dumps(res, indent=1) + "\n")

    checks = []

    def check(name, logged, got, tol, source, deciding=True):
        checks.append([name, logged, got, tol, "yes" if logged == got else "no",
                       "yes" if deciding else "no", source])

    for row, logged in logged_table().items():
        got = cells(res[row]["measures"], res[row]["agrees"])
        src = line_of("results/t042.md", f"| **{row}**" if row.startswith("Voynich") else f"| {row}")
        for k, v in logged.items():
            if row.startswith("Voynich"):
                if k == "Agrees":
                    continue
                check(f"{row} | {k}", v, c8.fmt(k, res[row]["measures"][k]), "exact printed", src)
            else:
                check(f"{row} | {k}", v, got[k], "exact printed", src)

    f042 = line_of("findings.csv", "F042,")
    text = (REPO / "findings.csv").read_text().splitlines()[int(f042.split(":")[1]) - 1]
    syl = [res[f"{lang}, one syllable per unit"] for lang in LANGS]
    voy = [res["Voynich A"], res["Voynich B"]]

    def span(rows, key, fmt):
        vals = [fmt(r["measures"][key]) for r in rows]
        return f"{min(vals, key=float)}-{max(vals, key=float)}"

    one = lambda v: f"{v:.1f}"
    two = lambda v: f"{v:.2f}"
    pct = lambda v: f"{100 * v:.0f}"
    finding = [
        ("syllable signs", "2.3-3.0", span(syl, "symbols per unit", one)),
        ("Voynich signs", "4.1-4.6", span(voy, "symbols per unit", one)),
        ("syllable two-way %", "36-51", span(syl, "two-way pairs", pct)),
        ("Voynich two-way %", "13-20", span(voy, "two-way pairs", pct)),
        ("syllable repeats", "0.15-0.26", span(syl, "next word repeats", two)),
        ("Voynich repeats", "1.25", two(voy[0]["measures"]["next word repeats"])),
    ]
    for name, logged, got in finding:
        assert logged in text, logged
        check(f"F042 {name}", logged, got, "exact printed", f042)
    for name, row in [(f"{lang}", f"{lang}, one syllable per unit") for lang in LANGS] + [
            ("Vietnamese", "Vietnamese (reference)"), ("Timm", "Timm generator (control)")]:
        logged = {"Latin": "1/8", "Italian": "3/8", "German": "2/8", "Vietnamese": "5/8", "Timm": "7/8"}[name]
        assert f"{name} {logged}" in text, name
        check(f"F042 {name} score", logged, f"{len(res[row]['agrees'])}/8", "exact", f042)
    best = max(len(r["agrees"]) for r in syl)
    check("call: no syllabified text reaches 7/8", "refuted", "refuted" if best < 7 else "not refuted",
          "exact", f042)

    example = " ".join("-".join("".join(s) for s in split(list(w), VOWELS["Latin"].__contains__))
                       for w in ("principio", "creavit", "terram", "spiritus"))
    check("example syllables", "prin-ci-pio crea-vit ter-ram spi-ri-tus", example, "exact",
          line_of("results/t042.md", "example:"), deciding=False)

    with (out / "checks.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T042", "recount", "tolerance", "pass", "deciding", "source"])
        w.writerows(checks)

    base = {lang: cells(*c8.score(units(lang))) for lang in LANGS}
    steps = [("vowels", "vowels per language", "Latin aeiouy; Italian aeiouàèéìòùí; German aeiouäöüy",
              "NFD base aeiouy, æ, œ"),
             ("clusters", "clusters that start a syllable",
              "[bcdfgkpt][lr], qu ch th ph gn sc sch st sp pf tz gl",
              "[bcdfgpt][lr]; ch ph th sch gn as one consonant"),
             ("amount", "how much text", "first 40,000 words", "all words the loader returns (about 60,000)")]
    with (out / "unstated.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "T042", "blind", "cells changed if the blind choice replaces T042's"])
        for key, step, theirs, mine in steps:
            changed = []
            for lang in LANGS:
                alt = cells(*c8.score(units(lang, **{key: "blind"})))
                changed += [f"{lang} {k}: {base[lang][k]} to {alt[k]}" for k in alt if alt[k] != base[lang][k]]
            w.writerow([step, theirs, mine, "; ".join(changed) or "none"])

    failed = [c for c in checks if c[4] == "no"]
    print(f"checks: {len(checks)}, deciding: {sum(c[5] == 'yes' for c in checks)}, failed: {len(failed)}")
    for c in failed:
        print("FAIL", c)
    for lang in LANGS:
        u = units(lang)[:20_000]
        print(lang, "units", res[f"{lang}, one syllable per unit"]["units"],
              "adjacent identical pairs in the first 20,000:", sum(a == b for a, b in zip(u, u[1:])))
    outside = {}
    for lang in LANGS:
        left = [c for w in c8.st.bible(lang)[:WORDS] for c in w
                if blind.is_vowel(c) and c not in VOWELS[lang]]
        outside[lang] = {c: left.count(c) for c in sorted(set(left))}
    print("vowel letters outside T042's sets, first 40,000 words:", outside)


if __name__ == "__main__":
    main(*blind.ARGS)
