"""Run one producer unedited, with its own Voynich reader or with one that keeps whole @ddd; words.
Usage: t1583_run.py own|rare|era|era-rare SCRIPT ARGS...
rare: each @ddd; in ZL3b-n.txt is read as one private-use character, admitted as a letter and as one glyph.
era: braces and their contents are deleted from the file before any reader sees it."""
import builtins, io, os, re, runpy, sys, tempfile
from pathlib import Path

PUA = 0xE000
mode, script, args = sys.argv[1], Path(sys.argv[2]).resolve(), sys.argv[3:]
assert mode in ("own", "rare", "era", "era-rare")
rare, era = mode.endswith("rare"), mode.startswith("era")
real_open, real_fullmatch = builtins.open, re.fullmatch


def convert(text):
    out = []
    for line in text.split("\n"):
        if not line.startswith("#"):
            if rare:
                line = re.sub(r"@(\d{1,3});", lambda m: chr(PUA + int(m[1])), line)
            if era:
                line = re.sub(r"\{[^}]*\}", "", line)
        out.append(line)
    return "\n".join(out)


def patched_open(file, mode="r", *a, **k):
    if mode in ("r", "rt") and not isinstance(file, int) and Path(file).name == "ZL3b-n.txt":
        with real_open(file, mode, *a, **k) as f:
            return io.StringIO(convert(f.read()))
    return real_open(file, mode, *a, **k)


def patched_fullmatch(pattern, string, flags=0):
    if pattern == r"[a-z]+":
        pattern = "[a-z\ue000-\ue3ff]+"
    return real_fullmatch(pattern, string, flags)


sys.argv = [str(script), *args]
sys.path.insert(0, str(script.parent))
if rare:
    re.fullmatch = patched_fullmatch
if rare or era:
    builtins.open = patched_open
if len(args) > 1:
    import song_check
    if rare:
        song_check.TOK = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z\ue000-\ue3ff]")
    import mx
    mx.CACHE = Path(os.environ.get("T1583_CACHE", tempfile.gettempdir())) / "mx_chants.json"
runpy.run_path(str(script), run_name="__main__")
