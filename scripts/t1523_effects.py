"""T1523: undo one unstated step at a time (back to the plan's choice) and recompute, on my own seeds."""
import t1523_load as L
import t1523_recount as R

R.PLANT, R.JOIN = "coin", tuple


def out(step, text, quantity, value):
    shown = f"{value:.6f}" if isinstance(value, float) else value
    print(f"{step}\t{text}\t{quantity}\t{shown}", flush=True)


def first_last(step, text, rows):
    pages = [p for _, p in rows]
    for quantity, part in (("first2", slice(0, 2)), ("last2", slice(-2, None))):
        values = [R.JOIN(u[part]) for u, _ in rows]
        out(step, text, quantity, R.ps(values, pages, R.rng_for(text, quantity))[0])


def cell(step, text, pages, conforming_only=False):
    words = [(w, p) for p, ws in pages for w in ws]
    good = [(s, w, p) for s, w, p in ((L.slots(w), w, p) for w, p in words) if s is not None]
    out(step, text, "conforming", str(len(good)))
    out(step, text, "coverage", f"{100 * len(good) / len(words):.1f}")
    got = [R.ps([s[k] for s, _, _ in good], [p for _, _, p in good], R.rng_for(text, slot))[0]
           for k, slot in enumerate(L.SLOTS)]
    for slot, value in zip(L.SLOTS, got):
        out(step, text, slot, value)
    out(step, text, "label", R.label(got[0], got[2], got[4]))
    source = [(w, p) for _, w, p in good] if conforming_only else words
    first_last(step, text, [(L.units(w), p) for w, p in source if len(L.units(w)) >= 4])


def voynich(step, opt, conforming_only=False):
    for source, name in R.FILES.items():
        pages = L.voynich(name, opt)
        for lang in "AB":
            cell(step, f"{source} {lang}", [(p, ws) for lg, p, ws in pages if lg == lang], conforming_only)


def main():
    base = L.REVIEWED
    voynich("loci: all types", dict(base, loci="all"))
    voynich("fRos kept", dict(base, fros=True))
    voynich("<~> splits words", dict(base, tilde=" "))
    voynich("first/last over conforming words only", base, conforming_only=True)
    cell("Timm # lines counted as text", "Timm", [(p, ws) for _, p, ws in L.timm(comments=True)])

    R.JOIN = "".join
    voynich("two units joined to one string", base)
    R.JOIN = tuple

    for language in ("Latin", "Italian", "German"):
        chapters = L.bible(language)
        rows = [(tuple(w), p) for _, p, ws in chapters for w in ws if len(w) >= 4]
        first_last("Bible: whole file, accents kept", language, rows)
        first_60k, total = [], 0
        for _, p, ws in chapters:
            first_60k += [(tuple(w), p) for w in ws if len(w) >= 4]
            total += len(ws)
            if total > 60000:
                break
        first_last("Bible: first 60000 words, accents kept", language, first_60k)
        import unicodedata
        import re
        plain = [(tuple(re.sub(r"[^a-z]", "", unicodedata.normalize("NFD", w))), p) for _, p, ws in chapters for w in ws]
        first_last("Bible: whole file, accents stripped", language, [(w, p) for w, p in plain if len(w) >= 4])

    R.PLANT = "half"
    for source, name in R.FILES.items():
        pages = L.voynich(name, base)
        for lang in "AB":
            text = f"{source} {lang}"
            good = [(s, p) for s, p in ((L.slots(w), p) for lg, p, ws in pages if lg == lang for w in ws) if s is not None]
            R.emit = lambda t, q, v, se=None: out("plant exactly half per page", t, q, v) if q.startswith("cores_planted") else None
            R.run_controls(text, [s for s, _ in good], [p for _, p in good])


main()
