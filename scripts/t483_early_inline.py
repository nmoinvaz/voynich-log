"""T483: recompute the numbers of four early checks that were run inline and never saved as scripts.

T013  which glyph an i or e stroke lengthens if it counts forward, and how often that glyph ends the word
T023  word types needed to cover 50, 80 and 90% of the first 20,000 words
T041  whole positions (sign, degree, minute) in Greek numerals as words, on numeral_tables.py's 8 measures
T002  the mod idea: where the true parsing ranks under stage 1's rule, and held-out bits per letter in rounds 1, 2 and 4

T013, T023 and T041 are new code, since the original inline code is not in the repo. T002 only reads the saved JSON files.
Usage: t483_early_inline.py REPO BIBLES WORK DL OUTDIR"""
import json, sys, unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import datatypes_screen as ds, numeral_tables as nu, repeat_screen as rs, slot_types as st, song_check as sc  # noqa: E401,E402

OUT = Path(sys.argv[5]); VOY = rs.voynich_by_language()


def save(name, lines):
    (OUT / f"{name}.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines) + "\n")


def t013():
    md = ["| Text | Strokes with a later base glyph | Commonest lengthened glyphs | Lengthened glyph ends the word |", "|---|---:|---|---:|"]
    for L in "AB":
        host, last = Counter(), 0
        for w in VOY[L]:
            g = sc.TOK.findall(w); base = [i for i, x in enumerate(g) if x not in "ie"]
            for i, x in enumerate(g):
                nxt = next((j for j in base if j > i), None) if x in "ie" else None
                if nxt is not None: host[g[nxt]] += 1; last += nxt == base[-1]
        n = sum(host.values())
        md.append(f"| Voynich {L} | {n:,} | " + ", ".join(f"{g} {v / n:.0%}" for g, v in host.most_common(6)) + f" | {last / n:.0%} |")
    save("t013", md)


def t023():
    chant = [c for w in sc.melody_words(ds.chants(), "word") for c in w]
    md = ["| Text (first 20,000 units) | Types | Needed for 50% | 80% | 90% |", "|---|---:|---:|---:|---:|"]
    for name, ws in (("Voynich A words", VOY["A"]), ("Voynich B words", VOY["B"]), ("Latin Bible words", rs.bible_words(rs.BIBLES / "Latin.xml")), ("Chant notes", chant)):
        counts = sorted(Counter(ws[:20000]).values(), reverse=True); total, need = sum(counts), []
        for share in (.5, .8, .9):
            run = k = 0
            while run / total < share: run += counts[k]; k += 1
            need.append(k)
        md.append(f"| {name} | {len(counts):,} | " + " | ".join(f"{k:,}" for k in need) + " |")
    save("t023", md)


def t041():
    latin = lambda lang, form="NFC": st.bible(lang, form)
    refs = [latin(x) for x in ("Latin", "Italian", "German", "Turkish", "Finnish", "Hungarian", "Hindi")]
    refs += [[[c for c in w if unicodedata.category(c)[0] == "L"] for w in latin("Hebrew", "NFD")], latin("Vietnamese", "NFD"), st.korean_blocks()]
    refs += [[list(unicodedata.normalize("NFD", "".join(w))) for w in latin("Korean")], st.roman(), sc.melody_words(ds.chants(), "word")]
    refs.append([sc.TOK.findall(w) for l in open(Path(sys.argv[1]) / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for w in l.split()])
    refs = [nu.all_measures(w) for w in refs]; vm = [nu.all_measures([sc.TOK.findall(w) for w in VOY[L]]) for L in "AB"]
    keys = list(vm[0]); md = ["| Read | " + " | ".join(keys) + " | Within |", "|---|" + "---:|" * (len(keys) + 1)]
    spell = lambda cells: [x for c in cells for x in nu.greek(c)]
    rows = [[(nu.greek(r[0]), spell(r[1:4]), spell(r[4:7])) for r in month] for month in nu.table_rows()]
    for by in ("row", "column"):
        words = [w for month in rows for line in (month if by == "row" else zip(*month)) for w in line]
        m = nu.all_measures(words); ok = 0; cells = []
        for k in keys:
            tol = .15 * (max(r[k] for r in refs) - min(r[k] for r in refs)); lo, hi = sorted((vm[0][k], vm[1][k]))
            good = lo - tol <= m[k] <= hi + tol; ok += good; cells.append(f"{m[k]:.2f}" + ("" if good else " x"))
        md.append(f"| by {by} | " + " | ".join(cells) + f" | {ok}/{len(keys)} |")
    save("t041", md)


def stage1():
    res = json.load(open(Path(__file__).resolve().parent / "stage1.json"))
    md = ["| Control | Rank of the true parsing | Parsings |", "|---|---:|---:|"]
    for text in ("latin_m6", "greek_m6", "greek_num"):
        r = sorted((x for x in res if x["text"] == text), key=lambda x: (x["k99"] > 30, -x["h2"]))
        rank = next(i for i, x in enumerate(r, 1) if x["marks"] == ["e"] and x["nulls"] == ["s"] and x["before"] and x["mode"] == "count")
        md.append(f"| {text} | {rank} | {len(r):,} |")
    save("t002_stage1", md)


def mod_rounds():
    """Rule in PROTOCOL.md: the Voynich must sit at least 0.3 held-out bits below its surrogate."""
    here = Path(__file__).resolve().parent; load = lambda n: json.load(open(here / f"{n}.json")); best = {}
    def low(k, bits):
        if bits is not None: best[k] = min(best.get(k, 9e9), bits)
    names = {"voynich": "voynich", "surrogate": "surrogate"}
    for r in load("strict_summary"): low(("1", r["lang"], r["m"], names.get(r["text"], "control")), r["best_test"]["test_bits"])
    for r in load("round2_summary"):
        if r["text"] in names: low((f"2 ({r['test']})", r["lang"], r["m"], r["text"]), (r.get("best") or {}).get("test"))
    for r in load("families_summary"):
        if r["text"] in names: low(("4", r["lang"], r["m"], r["text"]), r["heldout"])
    md = ["Held-out bits per letter, best key. Gain = surrogate minus Voynich; the rule needs at least 0.3.", "",
          "| Round | Target | m | Voynich | Surrogate | Gain | Known-key text |", "|---|---|---:|---:|---:|---:|---:|"]
    for k in sorted({k[:3] for k in best}):
        v, u, c = (best.get(k + (t,)) for t in ("voynich", "surrogate", "control"))
        if v and u: md.append(f"| {k[0]} | {k[1]} | {k[2]} | {v:.3f} | {u:.3f} | {u - v:+.3f} | " + (f"{c:.3f} |" if c else "|"))
    save("t002_rounds", md)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    t013(); t023(); t041(); stage1(); mod_rounds()
