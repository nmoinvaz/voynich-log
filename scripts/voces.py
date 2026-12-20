"""Extract voces magicae: runs of >= 4 consecutive words found in no dictionary (English word list,
Latin Bible, Apicius, Macer, chant texts), in text order."""
import html, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import datatypes_screen as ds, repeat_screen as rs  # noqa: E401,E402

def words_of(path):
    t = Path(path).read_bytes().decode("latin-1")
    t = re.sub(r"\[[^\]]*\]|<[^>]*>", " ", t.replace("-|", "").replace("-\n", ""))
    t = html.unescape(t).casefold().replace("þ e", "the")
    return re.findall(r"[a-zþ]+", t)

def lexicon():
    lex = {w.strip().casefold() for w in open("/usr/share/dict/words")}
    lex |= set(rs.bible_words(rs.BIBLES / "Latin.xml")) | set(rs.bible_words(rs.BIBLES / "English.xml"))
    lex |= set(ds.apicius()) | set(ds.macer()) | set(ds.lyric_words(ds.chants()))
    return lex

def runs(words, lex, k=4):
    out, cur = [], []
    for w in words + [""]:
        if w and w not in lex and len(w) > 1 or w in ("ya", "ye", "el", "on"):
            cur.append(w)
        else:
            if len(cur) >= k:
                out.append(cur)
            cur = []
    return out

if __name__ == "__main__":
    lex = lexicon()
    for name in ("juratus.htm", "notoria.htm"):
        r = runs(words_of(Path(sys.argv[4]) / "magic" / name), lex)
        print(f"== {name}: {len(r)} runs, {sum(map(len, r)):,} words")
        for x in r[::max(1, len(r) // 12)][:12]:
            print("  ", " ".join(x[:18]))
