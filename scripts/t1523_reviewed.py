"""T1523: my recount with the steps the plan left open taken the reviewed code's way, on my own seeds."""
import sys

import t1523_load as L
import t1523_recount as R

R.PLANT, R.JOIN = "coin", tuple


def voynich():
    for source, name in R.FILES.items():
        pages = L.voynich(name, L.REVIEWED)
        for lang in "AB":
            R.slot_text(f"{source} {lang}", [(p, ws) for lg, p, ws in pages if lg == lang], True)
    R.slot_text("Timm", [(p, ws) for _, p, ws in L.timm(comments=False)], False)


def bible():
    for language in ("Latin", "Italian", "German"):
        words = L.bible_reviewed(language)
        chapters = len({c for c, _ in words})
        rows = [(tuple(w), c) for c, w in words if len(w) >= 4]
        R.emit(language, "pages", chapters)
        R.emit(language, "words", len(words))
        R.emit(language, "words_per_page", f"{len(words) / chapters:.1f}")
        R.emit(language, "words_4plus", len(rows))
        R.first_last(language, rows)


if __name__ == "__main__":
    {"voynich": voynich, "bible": bible}[sys.argv[1]]()
