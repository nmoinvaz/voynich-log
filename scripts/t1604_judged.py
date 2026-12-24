"""T1604 under the reviewed conventions, with one toggle per unstated step.
py t1604_judged.py DL ZL OUT"""
import csv
import json
import os
import random
import re
import sys
from math import sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1604_recount as blind  # noqa: E402

GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
DROPPED = set("iIwxyzWXYZ0128")
NOTE = set("89abcdefghjklmnopqrsABCDEFGHJKLMNOPQRS")


def folio_key(folio):
    hit = re.match(r"(\d+)([rv]?)", folio or "")
    return (int(hit.group(1)), hit.group(2)) if hit else (10**9, "")


def load_chants(dl, ordered=True):
    csv.field_size_limit(10**8)
    rows = []
    with open(os.path.join(dl, "cantus", "csv", "chant.csv"), encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if not row["volpiano"]:
                continue
            try:
                sequence = float(row["sequence"])
            except ValueError:
                sequence = 1e9
            # line_num is the last line of the CSV record
            rows.append((row["source_id"], folio_key(row["folio"]), sequence, row["id"],
                         row["volpiano"], reader.line_num))
    if ordered:
        rows.sort(key=lambda r: r[:3])
    return [(r[3], r[4], r[5]) for r in rows]


def staff_first_notes(volpiano, gap_hides_break=True, dropped=DROPPED):
    """first note of each staff line; with gap_hides_break a `6` beside a `7` joins the lines"""
    out = []
    broke = gap = False
    for c in volpiano:
        if c in dropped:
            continue
        if c == "7":
            broke = True
        elif c == "6":
            gap = True
        elif c in NOTE:
            if not out or (broke and not (gap and gap_hides_break)):
                out.append(c.lower())
            broke = gap = False
    return out


def chant_units(rows, sample=20000, sample_seed=3, min_lines=4, gap_hides_break=True,
                dropped=DROPPED):
    if sample:
        rows = random.Random(sample_seed).sample(rows, min(sample, len(rows)))
    units = []
    for ident, volpiano, _ in rows:
        notes = staff_first_notes(volpiano, gap_hides_break, dropped)
        if len(notes) >= min_lines:
            units.append((ident, notes))
    return units


def voynich_units(zl, min_lines=4, braces="keep", ligatures=True, all_loci=False,
                  clean_words=True, page=r"f\d+[rv]\d?", trace=None):
    language = {}
    lines = []
    with open(zl, encoding="utf-8") as f:
        for number, raw in enumerate(f, 1):
            head = re.match("<(" + page + r")>\s.*\$L=([AB])", raw)
            if head:
                language[head.group(1)] = head.group(2)
                continue
            kind = r"\w\w?" if all_loci else r"P\w?"
            locus = re.match("<(" + page + r")\.(\d+),[@+*=~&]?" + kind + r">\s*(.*)", raw)
            if not locus:
                continue
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus.group(3)).replace("<->", ".")
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", text)
            words = re.split(r"[.,]", text)
            if clean_words:
                words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
            else:
                words = [m.group() for m in [re.search(r"[a-z].*", text.strip())] if m]
            if words:
                first = GLYPH.match(words[0]).group() if ligatures else words[0][0]
                lines.append((locus.group(1), first))
                if trace is not None:
                    trace[number] = (language.get(locus.group(1)), first)
    out = {}
    for lang in "AB":
        pages = []
        for page, first in lines:
            if language.get(page) != lang:
                continue
            if not pages or pages[-1][0] != page:
                pages.append((page, []))
            pages[-1][1].append(first)
        out[lang] = [(p, g) for p, g in pages if len(g) >= min_lines]
    return out


