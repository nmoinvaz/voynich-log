"""Judge T252's Voynich values under the reviewed code's convention, one unstated step at a time.

Usage: t1415_judge.py ZL3b-n.txt OUTDIR
"""
import collections
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import t1415_recount as blind  # noqa: E402

LOCUS_PAGE = re.compile(r"^<(f[^.>]+)\.")
PLAIN_PAGE = re.compile(r"f\d+[rv]\d?")

CODE = dict(all_loci=False, brace_delete=False, comma_join=False, char_units=False,
            letters_only=True, tilde_joins=True, plain_pages_only=True, distinct_parts=False,
            last_reading=False)

TARGET = {"A": {"once": 2199, "share": 33.2, "model": 5.4, "margin": 27.8},
          "B": {"once": 3229, "share": 41.2, "model": 9.3, "margin": 31.9}}
OUT_OF_SCOPE = [
    ("German hybrid A one-use types", "1807"), ("German hybrid A share %", "5.4"),
    ("Latin A-size one-use types", "1741"), ("Latin A-size share %", "1.2"),
    ("German hybrid B one-use types", "2273"), ("German hybrid B share %", "9.3"),
    ("Latin B-size one-use types", "3240"), ("Latin B-size share %", "2.3"),
    ("F252 best model range %", "5-9"), ("F252 Latin range %", "1-2"),
]


def load(path, opt):
    texts = {"A": [], "B": []}
    language = None
    for line in pathlib.Path(path).read_text(encoding="latin-1").splitlines():
        if not line or line.startswith("#"):
            continue
        locus = blind.LOCUS.match(line)
        if not locus:
            found = re.search(r"\$L=(\w)", line)
            language = found[1] if found else None
            continue
        page = LOCUS_PAGE.match(line)[1]
        if not language or (opt["plain_pages_only"] and not PLAIN_PAGE.fullmatch(page)):
            continue
        if not opt["all_loci"] and locus[1] != "P":
            continue
        text = locus[2]
        if opt["tilde_joins"]:
            text = text.replace("<~>", "")
        if opt["last_reading"]:
            text = re.sub(r"\[[^\]]*:([^:\]]*)\]", r"\1", text)
        for word in blind.words_of(text, {**blind.PRIMARY, **opt, "q_keep": opt["letters_only"]}):
            if not opt["letters_only"] or re.fullmatch(r"[a-z]+", word):
                texts[language].append(word)
    return texts


def measure(words, opt):
    unit = blind.CHAR if opt["char_units"] else blind.GLYPH
    uses = collections.Counter(words)
    common = {w for w, n in uses.items() if n >= 5}
    once = [w for w, n in uses.items() if n == 1]

    def splits(word):
        units = unit.findall(word)
        for i in range(1, len(units)):
            left, right = "".join(units[:i]), "".join(units[i:])
            if left in common and right in common and not (opt["distinct_parts"] and left == right):
                return True
        return False

    split = [w for w in once if splits(w)]
    longest = sorted(split, key=lambda w: -len(unit.findall(w)))[:6]
    return {"tokens": len(words), "types": len(uses), "once": len(once), "split": len(split),
            "share_pct": 100 * len(split) / len(once), "uses": uses, "split_words": set(split),
            "examples": longest}


def reading(path, **change):
    opt = {**CODE, **change}
    return {label: measure(words, opt) for label, words in load(path, opt).items()}


def summary(result):
    return {label: {k: m[k] for k in ("tokens", "types", "once", "split", "share_pct", "examples")}
            for label, m in result.items()}


def cell(result):
    return "; ".join(f"{L} {m['once']} one-use, {m['share_pct']:.1f}%" for L, m in result.items())


