"""Recount the reviewed populations from local transcriptions."""
from collections import defaultdict
import hashlib
import html
import re
import sys
import unicodedata as ud
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1373_blind import Report, cli, fisher, ordinary, positions, require, transform, write

INPUTS = ("bible/Latin.xml", "dioscorides/dioscorides.xml", "ivtff/ZL3b-n.txt")
# Encode compound units as single symbols outside the plain alphabet.
COMPOUNDS = dict(zip(("ckh", "cth", "cph", "cfh", "ch", "sh"), "KTPFCS"))
GLYPHS = re.compile("|".join(COMPOUNDS) + "|[a-z]")
TRIALS = (("pf", "drop"), ("pf", "tk"), ("pf", "kt"), ("tk", "drop"))


def units(text):
    return "".join(COMPOUNDS.get(g, g) for g in GLYPHS.findall(text))


def parse(text, keep):
    meta = {}
    for line in text.splitlines():
        m = re.match(r"<(f[0-9]+[rv][0-9]?)>\s*<!(.*?)>", line)
        if m:
            meta[m[1]] = dict(re.findall(r"\$(\w)=(\w+)", m[2]))
            continue
        m = re.match(r"<(f[0-9]+[rv][0-9]?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", line)
        if not m:
            continue
        page, num, tag, body = m.groups()
        info = meta.get(page, {})
        if info.get("L") not in ("A", "B"):
            continue
        body = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", body)
        start = tag == "@" or "<%>" in body
        body = re.sub(r"<[^>]*>", "", body.replace("<->", "."))
        body = re.sub(r"\{([^}]*)\}", r"\1" if keep else "", body)
        words = [units(w) for w in re.split("[.,]", body) if re.fullmatch("[a-z]+", w)]
        if words:
            yield info["L"], page, info.get("I"), start, words, page+"."+num


def bible(text):
    words = []
    for segment in re.finditer(r"<seg\b[^>]*>(.*?)</seg>", text, re.S):
        letters = ud.normalize("NFC", html.unescape(segment[1]).lower())
        words.extend("".join(c if ud.category(c)[0] in "LM" else " " for c in letters).split())
        if len(words) >= 60000:
            return words[:60000]
    raise ValueError("Latin sample incomplete")


def latin(words, result):
    first = ["#"+w for w in words[::40]]
    pool = [w for j, w in enumerate(words) if j % 40]
    middle = [w for w in pool if len(w) >= 2]
    lex, base = ordinary(pool)
    passed = result.pair("Latin", first, middle, lex, "drop", base,
                         lambda a, b, c, p: a > c-.10 and p < .01)
    result.value("Latin.call", "passes" if passed else "fails")
    require(passed, "Latin control failed before testing manuscript")


def greek(text):
    # The cut goes up to the next chapter opening, even across a book boundary.
    marks = list(re.finditer(r'<div type="textpart" subtype="chapter" n="([^"]*)">', text))
    for j in range(1, len(marks)):
        end = marks[j+1].start() if j+1 < len(marks) else len(text)
        part = re.sub(r"<[^>]*>", " ", text[marks[j].end():end])
        plain = "".join(c for c in ud.normalize("NFD", part.lower()) if not ud.combining(c))
        tokens = re.findall("[α-ω]+", plain)
        if len(tokens) >= 6:
            yield marks[j][1], tokens


def recurrence(pages, mode, body=True, unconditional=True):
    matches = []
    for page, (title, rest) in pages.items():
        eligible = title[0] in "pftk"
        target = transform(title, mode if unconditional or eligible else "raw")
        if target in rest or (body and any(w[0] in "pftk" and transform(w, mode) == target
                                           for w in rest)):
            matches.append(page)
    return matches


def herbal(rows, result, audit):
    words = defaultdict(list)
    starts = {}
    for lg, pg, section, first, line, locus in rows:
        if lg == "A" and section == "H":
            words[pg].extend(line)
            if first:
                starts.setdefault(pg, line[0])
    pages = {pg: (w, words[pg][1:]) for pg, w in starts.items()}
    audit.append(("herbal", "other_initial", sum(t[0] not in "pftk" for t in starts.values())))
    audit.append(("herbal", "different_page_start", sum(words[p][0] != w for p, w in starts.items())))
    result.value("Herbal.count", len(pages))
    for mode in ("raw", "drop", "tk"):
        hits = recurrence(pages, mode)
        result.rate("Herbal."+mode, len(hits), len(pages))
        for label, body, unconditional in (("title_only", False, True), ("eligible_only", True, False)):
            alt = recurrence(pages, mode, body, unconditional)
            audit.append(("herbal", mode+"_"+label, len(alt)))
            audit.append(("herbal", mode+"_delta_"+label, " ".join(sorted(set(hits)^set(alt)))))


