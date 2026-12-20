"""Shared loaders for T295-T296: Voynich pages as lines with paragraph marks, and the T287 near-the-pen scribe's pages."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402

def voynich_pages(repo, L):
    """[[(words, paragraph_start)]] per page, paragraph text only, words as glyph tuples."""
    pages, last = [], None
    for lang, pg, w, start, _ in zl_lines(repo):
        if lang != L: continue
        if pg != last: pages.append([]); last = pg
        pages[-1].append(([tuple(x) for x in w], start))
    return pages

class Scribe:
    """T287 near-the-pen scribe (L 60, v 0.8, S79 v1 local edits, T287 best settings) on the B layout."""
    def __init__(self, repo):
        from t289_fuse import fabriquer, BEST
        repo = Path(repo).resolve(); fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
        import fabriquer as F1; local = F1.retoucher; import fabriquer2 as F2  # noqa: E401
        F1.retoucher = local; sys.argv = argv
        self.F1, self.fab, self.best = F1, fabriquer, BEST
        self.mep, self.res, _ = F2.section("B", BEST["reserve"])

    def eva(self, seed):
        """Pages of lines of EVA strings."""
        return self.fab(self.F1, self.mep, self.res, self.best, seed, 0.8, 60)

def to_pages(eva_pages):
    """EVA pages -> [[(glyph-tuple words, paragraph_start)]]; the first line of a page counts as a paragraph start."""
    return [[([tuple(vx.glyphs(w)) for w in ln if w], i == 0) for i, ln in enumerate(pg) if any(ln)] for pg in eva_pages]