def checks(code):
    rows = []

    def add(name, target, recount, tolerance, passed, role="deciding"):
        rows.append([name, target, recount, tolerance, passed, role])

    for L, t in TARGET.items():
        m = code[L]
        share = m["share_pct"]
        add(f"{L} one-use types", t["once"], m["once"], "exact", m["once"] == t["once"])
        add(f"{L} split share %", t["share"], f"{share:.3f}", "equal at 1 decimal",
            round(share, 1) == t["share"])
        for word in blind.EXAMPLES[L]:
            found = word in m["split_words"]
            add(f"{L} example {word}", "one-use and splits", found, "exact", found)
        add(f"{L} call: share minus model >= 10", "yes", "yes" if share - t["model"] >= 10 else "no",
            "exact", share - t["model"] >= 10)
        add(f"{L} margin over model, points", t["margin"], f"{share - t['model']:.3f}", "0.1",
            abs(share - t["model"] - t["margin"]) <= 0.1)
    for L in TARGET:
        same = code[L]["examples"] == blind.EXAMPLES[L]
        add(f"{L} six examples in printed order", " ".join(blind.EXAMPLES[L]),
            " ".join(code[L]["examples"]), "exact", same, "beside")
    add("F252: a third (A)", "one third", f"{code['A']['share_pct']:.1f}%", "wording",
        round(code["A"]["share_pct"] / 100 * 3) == 1, "beside")
    add("F252: two-fifths (B)", "two fifths", f"{code['B']['share_pct']:.1f}%", "wording",
        round(code["B"]["share_pct"] / 100 * 5) == 2, "beside")
    for word in "o s y ol or".split():
        uses = {L: code[L]["uses"][word] for L in TARGET}
        add(f"F252 caveat: {word} is a common type", "used 5+ times",
            f"A {uses['A']}; B {uses['B']}", "5+ in both", min(uses.values()) >= 5, "beside")
    for name, value in OUT_OF_SCOPE:
        add(name, value, "", "", "not checked", "out of scope")
    return rows


STEPS = [
    ("Which characters a word may hold", "only a-z; @NNN;, apostrophe and capital words are dropped",
     "drop only words with ?", dict(letters_only=False)),
    ("The <~> mark", "deleted, so its two sides join", "word break", dict(tilde_joins=False)),
    ("The rosettes page fRos ($L=B)", "skipped: its name is not f<number><r or v>", "kept in B",
     dict(plain_pages_only=False)),
    ("Which loci", "paragraph loci (P) only", "same", dict(all_loci=True)),
    ("Comma (doubtful space)", "splits words", "same", dict(comma_join=True)),
    ("Braced letters", "kept", "same", dict(brace_delete=True)),
    ("Alternate readings [x:y]", "first reading", "same", dict(last_reading=True)),
    ("Glyph units", "cth ckh cph cfh ch sh are one glyph", "same", dict(char_units=True)),
    ("May both parts be the same type", "yes", "same", dict(distinct_parts=True)),
]


def main(path, out):
    out = pathlib.Path(out)
    code = reading(path)
    logged = reading(path, brace_delete=True)
    rows = checks(code)
    with open(out / "checks.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["name", "T252", "recount", "tolerance", "pass", "role"])
        writer.writerows(rows)

    result = {"code": summary(code), "brace_delete": summary(logged), "steps": {}}
    with open(out / "unstated.csv", "w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["step", "code", "blind_reading", "other_choice_tried", "with_code",
                         "with_other_choice"])
        for name, taken, mine, change in STEPS:
            other = reading(path, **change)
            result["steps"][name] = summary(other)
            writer.writerow([name, taken, mine, " ".join(change), cell(code), cell(other)])
        order = "the six splitting types with the most glyphs, ties by first use"
        writer.writerow(["Which examples are printed", order, "not chosen", "none",
                         "see checks.csv", "examples only; no count moves"])
    (out / "judge.json").write_text(json.dumps(result, indent=1) + "\n")

    deciding = [r for r in rows if r[5] == "deciding"]
    failed = [r for r in deciding if not r[4]]
    print("code reading:", cell(code))
    print("brace letters deleted:", cell(logged))
    for r in rows:
        if r[4] is False:
            print("FAIL", r)
    print(f"deciding {len(deciding)}, failed {len(failed)}")
    print("verdict", "supported" if not failed else "refuted")


if __name__ == "__main__":
    main(*sys.argv[1:])
