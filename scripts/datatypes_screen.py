"""Round 2 of the key-free screen: other data types, songs included. Fixed before any result (2026-12-17).

Question: could one Voynich word stand for one unit of a melody, a song text, a list, a recipe or a
table? Same measure as round 1 (repeat_screen.py): same-unit rate at lag k over the rate after
shuffling each 300-unit page. No key and no uniform homophone choice changes it.

Candidates (real data unless marked):
  melody   Cantus chant melodies (Volpiano), in source/folio/sequence order. One word = a note, a
           neume, a sung syllable, a sung word, or a melodic interval.
  lyrics   Cantus chant texts in the same order: all, and by genre (antiphon, responsory, hymn,
           litany, sequence, mass ordinary). Schemes as round 1: word, letter, chunk 1-2, 2, 3.
  psalms   Book of Psalms, all 108 Bible languages, 5 schemes.
  lists    Census and genealogy chapters (Num 1-4, 7, 26; 1 Chr 1-9; Ezra 2; Neh 7, 11-12), 108
           languages, 5 schemes.
  recipe   Apicius books 1-5 (Latin Library). herbal: Macer Floridus (repo vers.tsv).
  table    Computed almanac (synthetic layout, real astronomy): daily sun and moon sign, degree and
           minute for 1400-1409. One word = one cell, or one digit/letter.
Units per candidate: up to 600,000 (Bible subsets: 60,000, as round 1). At least 5 pages.

Pass rule, all three: lag 1 >= 0.85 x Voynich lag 1; lag 2 >= 0.85 x Voynich lag 2; mean of lags
3-10 >= 0.85 x Voynich mean of lags 3-10. Voynich value = lower of Currier A and B.
Controls, scored first: Latin Bible with 15% of words replaced by a copy of a word 1-10 back must
pass; Voynich A shuffled within pages must fail. If either misbehaves, stop and report.
A survivor is a candidate, not a reading. It gets the page-size check (200, 500) and nothing more.
Types per 10,000 units are shown as context only: a source with far fewer types than the Voynich
needs many spellings per unit; one with more needs several units per spelling.
"""
import csv
import html
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import repeat_screen as rs  # noqa: E402

REPO, BIBLES, OUT, DL = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
CAP, LAGS = 600_000, range(1, 11)
LISTS = {"NUM": {1, 2, 3, 4, 7, 26}, "1CH": set(range(1, 10)), "EZR": {2}, "NEH": {7, 11, 12}}
GENRES = {"antiphon": {"genre_a"}, "responsory": {"genre_r", "genre_v"}, "hymn": {"genre_h", "genre_hv"},
          "litany": {"genre_li", "genre_liv"}, "sequence": {"genre_sq", "genre_sqv"},
          "mass ordinary": {"genre_ky", "genre_gl", "genre_cr", "genre_sa", "genre_ag"}}
PITCH = "9abcdefghjklmnopqrs"  # Volpiano staff positions, low to high; capitals are liquescents


def profile(units):
    return rs.ratios(units, LAGS)


def types10k(units):
    return len(set(units[:10_000]))


