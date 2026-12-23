#!/usr/bin/env python3
"""Recount of T142 and T146: paragraph-closing words in ZL3b."""
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

DATA = Path.home() / "Source/voynich-log/dl/ivtff/ZL3b-n.txt"
SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
OUT = Path(__file__).resolve().parent.parent / "results/t1374"

PRIMARY = dict(braces="keep", comma=True, gap=True, types="P", unread=True,
               final_ends=False, first_mid=True, tokens=False, tilde=True, rosettes=True, empty_stem=True)
# the reviewed scripts' convention, read after the blind counts were pushed
REVIEWED = dict(unread="az", tilde=False, rosettes=False, final_ends=True, empty_stem=False)
READINGS = {
    "reviewed_logged": dict(REVIEWED, braces="delete"),
    "reviewed_committed": REVIEWED,
}
# each reviewed step taken back to the primary, on the logged-era reading
BACK = {
    "braces": "keep", "unread": True, "tilde": True, "rosettes": True,
    "final_ends": False, "empty_stem": True,
}
VARIANTS = {
    "braces_deleted": dict(braces="delete"),
    "comma_joins": dict(comma=False),
    "gap_joins": dict(gap=False),
    "p0_p1_only": dict(types="P01"),
    "unreadable_dropped": dict(unread=False),
    "line_final_with_paragraph_ends": dict(final_ends=True),
    "mid_line_without_first": dict(first_mid=False),
    "stems_as_tokens": dict(tokens=True),
}

# (word, final count, final %, other count, other %, ratio)
T142 = {
    "A": [("daiin", "24", "10.3", "79", "6.0", "1.72"), ("dy", "6", "2.6", "42", "3.2", "0.81"),
          ("cthy", "3", "1.3", "23", "1.7", "0.74"), ("chor", "3", "1.3", "3", "0.2", "5.65"),
          ("shy", "3", "1.3", "6", "0.5", "2.83")],
    "B": [("chedy", "11", "2.3", "24", "1.2", "1.92"), ("shedy", "10", "2.1", "10", "0.5", "4.19"),
          ("chey", "8", "1.7", "7", "0.4", "4.79"), ("daiin", "6", "1.3", "20", "1.0", "1.26"),
          ("qokeey", "6", "1.3", "4", "0.2", "6.29")],
}


# (step, reviewed convention, other convention, reading that takes it the other way)
UNSTATED = [
    ("letters inside {...}", "dropped, the loader when logged", "kept, the committed loader", "reviewed_committed"),
    ("words not wholly a-z", "dropped before the line's last word is taken", "kept", "reviewed_logged_but_unread"),
    ("fRos", "left out by the page-name pattern", "kept as a B page", "reviewed_logged_but_rosettes"),
    ("<~>", "removed, joining the two words", "word break", "reviewed_logged_but_tilde"),
    ("T146 line-final", "every line end, paragraph ends included", "paragraph ends excluded",
     "reviewed_logged_but_final_ends"),
    ("T146 bare am, ol, or", "no stem", "empty stem", "reviewed_logged_but_empty_stem"),
]


def lines(opt):
    """Yield (language, words, ends_paragraph) for each paragraph-text locus."""
    lang = None
    for raw in DATA.read_text(encoding="utf-8").splitlines():
        if not raw or raw.startswith("#"):
            continue
        header = re.match(r"<f\w+>\s+<!(.*)>", raw)
        if header:
            found = re.search(r"\$L=(\w)", header.group(1))
            lang = found.group(1) if found else None
            continue
        locus = re.match(r"<f\w+\.\w+,.(\w\w)[^>]*>\s+(.*)", raw)
        if not locus:
            sys.exit(f"unparsed line: {raw!r}")
        kind, text = locus.groups()
        if not opt["rosettes"] and raw.startswith("<fRos"):
            continue
        if kind[0] != "P" or lang not in ("A", "B"):
            continue
        if opt["types"] == "P01" and kind not in ("P0", "P1"):
            continue
        ends = "<$>" in text
        if not opt["gap"]:
            text = text.replace("<->", "")
        text = text.replace("<->", ".").replace("<~>", "." if opt["tilde"] else "")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
        if opt["braces"] == "delete":
            text = re.sub(r"\{[^}]*\}", "", text)
        else:
            text = text.replace("{", "").replace("}", "")
        if not opt["comma"]:
            text = text.replace(",", "")
        words = [w for w in re.split(r"[.,\s]+", text) if w]
        if opt["unread"] == "az":
            words = [w for w in words if re.fullmatch(r"[a-z]+", w)]
        elif not opt["unread"]:
            words = [w for w in words if "?" not in w and "@" not in w]
        if words:
            yield lang, words, ends


