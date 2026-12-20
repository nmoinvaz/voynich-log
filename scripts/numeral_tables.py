"""Are Voynich words numbers in an astronomical table, written in alphabetic numerals?

Tables: 10 years of daily sun and moon positions (day, sign, degree, minute for each), written in
Greek alphabetic numerals (units, tens, hundreds from separate letter sets; zero as its own sign)
or medieval Roman numerals, read row by row or column by column within each month.
Eight key-free measures: the six of slot_types.py, exact repeat of the next word (lag-1 ratio,
repeat_screen), and near-repeat of the next word (edit distance 1, observed / random within page).
Rule fixed before running: tolerance per measure = 15% of the spread over the 14 earlier
references of slot_types.py (fixed set, new tables excluded); a text agrees on a measure if inside
the Voynich A-B range widened by that tolerance. Match = 8/8, near = 7/8. Positive control: Timm
must reach >= 7/8, else no verdict.
Usage: numeral_tables.py REPO BIBLES WORK DL
"""
import math
import random
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds  # noqa: E402
import repeat_screen as rs  # noqa: E402
import slot_types as st  # noqa: E402
import song_check as sc  # noqa: E402

U, T, H = "αβγδεϛζηθ", "ικλμνξοπϟ", "ρστυφχψωϡ"


def greek(n):
    if n == 0:
        return ["ō"]
    out = []
    if n >= 100: out.append(H[n // 100 - 1])
    if (n // 10) % 10: out.append(T[(n // 10) % 10 - 1])
    if n % 10: out.append(U[n % 10 - 1])
    return out


def roman(n):
    if n == 0:
        return ["n"]
    s = ""
    for v, t in ((100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iiij"), (1, "i")):
        while n >= v:
            s += t; n -= v
    return list(s[:-1] + "j" if s.endswith("i") and len(s) > 1 else s)


def table_rows():
    mlen = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]; months = []
    for y in range(1400, 1410):
        for m in range(1, 13):
            rows = []
            for d in range(1, mlen[m - 1] + (m == 2 and y % 4 == 0) + 1):
                t = ds.julian_jd(y, m, d) - 2451545
                g = math.radians(357.528 + 0.9856003 * t)
                sun = (280.460 + 0.9856474 * t + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g)) % 360
                mm = math.radians(134.963 + 13.064993 * t)
                moon = (218.316 + 13.176396 * t + 6.289 * math.sin(mm)) % 360
                row = [d]
                for lon in (sun, moon):
                    row += [int(lon // 30) + 1, int(lon % 30), int(lon * 60) % 60]
                rows.append(row)
            months.append(rows)
    return months


def layout(months, write, by):
    out = []
    for rows in months:
        if by == "row":
            out += [write(c) for r in rows for c in r]
        else:
            out += [write(r[k]) for k in range(len(rows[0])) for r in rows]
    return out


def ed1(a, b):
    if a == b: return False
    if len(a) == len(b): return sum(x != y for x, y in zip(a, b)) == 1
    if abs(len(a) - len(b)) != 1: return False
    if len(a) > len(b): a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]: i += 1
    return a[i:] == b[i + 1:]


def near_ratio(units, seed=0):
    r = random.Random(seed); obs = exp = 0
    for i in range(0, len(units) - rs.PAGE + 1, rs.PAGE):
        s = units[i:i + rs.PAGE]
        obs += sum(ed1(s[j], s[j + 1]) for j in range(len(s) - 1))
        exp += sum(ed1(s[j], s[r.randrange(len(s))]) for j in range(len(s) - 1) for _ in range(5)) / 5
    return obs / exp if exp else float("nan")


def all_measures(words):
    words = [list(w) for w in words if w][:st.CAP]
    m = st.measures(words)
    keys = ["".join(w) for w in words]
    m["next word repeats"] = rs.ratios(keys, (1,))[0]
    m["next word one-off"] = near_ratio(words)
    return m


if __name__ == "__main__":
    repo = Path(sys.argv[1]); ds.DL = Path(sys.argv[4])
    vy = rs.voynich_by_language()
    timm = [sc.TOK.findall(w) for l in open(repo / "voynich_phase6/data/timm_generated_text.txt")
            if not l.startswith("#") for w in l.split()]
    earlier = {
        "Latin": st.bible("Latin"), "Italian": st.bible("Italian"), "German": st.bible("German"),
        "Turkish": st.bible("Turkish"), "Finnish": st.bible("Finnish"), "Hungarian": st.bible("Hungarian"),
        "Hindi": st.bible("Hindi"), "Hebrew": [[c for c in w if unicodedata.category(c)[0] == "L"] for w in st.bible("Hebrew", "NFD")],
        "Vietnamese": st.bible("Vietnamese", "NFD"), "Korean blocks": st.korean_blocks(),
        "Korean words": [list(unicodedata.normalize("NFD", "".join(w))) for w in st.bible("Korean")],
        "Roman numerals, random": st.roman(), "Chant": sc.melody_words(ds.chants(), "word"),
        "Timm generator (positive control)": timm}
    months = table_rows()
    tables = {f"Table, {name}, read by {by}": layout(months, fn, by)
              for name, fn in (("Greek numerals", greek), ("Roman numerals", roman)) for by in ("row", "column")}
    vm = {L: all_measures([sc.TOK.findall(w) for w in vy[L]]) for L in "AB"}
    em = {n: all_measures(w) for n, w in earlier.items()}
    tm = {n: all_measures(w) for n, w in tables.items()}
    keys = list(vm["A"])
    tol = {k: 0.15 * (max(m[k] for m in em.values()) - min(m[k] for m in em.values())) for k in keys}
    lo = {k: min(vm["A"][k], vm["B"][k]) - tol[k] for k in keys}
    hi = {k: max(vm["A"][k], vm["B"][k]) + tol[k] for k in keys}
    pct = {"pair order", "place info", "two-way pairs", "top-5 share"}
    fmt = lambda k, v: f"{v:.0%}" if k in pct else f"{v:.2f}"
    print("| Text | " + " | ".join(keys) + " | Agrees |\n|---|" + "---:|" * (len(keys) + 1))
    for L in "AB":
        print(f"| **Voynich {L}** | " + " | ".join(f"**{fmt(k, vm[L][k])}**" for k in keys) + " | |")
    score = {}
    for name, m in list(tm.items()) + sorted(em.items(), key=lambda x: -sum(lo[k] <= x[1][k] <= hi[k] for k in keys)):
        ok = [k for k in keys if lo[k] <= m[k] <= hi[k]]; score[name] = len(ok)
        print(f"| {name} | " + " | ".join(fmt(k, m[k]) + ("" if k in ok else " ✗") for k in keys) + f" | {len(ok)}/8 |")
    t = score["Timm generator (positive control)"]
    print(f"\npositive control: Timm {t}/8 -> {'rule usable' if t >= 7 else 'rule too strict, no verdict'}")
    for name in tm:
        print(f"{name}: {score[name]}/8 -> {'match' if score[name] == 8 else 'near' if score[name] == 7 else 'no'}")
