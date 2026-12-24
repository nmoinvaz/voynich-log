"""T1770 wrapper: run a committed script unchanged, with bible_u replaced or left alone.
Usage: t1770_reader.py {old|fixed} TARGET ARGS...
sys.argv is rewritten before the first project import, because the shared loader reads it at import."""
import html, multiprocessing, re, runpy, sys, unicodedata
from pathlib import Path

SEG = r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>"""
LETTER = re.compile(r"[^\W\d_]")


def words(text):
    """Runs of letters and combining marks holding at least one letter."""
    out, run, has = [], [], False
    for c in text:
        letter = LETTER.match(c) is not None
        if letter or unicodedata.category(c)[0] == "M":
            run.append(c); has |= letter
            continue
        if has: out.append("".join(run))
        run, has = [], False
    if has: out.append("".join(run))
    return out


def fixed_bible_u(bibles, name):
    raw = (bibles / f"{name}.xml").read_text(encoding="utf-8"); out = []
    for seg in re.findall(SEG, raw, flags=re.S):
        out += words(unicodedata.normalize("NFC", html.unescape(seg)).lower())
    return out


if __name__ == "__main__":
    mode, target, args = sys.argv[1], sys.argv[2], sys.argv[3:]
    if mode not in ("old", "fixed"): sys.exit("mode must be old or fixed")
    multiprocessing.set_start_method("fork", force=True)
    sys.argv = [target, *args]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import t227_228
    if mode == "fixed": t227_228.bible_u = fixed_bible_u
    runpy.run_path(target, run_name="__main__")