def count(change):
    opt = {**PRIMARY, **change}
    data = list(lines(opt))
    out = {}
    for lang in ("A", "B"):
        final = Counter(w[-1] for l, w, e in data if l == lang and e)
        other = Counter(w[-1] for l, w, e in data if l == lang and not e)
        nf, no = sum(final.values()), sum(other.values())

        def row(word):
            share, rest = final[word] / nf, other[word] / no
            return {"word": word, "final": final[word], "final_share": share,
                    "other": other[word], "other_share": rest,
                    "ratio": share / rest if rest else None}

        out[lang] = {"final_words": nf, "other_ends": no,
                     "top": [row(w) for w, _ in final.most_common(5)],
                     "fifth_count": final.most_common(5)[-1][1],
                     "listed": {r[0]: row(r[0]) for r in T142[lang]}}

    ends, seen = [], set()
    for lang, words, end in data:
        if lang != "B":
            continue
        if opt["final_ends"] or not end:
            ends.append(words[-1])
        start = 0 if opt["first_mid"] else 1
        seen.update(words[start:-1])
        if end:
            seen.add(words[-1])
    for name, suffixes in (("am", ("am",)), ("ol_or", ("ol", "or"))):
        stems = [w[:-2] for w in ends if w.endswith(suffixes) and (opt["empty_stem"] or len(w) > 2)]
        if not opt["tokens"]:
            stems = sorted(set(stems))
        hit = [s for s in stems if s + "aiin" in seen or s + "ain" in seen]
        out[name] = {"stems": len(stems), "hit": len(hit), "share": len(hit) / len(stems)}
    return out


def checks(res):
    rows = []

    def add(name, logged, own, ok=None):
        rows.append((name, logged, own, "0 (exact)", "yes" if (logged == own if ok is None else ok) else "no"))

    add("A paragraph-final words", "234", str(res["A"]["final_words"]))
    for lang in ("A", "B"):
        for word, *logged in T142[lang]:
            r = res[lang]["listed"][word]
            own = (str(r["final"]), f"{100 * r['final_share']:.1f}", str(r["other"]),
                   f"{100 * r['other_share']:.1f}", f"{r['ratio']:.2f}" if r["ratio"] else "none")
            for field, a, b in zip(("count", "share %", "other count", "other share %", "ratio"),
                                   logged, own):
                add(f"{lang} {word} {field}", a, b)
            add(f"{lang} {word} in top five", f">={res[lang]['fifth_count']}", str(r["final"]),
                r["final"] >= res[lang]["fifth_count"])
        add(f"{lang} top word", T142[lang][0][0], res[lang]["top"][0]["word"])
    for name, label, logged in (("am", "-am", ("138", "65", "47.1", "0.47101449275362317")),
                                ("ol_or", "-ol/-or", ("65", "34", "52.3", "0.5230769230769231"))):
        r = res[name]
        own = (str(r["stems"]), str(r["hit"]), f"{100 * r['share']:.1f}", repr(r["share"]))
        for field, a, b in zip(("stems", "with -aiin/-ain", "share %", "share"), logged, own):
            add(f"B {label} {field}", a, b)

    top = {lang: res[lang]["top"][0] for lang in ("A", "B")}
    for lang, logged in (("A", "undecided"), ("B", "refuted")):
        r = top[lang]
        call = ("supported" if r["final_share"] >= 0.10 and r["ratio"] >= 3
                else "refuted" if r["final_share"] < 0.05 else "undecided")
        add(f"T142 call {lang}", logged, call)
    gap = res["am"]["share"] - res["ol_or"]["share"]
    add("T146 call", "refuted", "supported" if gap >= 0.15 else "refuted")
    return rows


def main():
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != SHA:
        sys.exit("data hash differs")
    results = {"primary": count({})}
    results.update({name: count(change) for name, change in VARIANTS.items()})
    results.update({name: count(change) for name, change in READINGS.items()})
    judged = READINGS["reviewed_logged"]
    for step, value in BACK.items():
        results[f"reviewed_logged_but_{step}"] = count({**judged, step: value})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "counts.json").write_text(json.dumps(results, indent=1) + "\n")
    for file, name in (("checks.csv", "reviewed_logged"), ("checks_committed.csv", "reviewed_committed"),
                       ("checks_blind.csv", "primary")):
        with open(OUT / file, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(("name", "logged", "recount", "tolerance", "pass"))
            w.writerows(checks(results[name]))
    with open(OUT / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("step", "reviewed", "other", "rows failing the other way", "values the other way", "calls"))
        for step, theirs, other, name in UNSTATED:
            rows = checks(results[name])
            bad = [r for r in rows if r[4] == "no"]
            calls = "change" if any("call" in r[0] for r in bad) else "unchanged"
            w.writerow((step, theirs, other, len(bad), "; ".join(f"{r[0]} {r[2]}" for r in bad) or "none", calls))
    for name, res in results.items():
        bad = [r for r in checks(res) if r[4] == "no"]
        print(f"{name}: {len(bad)} of {len(checks(res))} rows fail")
        for r in bad:
            print(f"  {r[0]}: logged {r[1]}, recount {r[2]}")


if __name__ == "__main__":
    main()
