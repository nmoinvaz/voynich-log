"""Recount T252: one-use types that split into two types each used 5 or more times."""
import collections
import json
import pathlib
import re
import sys

PAGE = re.compile(r"^<(f[^.>]+)>\s*(?:<!(.*)>)?")
LOCUS = re.compile(r"^<f[^.>]+\.[^,>]+,.([A-Z]).>\s*(.*)$")
GLYPH = re.compile(r"@\d+;|cth|ckh|cph|cfh|ch|sh|.")
CHAR = re.compile(r"@\d+;|.")

EXAMPLES = {
    "A": "otoloaiin dcheodaiin qotodaiin qokaiinos qokalcheal keeodaiin".split(),
    "B": "oksheyqolkeey qokcheodaiin qokeeolchedy qokeeylkain okeeylkaiin olkedykain".split(),
}

PRIMARY = dict(all_loci=False, brace_delete=False, comma_join=False,
               char_units=False, q_keep=False, at_drop=False)


def words_of(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    if opt["brace_delete"]:
        text = re.sub(r"\{[^}]*\}", "", text)
    else:
        text = text.replace("{", "").replace("}", "")
    if opt["comma_join"]:
        text = text.replace(",", "")
    for word in re.split(r"[.,\s]+", text):
        if not word or (not opt["q_keep"] and "?" in word):
            continue
        if opt["at_drop"] and "@" in word:
            continue
        yield word


def load(path, opt):
    texts = {"A": [], "B": []}
    language = None
    for line in pathlib.Path(path).read_text(encoding="latin-1").splitlines():
        if not line or line.startswith("#"):
            continue
        locus = LOCUS.match(line)
        if locus:
            if language and (opt["all_loci"] or locus[1] == "P"):
                texts[language].extend(words_of(locus[2], opt))
            continue
        page = PAGE.match(line)
        if not page:
            sys.exit(f"unparsed line: {line!r}")
        found = re.search(r"\$L=(\w)", page[2] or "")
        language = found[1] if found else None
    return texts


def split_points(word, common, unit):
    units = unit.findall(word)
    return [i for i in range(1, len(units))
            if "".join(units[:i]) in common and "".join(units[i:]) in common]


def measure(words, label, opt):
    unit = CHAR if opt["char_units"] else GLYPH
    uses = collections.Counter(words)
    common = {w for w, n in uses.items() if n >= 5}
    once = [w for w, n in uses.items() if n == 1]
    split = [w for w in once if split_points(w, common, unit)]
    return {
        "tokens": len(words),
        "types": len(uses),
        "common_types": len(common),
        "once": len(once),
        "split": len(split),
        "share_pct": 100 * len(split) / len(once),
        "examples_once_and_split": {w: uses[w] == 1 and bool(split_points(w, common, unit))
                                    for w in EXAMPLES[label]},
        "short_type_uses": {w: uses[w] for w in "o s y ol or".split()},
        "first_split_in_order": split[:6],
    }


def main(path, out):
    readings = {"primary": PRIMARY}
    readings.update({name: {**PRIMARY, name: True} for name in PRIMARY})
    result = {}
    for name, opt in readings.items():
        texts = load(path, opt)
        result[name] = {label: measure(words, label, opt) for label, words in texts.items()}
    pathlib.Path(out).write_text(json.dumps(result, indent=1) + "\n")
    for name, row in result.items():
        for label, m in row.items():
            print(f"{name:13} {label} tokens {m['tokens']:6} once {m['once']:5} split {m['split']:5} "
                  f"share {m['share_pct']:.3f} examples "
                  f"{sum(m['examples_once_and_split'].values())}/6")


if __name__ == "__main__":
    main(*sys.argv[1:])