def bible_books(path, keep):
    """Words of the verses whose (book, chapter) passes keep."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    words = []
    for book, ch, seg in re.findall(r"<seg id=['\"]b\.(\w+)\.(\d+)\.\d+['\"][^>]*>(.*?)</seg>", raw, flags=re.S):
        if keep(book, int(ch)):
            words.extend(re.findall(r"[^\W\d_]+", html.unescape(seg).casefold()))
    return words


def folio_key(f):
    m = re.search(r"(\d+)([rv]?)", f or "")
    return (int(m[1]), m[2]) if m else (10**9, f or "")


def chants():
    csv.field_size_limit(10**8)
    keep = ("source_id", "folio", "sequence", "genre_id", "full_text", "volpiano")
    rows = [{k: r[k] for k in keep} for r in csv.DictReader(open(DL / "cantus/csv/chant.csv", encoding="utf-8"))]
    def seq(r):
        try:
            return float(r["sequence"])
        except ValueError:
            return 1e9
    rows.sort(key=lambda r: (r["source_id"], folio_key(r["folio"]), seq(r)))
    return rows


def melody_units(rows):
    """Volpiano: notes joined in a neume, 1 hyphen between neumes, 2 between syllables, 3+ between
    words. Digits 3-7 are barlines, 1 is the clef, i/y/z/w/x are accidentals (dropped)."""
    out = {k: [] for k in ("note", "neume", "syllable", "sung word", "interval")}
    for r in rows:
        v = r["volpiano"]
        if not v:
            continue
        v = re.sub(r"[34567]", "---", v.replace("1", "", 1))
        v = re.sub(r"[^9a-sA-S-]|[iI]", "", v)
        prev = None
        for word in re.split(r"-{3,}", v):
            sylls = [s for s in word.split("--") if s.strip("-")]
            if not sylls:
                continue
            out["sung word"].append(".".join(s.strip("-").lower() for s in sylls))
            for s in sylls:
                s = s.strip("-").lower()
                out["syllable"].append(s)
                out["neume"].extend(n for n in s.split("-") if n)
                for ch in s.replace("-", ""):
                    out["note"].append(ch)
                    p = PITCH.index(ch)
                    if prev is not None:
                        out["interval"].append(p - prev)
                    prev = p
    return {k: u[:CAP] for k, u in out.items()}


def lyric_words(rows, genres=None):
    words = []
    for r in rows:
        if genres and r["genre_id"] not in genres:
            continue
        t = re.sub(r"\(\.\.\.\)|[#*|~]", " ", r["full_text"] or "").casefold()
        words.extend(re.findall(r"[a-z]+", t.replace("j", "i").replace("v", "u")))
        if len(words) > CAP:
            break
    return words


def apicius():
    words = []
    for i in range(1, 6):
        t = (DL / f"apicius/apicius{i}.shtml").read_bytes().decode("latin-1")
        t = html.unescape(re.sub(r"<[^>]*>", " ", t)).casefold()
        words.extend(re.findall(r"[a-z]+", t.replace("j", "i").replace("v", "u")))
    return words


def macer():
    words = []
    for i, line in enumerate(open(REPO / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8")):
        if i:
            t = line.rstrip("\n").split("\t")[-1].casefold()
            words.extend(re.findall(r"[a-z]+", t.replace("j", "i").replace("v", "u")))
    return words


SIGNS = ["ar", "ta", "ge", "cn", "le", "vi", "li", "sc", "sa", "cp", "aq", "pi"]


def julian_jd(y, m, d):
    return 367 * y - (7 * (y + 5001 + int((m - 9) / 7))) // 4 + (275 * m) // 9 + d + 1729777


def almanac():
    """Daily rows: day of month, sun sign/deg/min, moon sign/deg/min. Low-precision formulas."""
    cells = []
    mlen = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    for y in range(1400, 1410):
        for m in range(1, 13):
            for d in range(1, mlen[m - 1] + (m == 2 and y % 4 == 0) + 1):
                t = julian_jd(y, m, d) - 2451545
                g = math.radians(357.528 + 0.9856003 * t)
                sun = (280.460 + 0.9856474 * t + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) % 360
                mm = math.radians(134.963 + 13.064993 * t)
                moon = (218.316 + 13.176396 * t + 6.289 * math.sin(mm)) % 360
                row = [str(d)]
                for lon in (sun, moon):
                    row += [SIGNS[int(lon // 30)], str(int(lon % 30)), str(int(lon * 60) % 60)]
                cells.append(row)
    return {"cell": [c for r in cells for c in r], "digit or letter": [ch for r in cells for c in r for ch in c]}


def plant_copies(words, rate=0.15, seed=5):
    rng, out = random.Random(seed), list(words)
    for i in range(10, len(out)):
        if rng.random() < rate:
            out[i] = out[i - rng.randint(1, 10)]
    return out


def page_shuffle(units, seed=9):
    rng, out = random.Random(seed), []
    for i in range(0, len(units), rs.PAGE):
        p = units[i:i + rs.PAGE]; rng.shuffle(p); out += p
    return out


def fmt(p):
    return f"{p[0]:.2f} | {p[1]:.2f} | {sum(p[2:]) / 8:.2f}"


if __name__ == "__main__":
    vy = rs.voynich_by_language()
    VA, VB = profile(vy["A"]), profile(vy["B"])
    bar = (0.85 * min(VA[0], VB[0]), 0.85 * min(VA[1], VB[1]), 0.85 * min(sum(VA[2:]), sum(VB[2:])) / 8)
    passes = lambda p: p[0] >= bar[0] and p[1] >= bar[1] and sum(p[2:]) / 8 >= bar[2]
    print("| Reference | Units | Types/10k | Lag 1 | Lag 2 | Mean lags 3-10 |\n|---|---:|---:|---:|---:|---:|")
    for k, u, p in (("Voynich A", vy["A"], VA), ("Voynich B", vy["B"], VB)):
        print(f"| {k} | {len(u):,} | {types10k(u):,} | {fmt(p)} |")
    print(f"\nBar: lag 1 >= {bar[0]:.2f}, lag 2 >= {bar[1]:.2f}, mean lags 3-10 >= {bar[2]:.2f}\n")

    latin = rs.bible_words(BIBLES / "Latin.xml")[:rs.LIMIT]
    pos, neg = profile(plant_copies(latin)), profile(page_shuffle(vy["A"]))
    print(f"Positive control (Latin + 15% copies): {fmt(pos)} -> pass={passes(pos)}")
    print(f"Negative control (Voynich A page-shuffled): {fmt(neg)} -> pass={passes(neg)}")
    if not passes(pos) or passes(neg):
        sys.exit("Control failed; candidates not scored.")

    rows = []  # family, source, scheme, units, types, profile

    def add(family, source, scheme, units):
        if len(units) >= 5 * rs.PAGE:
            rows.append((family, source, scheme, len(units), types10k(units), profile(units)))

    ch = chants()
    for scheme, u in melody_units(ch).items():
        add("melody", "Cantus chant", scheme, u)
    rs.LIMIT = CAP
    for name, g in [("all genres", None)] + list(GENRES.items()):
        for scheme, u in rs.schemes(lyric_words(ch, g)[:CAP]).items():
            add("lyrics", f"Cantus chant, {name}", scheme, u)
    print(f"Apicius {len(apicius()):,} words, Macer {len(macer()):,} words")
    for scheme, u in rs.schemes(apicius()).items():
        add("recipe", "Apicius 1-5", scheme, u)
    for scheme, u in rs.schemes(macer()).items():
        add("herbal", "Macer Floridus", scheme, u)
    for scheme, u in almanac().items():
        add("table", "Almanac 1400-1409 (computed)", scheme, u)
    rs.LIMIT = 60_000
    for path in sorted(BIBLES.glob("*.xml")):
        for family, keep in (("psalms", lambda b, c: b == "PSA"), ("lists", lambda b, c: c in LISTS.get(b, ()))):
            words = bible_books(path, keep)
            if words:
                for scheme, u in rs.schemes(words).items():
                    add(family, path.stem, scheme, u)

    with open(OUT / "datatypes_screen_all.tsv", "w") as f:
        f.write("family\tsource\tscheme\tunits\ttypes_per_10k\t" + "\t".join(f"lag{k}" for k in LAGS) + "\tpass\n")
        for fam, src, sch, n, ty, p in rows:
            f.write(f"{fam}\t{src}\t{sch}\t{n}\t{ty}\t" + "\t".join(f"{x:.4f}" for x in p) + f"\t{passes(p)}\n")
    survivors = [r for r in rows if passes(r[5])]
    print(f"{len(rows)} candidate x scheme pairs; {len(survivors)} pass\n")
    print("| Family | Source | One Voynich word = | Units | Types/10k | Lag 1 | Lag 2 | Mean 3-10 | Pass |")
    print("|---|---|---|---:|---:|---:|---:|---:|---|")
    for fam, src, sch, n, ty, p in rows:
        if fam not in ("psalms", "lists"):
            print(f"| {fam} | {src} | {sch} | {n:,} | {ty:,} | {fmt(p)} | {'yes' if passes(p) else 'no'} |")
    for fam in ("psalms", "lists"):
        sub = [r for r in rows if r[0] == fam]
        best = sorted(sub, key=lambda r: -min(r[5][0] / bar[0], r[5][1] / bar[1], sum(r[5][2:]) / 8 / bar[2]))[:8]
        print(f"\n{fam}: {len(sub)} pairs from {len({r[1] for r in sub})} languages; closest to the bar:")
        for f_, src, sch, n, ty, p in best:
            print(f"| {fam} | {src} | {sch} | {n:,} | {ty:,} | {fmt(p)} | {'yes' if passes(p) else 'no'} |")
    for r in survivors:
        print("\nSurvivor", r[1], r[2])
