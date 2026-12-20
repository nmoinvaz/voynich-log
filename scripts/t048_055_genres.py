"""T048: next-word exact and one-off repeat ratios in list-like genres. T055: neighbor-relative excess (T054) in them.
Usage: t048_055_genres.py REPO BIBLES WORK DL"""
import html, re, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import compare8 as c8, datatypes_screen as ds, numeral_tables as nt_, vx, voces  # noqa: E401,E402
from t054_selfcite import share  # noqa: E402

def dioscorides(dl):
    t = (dl / "dioscorides/dioscorides.xml").read_text(encoding="utf-8")
    t = html.unescape(re.sub(r"<[^>]*>", " ", t.split("<text", 1)[1]))
    t = "".join(c for c in unicodedata.normalize("NFD", t.lower()) if unicodedata.category(c) != "Mn")
    return re.findall(r"[α-ως]+", t)

def lat_books(keep):
    return ds.bible_books(vx.rs.BIBLES / "Latin.xml", keep)

if __name__ == "__main__":
    dl = Path(sys.argv[4]); vx.setup(sys.argv[1], dl); c8.setup(sys.argv[1], dl)
    texts = {"Apicius, recipes (Latin)": ds.apicius(), "Macer, herbal verse (Latin)": ds.macer(),
             "Dioscorides, herbal (Greek)": dioscorides(dl), "Liber iuratus, magic (Latin)": voces.words_of(dl / "magic/juratus.htm"),
             "Genealogies 1 Chr 1-9 (Latin)": lat_books(lambda b, c: b == "1CH" and c <= 9),
             "Census lists Num 1-3, 7, 26 (Latin)": lat_books(lambda b, c: b == "NUM" and c in (1, 2, 3, 7, 26)),
             "Psalm 119 + Ps 136 litany (Latin)": lat_books(lambda b, c: b == "PSA" and c in (118, 119, 135, 136)),
             "Latin Bible narrative (reference)": vx.bible("Latin")[:30000]}
    print("| Text | Words | Next word repeats | Next word one-off | Both in Voynich band | Relative within 10 (excess) |\n|---|---:|---:|---:|---|---:|")
    lo, hi = c8.LO, c8.HI
    for n, w in texts.items():
        w = [x for x in w if x][:30000]; m = nt_.all_measures([list(x) for x in w])
        pg = vx.pages(w); ex = share(pg) - sum(share(vx.shuffle_within(pg, s)) for s in range(5)) / 5
        inb = all(lo[k] <= m[k] <= hi[k] for k in ("next word repeats", "next word one-off"))
        print(f"| {n} | {len(w):,} | {m['next word repeats']:.2f} | {m['next word one-off']:.2f} | {'yes' if inb else 'no'} | {ex:+.1%} |")
    print(f"Voynich band: repeats {lo['next word repeats']:.2f}-{hi['next word repeats']:.2f}, one-off {lo['next word one-off']:.2f}-{hi['next word one-off']:.2f}; Voynich excess +2.4% / +2.8%")