def layout(rows, lg, result, audit, contrasts):
    lines = [r for r in rows if r[0] == lg]
    titles = [r[4][0] for r in lines if r[3]]
    later = [w for r in lines if not r[3] for w in r[4]]
    after = [w for r in lines if r[3] for w in r[4][1:]]
    middle = [w for r in lines for w in r[4][1:]]
    pool, base = ordinary(middle)
    wide, wide_base = ordinary(later+after)
    result.value(lg+".paragraphs", len(titles))
    audit.extend([(lg, "lines", len(lines)), (lg, "lookup_tokens", len(middle)),
                  (lg, "lookup_types", len(pool)), (lg, "whole_rest_n", wide_base[1]),
                  (lg, "whole_rest_hits", wide_base[0])])
    groups = (titles, after, later)
    positions(result, lg, groups, lambda w: "p" in w or "f" in w)
    for name, group in zip(("first", "rest", "later"), groups):
        audit.append((lg, name+"_including_benched", sum(bool(set(w) & set("pfPF")) for w in group)))
    wins = []
    for glyphs, mode in TRIALS:
        def selected(group):
            return [w for w in group if len(w) > 1 and w[0] in glyphs]
        a, b = selected(titles), selected(middle)
        if mode == "drop":
            audit.append((lg, glyphs+"_single_title", sum(len(w) == 1 and w in glyphs for w in titles)))
            audit.append((lg, glyphs+"_single_middle", sum(len(w) == 1 and w in glyphs for w in middle)))
            audit.append((lg, glyphs+"_line_final", len(selected([r[4][-1] for r in lines if len(r[4]) > 1]))))
        key = ".".join((lg, glyphs, mode))
        passed = result.pair(key, a, b, pool, mode, base)
        wins.append(passed)
        for label, group in (("first", a), ("middle", b)):
            for population, lex in (("line", pool), ("paragraph", wide)):
                hits = sum(transform(w, mode) in lex for w in group)
                contrasts.append((key, label, population, hits, len(group), f"{hits/len(group):.1%}"))
        x, y = [sum(transform(w, mode) in pool for w in group) for group in (a, b)]
        audit.extend([(key, "p", fisher(x, len(a), y, len(b))),
                      (key, "gap_pp", 100*(base[0]/base[1]-x/len(a))),
                      (key, "passes", int(passed))])
    rates = [sum("p" in w or "f" in w for w in g)/len(g) for g in groups]
    return any(wins), rates[0] > rates[1] > rates[2]


def calculate(raw, keep):
    result = Report()
    audit, contrasts = [], []
    latin(bible(raw[0]), result)
    entries = list(greek(raw[1]))
    matches = [w[0] in w[1:] for _, w in entries]
    result.value("Dioscorides.count", len(entries))
    result.rate("Dioscorides.raw", sum(matches), len(entries))
    audit.append(("Greek", "extra_prefaces", sum(tag == "preface" for tag, _ in entries)))
    audit.append(("Greek", "preface_hits", sum(ok for ok, (tag, _) in zip(matches, entries) if tag == "preface")))
    rows = list(parse(raw[2], keep))
    herbal(rows, result, audit)
    flags = [layout(rows, lg, result, audit, contrasts) for lg in "AB"]
    result.value("F150.call", "supported" if any(f[0] for f in flags) else "refuted")
    result.value("F151.call", "supported" if all(f[1] for f in flags) else "unsupported")
    result.value("recurrence.order", "lower" if all(float(result.values["Herbal."+m][:-1]) <
                 float(result.values["Dioscorides.raw"][:-1]) for m in ("raw","drop","tk")) else "other")
    return result, audit, contrasts


def run(data, out):
    raw = [(data/f).read_bytes() for f in INPUTS]
    write(out/"inputs.csv", "file sha256", [(p, hashlib.sha256(x).hexdigest()) for p,x in zip(INPUTS,raw)])
    texts = [x.decode("utf-8") for x in raw]
    for tag, keep in (("keep", True), ("discard", False)):
        result, audit, contrasts = calculate(texts, keep)
        result.save(out, tag)
        write(out/(tag+"_audit.csv"), "group statistic value", audit)
        write(out/(tag+"_lookup.csv"), "case position exclude_openers hits n rate", contrasts)
        print(tag, result.values["Latin.call"], result.values["F150.call"], result.values["F151.call"])


def verify(mutate):
    sample = "<f2r> <! $L=A $I=H>\n<f2r.1,*P0> <%>{p}ar.cphai.[f:p]o,a?<$>\n<f2r.2,+P0> k.a"
    keep, later = parse(sample, True)
    require(keep[3] and not later[3], "explicit start")
    require(keep[4] == ["par", "Pai", "fo"] and next(parse(sample, False))[4][0] == "ar", "ligature")
    toy = {"a": ("por", ["tor"]), "b": ("for", ["or"]), "c": ("al", ["l"])}
    require(recurrence(toy, "drop") == (["b"] if mutate else ["a", "b", "c"]), "page transform")
    require(recurrence(toy, "tk") == ["a"], "initial swap")
    require(units("cphf") == "Pf", "compound unit")


if __name__ == "__main__":
    cli(run, verify)