def measure(units, seed, method, draws=200, exact=False):
    pairs = sum(len(s) - 1 for _, s in units)
    real = sum(blind.same_pairs(s) for _, s in units)
    rng = random.Random(seed)
    lists = [list(s) for _, s in units]
    totals = []
    for _ in range(draws):
        total = 0
        for seq in lists:
            if method == "sample":
                work = rng.sample(seq, len(seq))
            else:
                work = seq[:]
                rng.shuffle(work)
            total += blind.same_pairs(work)
        totals.append(total)
    hits = sum(t <= real for t in totals)
    mean = sum(totals) / draws / pairs
    sd = sqrt(sum((t / pairs - mean) ** 2 for t in totals) / (draws - 1))
    out = {"units": len(units), "pairs": pairs, "real_pairs": real, "real": real / pairs,
           "shuffled_total": sum(totals), "shuffled": mean, "sd": sd, "se": sd / sqrt(draws),
           "ratio": real / pairs / mean, "hits": hits, "p": (1 + hits) / (draws + 1),
           "draws": draws}
    if exact:
        exact_mean, exact_p = blind.exact_null(units, real, floor=1e-60)
        out.update(exact_shuffled=exact_mean / pairs, exact_ratio=real / exact_mean,
                   exact_p=exact_p)
    return out


def main(dl, zl, out):
    blind.lower_priority()
    os.makedirs(out, exist_ok=True)
    rows = load_chants(dl)
    result = {"chants_with_volpiano": len(rows), "judged": {}, "toggles": {}}

    def texts(chant_kw, voynich_kw):
        units = {"chant": chant_units(rows, **chant_kw)}
        units.update(voynich_units(zl, **voynich_kw))
        return units

    readings = {"committed": ({}, {}), "stated_breaks": (dict(gap_hides_break=False), {}),
                "braces_deleted": ({}, dict(braces="delete"))}
    for name, (chant_kw, voynich_kw) in readings.items():
        result["judged"][name] = {}
        for text, units in texts(chant_kw, voynich_kw).items():
            result["judged"][name][text] = {
                "own": measure(units, blind.SEED, "shuffle", exact=True),
                "replay": measure(units, 7, "sample")}

    toggles = [("chant_all_chants", "chant", dict(sample=0)),
               ("chant_sample_seed_0", "chant", dict(sample_seed=0)),
               ("chant_sample_seed_1", "chant", dict(sample_seed=1)),
               ("chant_sample_seed_2", "chant", dict(sample_seed=2)),
               ("chant_sample_seed_4", "chant", dict(sample_seed=4)),
               ("chant_min_2_lines", "chant", dict(min_lines=2)),
               ("chant_keep_note_8", "chant", dict(dropped=DROPPED - {"8"})),
               ("chant_rows_in_csv_order", "chant", dict(ordered=False)),
               ("voynich_with_fRos", "voynich", dict(page=r"f\w+")),
               ("voynich_min_2_lines", "voynich", dict(min_lines=2)),
               ("voynich_single_letters", "voynich", dict(ligatures=False)),
               ("voynich_all_loci", "voynich", dict(all_loci=True)),
               ("voynich_first_letter_any_word", "voynich", dict(clean_words=False))]
    for name, kind, kw in toggles:
        if kind == "chant":
            source = load_chants(dl, ordered=False) if "ordered" in kw else rows
            kw = {k: v for k, v in kw.items() if k != "ordered"}
            units = {"chant": chant_units(source, **kw)}
        else:
            units = voynich_units(zl, **kw)
        result["toggles"][name] = {t: measure(u, blind.SEED, "shuffle") for t, u in units.items()}

    with open(os.path.join(out, "judged.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=1)
        f.write("\n")
    flat = [(n, t, k, r) for n, d in result["judged"].items() for t, ks in d.items()
            for k, r in ks.items()]
    flat += [(n, t, "own", r) for n, d in result["toggles"].items() for t, r in d.items()]
    for name, text, kind, r in flat:
        print(f"{name:30} {text:6} {kind:6} units {r['units']:6} pairs {r['pairs']:7} "
              f"real {100 * r['real']:.3f} shuf {100 * r['shuffled']:.3f} ratio {r['ratio']:.4f} "
              f"p {r['p']:.4f}"
              + (f" exact {100 * r['exact_shuffled']:.3f} {r['exact_ratio']:.4f} p {r['exact_p']:.3g}"
                 if "exact_p" in r else ""))


if __name__ == "__main__":
    main(*sys.argv[1:4])
